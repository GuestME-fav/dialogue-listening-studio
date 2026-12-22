"""Create a drag-to-Applications disk image from an accepted macOS app ZIP."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from inventory_macos import digest, inventory
from verify_macos_release import APP_NAME, EXECUTABLE, verify_executable


def check_app_copy(app: Path, files: list[dict]) -> None:
    expected = {item['path']: item for item in files}
    actual = set()
    for path in app.rglob('*'):
        name = path.relative_to(app).as_posix()
        if path.is_symlink():
            if not path.resolve(strict=True).is_relative_to(app):
                raise ValueError(f'The copied app links outside the bundle: {name}.')
            kind = 'symlink'
            checksum = hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
        elif path.is_dir():
            continue
        elif path.is_file():
            kind = 'file'
            checksum = digest(path)
        else:
            raise ValueError(f'Unexpected app entry: {name}.')
        actual.add(name)
        item = expected.get(name)
        if not item or (item['kind'], item['sha256']) != (kind, checksum):
            raise ValueError(f'The copied app differs from the accepted ZIP at {name}.')
    if actual != expected.keys():
        raise ValueError('The copied app is missing files from the accepted ZIP.')


def run(*args: str | Path) -> None:
    subprocess.run(args, check=True, timeout=300)


def build_image(archive: Path, checksum: str, version: str, output: Path) -> None:
    if sys.platform != 'darwin' or platform.machine() != 'arm64':
        raise ValueError('Use macOS with native arm64 Python.')
    report = output.with_suffix('.json')
    if output.suffix != '.dmg' or output.exists() or report.exists():
        raise ValueError('Select a new .dmg path with no existing acceptance report.')
    if digest(archive) != checksum:
        raise ValueError('The source app ZIP differs from its accepted SHA-256.')
    verify_executable(archive, version)
    files = inventory(archive, APP_NAME)['files']
    app_name = f'{APP_NAME}.app'
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='dls-dmg-', dir=output.parent) as directory:
        root = Path(directory).resolve()
        staging = root / 'staging'
        staging.mkdir()
        run('/usr/bin/ditto', '-x', '-k', archive, staging)
        (staging / 'Applications').symlink_to('/Applications')
        image = root / output.name
        run(
            '/usr/bin/hdiutil',
            'create',
            '-format',
            'UDZO',
            '-fs',
            'HFS+',
            '-volname',
            APP_NAME,
            '-srcfolder',
            staging,
            image,
        )
        run('/usr/bin/hdiutil', 'verify', image)
        mounted = root / 'mounted'
        mounted.mkdir()
        run(
            '/usr/bin/hdiutil',
            'attach',
            '-readonly',
            '-nobrowse',
            '-noautoopen',
            '-mountpoint',
            mounted,
            image,
        )
        try:
            shortcut = mounted / 'Applications'
            if not shortcut.is_symlink() or os.readlink(shortcut) != '/Applications':
                raise ValueError('The disk image is missing the Applications shortcut.')
            copied_app = root / 'Applications' / app_name
            copied_app.parent.mkdir()
            run('/usr/bin/ditto', mounted / app_name, copied_app)
            check_app_copy(copied_app, files)
            if not os.access(copied_app / 'Contents/MacOS' / EXECUTABLE, os.X_OK):
                raise ValueError('The copied app executable has lost execute access.')
            run('/usr/bin/codesign', '--verify', '--deep', '--strict', copied_app)
        finally:
            run('/usr/bin/hdiutil', 'detach', mounted)

        result = {
            'version': version,
            'source_zip_sha256': checksum,
            'image_sha256': digest(image),
            'verified_app_files': len(files),
            'applications_shortcut': '/Applications',
            'copied_app_signature_verified': True,
        }
        output.hardlink_to(image)
        with report.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(f'Verified disk image and copied app with {len(files)} files.')
    print(f'DMG SHA-256 {result["image_sha256"]}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('sha256', help='SHA-256 of the already accepted app ZIP.')
    parser.add_argument('output', type=Path)
    parser.add_argument('--version', required=True)
    args = parser.parse_args()
    try:
        build_image(args.archive, args.sha256.lower(), args.version, args.output)
    except (OSError, ValueError, BadZipFile, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
