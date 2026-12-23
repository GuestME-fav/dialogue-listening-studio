#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

python="${PYTHON:-python3.11}"
"$python" - <<'PY'
import platform
import sys

if sys.platform != 'darwin' or platform.machine() != 'arm64' or sys.version_info[:2] != (3, 11):
    raise SystemExit('Use native Python 3.11 on macOS Apple Silicon.')
if int(platform.mac_ver()[0].split('.', 1)[0]) < 15:
    raise SystemExit('The expressive runtime requires macOS 15 or later.')
PY

build_root="${KOKORO_BUILD_ROOT:-$root/.build/macos-arm64}"
release_root="${KOKORO_RELEASE_ROOT:-$root/release/macos-arm64}"
mkdir -p "$build_root" "$release_root"
build_root="$(cd "$build_root" && pwd)"
release_root="$(cd "$release_root" && pwd)"
export PYINSTALLER_CONFIG_DIR="$build_root/pyinstaller-cache"
export HF_HOME="${HF_HOME:-$build_root/huggingface}"

"$python" -m venv "$build_root/venv"
build_python="$build_root/venv/bin/python"
"$build_python" -m pip install \
    --constraint packaging/macos/requirements-arm64.txt \
    '.[desktop,speech,dev,build]' -r requirements-model-en.txt
"$build_python" -m pip check
"$build_python" scripts/check.py

espeak_root="$(mktemp -d "$build_root/espeak.XXXXXX")"
espeak_archive="${KOKORO_ESPEAK_ARCHIVE:-$espeak_root/espeak-ng-1.52.0.tar.gz}"
if [[ -z "${KOKORO_ESPEAK_ARCHIVE:-}" ]]; then
    espeak_url="$("$build_python" -c 'import sys; sys.path.insert(0,"scripts"); from build_espeak_windows import SOURCE_URL; print(SOURCE_URL)')"
    /usr/bin/curl --fail --silent --show-error --location --proto '=https' \
        --output "$espeak_archive" "$espeak_url"
fi
"$build_python" scripts/build_espeak_macos.py "$espeak_archive" "$espeak_root"
export KLS_MACOS_ESPEAK_PACKAGE="$espeak_root/espeakng_loader"
export PYTHONPATH="$espeak_root${PYTHONPATH:+:$PYTHONPATH}"

QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-cocoa}" QT_MEDIA_BACKEND=darwin PYTHONFAULTHANDLER=1 \
    "$build_python" -m pytest -q -m gui

# The offline tests and packaged acceptance each use a fresh DLS voice database.
"$build_python" - <<'PY'
from kokoro_studio.runtime.kokoro import _asset_path

for voice in ('af_heart', 'bm_george'):
    _asset_path(f'voices/{voice}.bin')
PY
"$build_python" -m pytest -q -m integration
HF_HUB_OFFLINE=1 "$build_python" -m pytest -q -m integration

assets="$("$build_python" - "$build_root/expressive-voices" <<'PY'
import sys
from pathlib import Path

from kokoro_studio.core.cancellation import GenerationControl
from kokoro_studio.runtime.expressive_assets import download_voice_files

paths = download_voice_files(Path(sys.argv[1]), ('', ''), GenerationControl(), lambda *_: None)
print(*paths, sep='\t')
PY
)"
IFS=$'\t' read -r DLS_EXPRESSIVE_RUNTIME_ZIP DLS_EXPRESSIVE_MODEL <<< "$assets"
export DLS_EXPRESSIVE_RUNTIME_ZIP DLS_EXPRESSIVE_MODEL
HF_HUB_OFFLINE=1 QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-cocoa}" QT_MEDIA_BACKEND=darwin \
    "$build_python" -m pytest -q -m integration tests/test_expressive.py tests/test_qt_desktop.py

"$build_python" -m PyInstaller --noconfirm --clean \
    --workpath "$build_root/work" --distpath "$build_root/dist" packaging/studio.spec

app_name="$("$build_python" -c 'from kokoro_studio.branding import APP_NAME; print(APP_NAME)')"
app="$build_root/dist/$app_name.app"
app_binary="$app/Contents/MacOS/KokoroListeningStudio"
if [[ "$(/usr/bin/lipo -archs "$app_binary")" != arm64 ]]; then
    echo 'Expected an arm64 macOS executable.' >&2
    exit 1
fi
"$build_python" - "$app" <<'PY'
import sys
from pathlib import Path

app = Path(sys.argv[1])
dangling = [str(path.relative_to(app)) for path in app.rglob('*')
            if path.is_symlink() and not path.exists()]
if dangling:
    raise SystemExit('Broken bundle links:\n' + '\n'.join(dangling))
PY
/usr/bin/codesign --verify --deep --strict "$app"

"$build_python" - "$app" <<'PY'
import sys
from pathlib import Path

from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper

contents = Path(sys.argv[1]) / 'Contents'
data = contents / 'Resources/espeakng_loader/espeak-ng-data'
if not (data / 'phontab').is_file():
    raise SystemExit('The bundled eSpeak data directory is missing phontab.')
EspeakWrapper.set_library(str(contents / 'Frameworks/espeakng_loader/libespeak-ng.dylib'))
EspeakWrapper.set_data_path(str(data))
for language in ('en-us', 'en-gb'):
    phonemes = EspeakBackend(language).phonemize(['Hello, world.'])
    if not phonemes or not phonemes[0].strip():
        raise SystemExit(f'The packaged eSpeak library did not phonemize {language}.')
    print(f'The packaged eSpeak library phonemized {language}.')
PY

"$build_python" - "$app_binary" <<'PY'
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

with tempfile.TemporaryDirectory(prefix='kokoro-mac-smoke-') as directory:
    root = Path(directory)
    temporary = root / 'tmp'
    temporary.mkdir()
    env = dict(
        os.environ,
        HOME=directory,
        TMPDIR=str(temporary),
        QT_QPA_PLATFORM=os.environ.get('QT_QPA_PLATFORM', 'cocoa'),
        HF_HUB_OFFLINE='1',
    )
    process = subprocess.Popen([sys.argv[1]], env=env)
    try:
        sessions = temporary / 'kokoro-listening-studio'
        deadline = time.monotonic() + 25
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise SystemExit(f'Bundle exited during startup ({process.returncode}).')
            if any((session / '.session-lock').is_file() for session in sessions.glob('session-*')):
                time.sleep(0.5)
                if process.poll() is not None:
                    raise SystemExit(f'Bundle exited after creating a session ({process.returncode}).')
                print('macOS bundle initialized a temporary audio session.')
                break
            time.sleep(0.25)
        else:
            raise SystemExit('Bundle did not create an audio session.')
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
PY

version="$("$build_python" -c 'from importlib.metadata import version; print(version("kokoro-listening-studio"))')"
archive="KokoroListeningStudio-$version-macos-arm64.zip"
/usr/bin/ditto -c -k --keepParent "$app" "$release_root/$archive"
(
    cd "$release_root"
    /usr/bin/shasum -a 256 "$archive" > SHA256.txt
)
"$build_python" -m pip list --format freeze --exclude kokoro-listening-studio > "$release_root/validated-environment.txt"
"$build_python" scripts/inventory_macos.py "$release_root/$archive" "$app_name" \
    "$release_root/macos-inventory.json"

"$build_python" - "$release_root/$archive" "$app_name" "$release_root" <<'PY'
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg

archive, app_name, release = sys.argv[1:]
with tempfile.TemporaryDirectory(prefix='dls-bundle-') as directory:
    root = Path(directory)
    subprocess.run(['/usr/bin/ditto', '-x', '-k', archive, root], check=True)
    app = root / f'{app_name}.app'
    binary = app / 'Contents/MacOS/KokoroListeningStudio'
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', app], check=True)
    tools = root / 'tools'
    tools.mkdir()
    encoder = tools / 'ffmpeg'
    encoder.symlink_to(shutil.which('ffmpeg') or imageio_ffmpeg.get_ffmpeg_exe())
    env = dict(os.environ, PATH=str(tools) + os.pathsep + os.environ['PATH'])
    env.pop('PYTHONPATH', None)
    output = root / 'results'
    subprocess.run([binary, '--verify-bundle', output], env=env, check=True, timeout=180)
    subprocess.run(
        [encoder, '-nostdin', '-v', 'error', '-i', output / 'Luyện nghe.mp3', '-f', 'null', '-'],
        check=True,
        timeout=30,
    )
    evidence = json.loads((output / 'bundle-acceptance.json').read_text(encoding='utf-8'))
    if evidence.get('expressive_only') is not True:
        raise SystemExit('The extracted app did not exercise the expressive editor.')
    with Path(archive).open('rb') as file:
        evidence['archive_sha256'] = hashlib.file_digest(file, 'sha256').hexdigest()
    evidence['mp3_decoded'] = True
    (Path(release) / 'macos-bundle-acceptance.json').write_text(
        json.dumps(evidence, indent=2) + '\n', encoding='utf-8',
    )
    print('The extracted app generated, played, reopened and exported audio offline.')
PY
echo "macOS candidate: $release_root/$archive"
