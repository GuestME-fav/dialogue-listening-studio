"""Compare an extracted NSIS Setup payload with its reviewed portable ZIP."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from inventory_windows import digest, inventory
from verify_windows_release import EXE_NAME, PRODUCT_NAME, read_executable_info

NSIS_VERSION = '3.13'
NSIS_SHA256 = 'ba63dffc4410ee89193e1cb5a41989991bd77c61068da17e3156d136b7b0b3d8'
NSIS_RESOURCES = {
    '$PLUGINSDIR/System.dll': 'Plugins/x86-unicode/System.dll',
    '$PLUGINSDIR/modern-wizard.bmp': 'Contrib/Graphics/Wizard/win.bmp',
    '$PLUGINSDIR/nsDialogs.dll': 'Plugins/x86-unicode/nsDialogs.dll',
}


def verify_payload(extracted: Path, portable: dict, nsis: Path) -> list[dict]:
    expected = {entry['path']: entry['sha256'] for entry in portable['files']}
    files = {}
    for path in extracted.rglob('*'):
        if path.resolve() != path:
            raise ValueError(f'Unexpected linked path in Setup: {path.name}')
        if path.is_file():
            files[path.relative_to(extracted).as_posix()] = path

    expected_paths = expected.keys() | NSIS_RESOURCES.keys()
    if files.keys() != expected_paths:
        missing = sorted(expected_paths - files.keys())
        extra = sorted(files.keys() - expected_paths)
        raise ValueError(
            f'Setup file list differs. Missing: {missing[:5]}. Extra: {extra[:5]}.'
        )
    for name, sha in expected.items():
        if digest(files[name]) != sha:
            raise ValueError(f'Setup differs from the portable ZIP at {name}.')

    resources = []
    with ZipFile(nsis) as archive:
        for name, resource in sorted(NSIS_RESOURCES.items()):
            archive_path = f'nsis-{NSIS_VERSION}/{resource}'
            with archive.open(archive_path) as stream:
                expected_sha = hashlib.file_digest(stream, 'sha256').hexdigest()
            if digest(files[name]) != expected_sha:
                raise ValueError(
                    f'Setup differs from the reviewed NSIS resource {name}.'
                )
            resources.append(
                {
                    'path': name,
                    'sha256': expected_sha,
                    'nsis_archive_member': archive_path,
                }
            )
    return resources


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('setup', type=Path)
    parser.add_argument('setup_sha256')
    parser.add_argument('portable_zip', type=Path)
    parser.add_argument('portable_sha256')
    parser.add_argument('nsis_zip', type=Path)
    parser.add_argument('sevenzip', type=Path)
    parser.add_argument('output', type=Path, help='New JSON evidence file.')
    args = parser.parse_args()

    try:
        if args.output.exists():
            raise ValueError('Select a fresh Setup verification report path.')
        setup_sha = digest(args.setup)
        if setup_sha != args.setup_sha256.lower():
            raise ValueError('The Setup EXE differs from its expected SHA-256.')
        if digest(args.nsis_zip) != NSIS_SHA256:
            raise ValueError('The NSIS tool archive differs from its reviewed SHA-256.')
        reference = inventory(args.portable_zip, args.portable_sha256)
        with TemporaryDirectory(prefix='dls-setup-') as scratch:
            subprocess.run(
                [
                    args.sevenzip.resolve(),
                    'x',
                    '-y',
                    '-bso0',
                    '-bsp0',
                    args.setup.resolve(),
                ],
                cwd=scratch,
                check=True,
                timeout=180,
            )
            resources = verify_payload(
                Path(scratch).resolve(), reference, args.nsis_zip
            )
            application = read_executable_info(Path(scratch) / EXE_NAME)
        metadata = read_executable_info(args.setup)
        if (
            metadata['product'] != PRODUCT_NAME
            or not metadata['version']
            or metadata['version'] != application['version']
        ):
            raise ValueError(
                'Setup product name or version does not match the portable app.'
            )
        report = {
            'setup': args.setup.name,
            'setup_sha256': setup_sha,
            'portable_sha256': reference['archive_sha256'],
            'verified_portable_files': len(reference['files']),
            'nsis_version': NSIS_VERSION,
            'nsis_archive_sha256': NSIS_SHA256,
            'installer_resources': resources,
            'product': metadata['product'],
            'version': metadata['version'],
            'authenticode_status': metadata['status'],
        }
        with args.output.open('x', encoding='utf-8', newline='\n') as file:
            json.dump(report, file, ensure_ascii=False, indent=2)
            file.write('\n')
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')
    print(
        f'Verified {len(reference["files"])} portable files and {len(resources)} NSIS resources.'
    )


if __name__ == '__main__':
    main()
