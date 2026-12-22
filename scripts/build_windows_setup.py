"""Build the per-user NSIS installer from an accepted Windows portable directory."""

import argparse
import hashlib
import re
import subprocess
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent


def nsis_path(path: Path) -> str:
    return str(path).replace('$', '$$')


def windows_version(version: str) -> str:
    release = re.match(r'\s*v?(?:\d+!)?(\d+(?:\.\d+)*)', version, flags=re.I | re.ASCII)
    parts = [int(value) for value in release[1].split('.')] if release else []
    if not parts or len(parts) > 4 or any(value > 65535 for value in parts):
        raise ValueError(
            'Setup needs one to four Windows version numbers from 0 to 65535.'
        )
    return '.'.join(str(value) for value in parts + [0] * (4 - len(parts)))


def build(compiler: Path, bundle: Path, output: Path) -> None:
    version = tomllib.loads((ROOT / 'pyproject.toml').read_text('utf-8'))['project'][
        'version'
    ]
    if not (bundle / 'KokoroListeningStudio.exe').is_file():
        raise ValueError(
            'Select the portable directory containing the application EXE.'
        )
    if output.exists():
        raise ValueError('Select a fresh directory for the installer.')
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as working:
        scratch = Path(working)
        handoff = scratch / 'artifact'
        handoff.mkdir()
        exe = handoff / 'DialogueListeningStudio-Windows-x64-Setup.exe'
        paths = sorted(bundle.rglob('*'))
        if any(path.resolve() != path for path in paths):
            raise ValueError('The portable directory contains a linked file.')
        remove = scratch / 'remove.nsh'
        directives = ['!macro RemovePayload']
        directives.extend(
            f'Delete "$INSTDIR\\{nsis_path(path.relative_to(bundle))}"'
            for path in paths
            if path.is_file()
        )
        directives.extend(
            f'RMDir "$INSTDIR\\{nsis_path(path.relative_to(bundle))}"'
            for path in reversed(paths)
            if path.is_dir()
        )
        directives.append('!macroend')
        remove.write_text('\n'.join(directives) + '\n', encoding='utf-8-sig')
        system_dlls = (
            (ROOT / 'packaging/windows-system-crt.txt')
            .read_text(encoding='ascii')
            .splitlines()
        )
        crt = scratch / 'check-runtime.nsh'
        crt.write_text(
            ''.join(
                f'IfFileExists "$SYSDIR\\{dll}" +2 0\nGoto missing_crt\n'
                for dll in system_dlls
            ),
            encoding='ascii',
        )
        subprocess.run(
            [
                str(compiler),
                '/V2',
                f'/DDLS_VERSION={version}',
                f'/DDLS_WINDOWS_VERSION={windows_version(version)}',
                f'/DDLS_PAYLOAD={nsis_path(bundle)}',
                f'/DDLS_SETUP={nsis_path(exe)}',
                f'/DDLS_ICON={nsis_path(ROOT / "src/kokoro_studio/assets/studio.ico")}',
                f'/DDLS_REMOVE_INCLUDE={nsis_path(remove)}',
                f'/DDLS_CRT_INCLUDE={nsis_path(crt)}',
                str(ROOT / 'packaging/windows-installer.nsi'),
            ],
            check=True,
        )
        with exe.open('rb') as stream:
            sha256 = hashlib.file_digest(stream, 'sha256').hexdigest()
        (handoff / 'SHA256.txt').write_text(f'{sha256}  {exe.name}\n', encoding='ascii')
        handoff.rename(output)
    print(f'{output / exe.name}\nSHA-256 {sha256}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('makensis', type=Path)
    parser.add_argument('bundle', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        build(args.makensis.resolve(), args.bundle.resolve(), args.output.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
