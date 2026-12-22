"""Verify the macOS preview ZIP, disk image and optional Finder copy."""

import argparse
import json
import os
import platform
import plistlib
import re
import struct
import subprocess
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from inventory_macos import check_app_copy, digest, inventory

APP_NAME = 'Dialogue Listening Studio'
EXECUTABLE = 'KokoroListeningStudio'
ARM64_EXECUTE = (0xFEEDFACF, 0x0100000C, 2)
ACCEPTANCE_CHECKS = (
    'offline',
    'generated_and_reopened',
    'playback_advanced',
    'project_deleted',
    'exports_preserved',
    'mp3_decoded',
)


def verify_executable(archive: Path, version: str) -> None:
    contents = f'{APP_NAME}.app/Contents'
    with ZipFile(archive) as bundle:
        metadata = plistlib.loads(bundle.read(f'{contents}/Info.plist'))
        if (
            metadata['CFBundleDisplayName'] != APP_NAME
            or metadata['CFBundleShortVersionString'] != version
            or metadata['CFBundleExecutable'] != EXECUTABLE
        ):
            raise ValueError(
                'App name, version, or executable differs from the preview.'
            )
        with bundle.open(f'{contents}/MacOS/{EXECUTABLE}') as executable:
            magic, cpu, _, file_type = struct.unpack('<4I', executable.read(16))
        if (magic, cpu, file_type) != ARM64_EXECUTE:
            raise ValueError('The app executable is not a native arm64 Mach-O.')


def verify_acceptance(evidence: dict, checksum: str) -> None:
    if evidence.get('archive_sha256') != checksum:
        raise ValueError('Acceptance evidence identifies a different ZIP.')
    missing = [check for check in ACCEPTANCE_CHECKS if evidence.get(check) is not True]
    if missing:
        raise ValueError(f'Missing native acceptance results: {", ".join(missing)}.')
    pitches = evidence.get('speaker_pitches')
    if pitches != [-2, 3, 0, 5]:
        raise ValueError('The native runner did not record all four expected pitches.')

    seek, before, after = (
        evidence.get(key)
        for key in (
            'seek_ms',
            'database_bytes_before_delete',
            'database_bytes_after_delete',
        )
    )
    if any(type(value) is not int for value in (seek, before, after)) or not (
        seek > 0 and before > after > 0
    ):
        raise ValueError('The native seek and database size results are invalid.')
    for name in ('wav_sha256', 'mp3_sha256'):
        checksum_text = evidence.get(name)
        if not isinstance(checksum_text, str) or not re.fullmatch(
            '[0-9a-f]{64}', checksum_text
        ):
            raise ValueError(f'Missing or invalid {name}.')


def verify_disk_image(
    image: Path, checksum: str, build_report: dict, app: dict, version: str
) -> str:
    """Bind the disk image to the accepted ZIP and the runner's copy check."""
    actual = digest(image)
    if actual != checksum.lower() or actual != build_report.get('image_sha256'):
        raise ValueError('The disk image differs from its expected SHA-256.')
    count = build_report.get('verified_app_files')
    if (
        build_report.get('version') != version
        or build_report.get('source_zip_sha256') != app['archive_sha256']
        or type(count) is not int
        or count != len(app['files'])
    ):
        raise ValueError('The disk image report identifies a different app ZIP.')
    if (
        build_report.get('applications_shortcut') != '/Applications'
        or build_report.get('copied_app_signature_verified') is not True
    ):
        raise ValueError('The disk image is missing the native copy checks.')
    return actual


def is_quarantined(path: Path) -> bool:
    attributes = subprocess.check_output(
        ['/usr/bin/xattr', path], text=True, timeout=30
    )
    return 'com.apple.quarantine' in attributes.splitlines()


def verify_finder_copy(
    image: Path, app: Path, files: list[dict], observation: str | None
) -> dict:
    """Verify an existing copy without launching it or changing its attributes."""
    if sys.platform != 'darwin' or platform.machine() != 'arm64':
        raise ValueError('Verify the Finder copy on an Apple silicon Mac.')
    if app.name != f'{APP_NAME}.app' or app.is_symlink():
        raise ValueError('Select the app copied from the verified disk image.')
    app = app.resolve(strict=True)
    check_app_copy(app, files)
    if not os.access(app / 'Contents/MacOS' / EXECUTABLE, os.X_OK):
        raise ValueError('The copied app executable has lost execute access.')
    subprocess.run(
        ['/usr/bin/codesign', '--verify', '--deep', '--strict', app],
        check=True,
        timeout=60,
    )
    return {
        'architecture': 'arm64',
        'macos_version': platform.mac_ver()[0],
        'copied_files_verified': len(files),
        'copied_signature_verified': True,
        'disk_image_has_quarantine': is_quarantined(image.resolve(strict=True)),
        'copied_app_has_quarantine': is_quarantined(app),
        'operator_reported_first_open': observation,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('sha256', help='ZIP digest from the native runner.')
    parser.add_argument('runner_inventory', type=Path)
    parser.add_argument('runner_acceptance', type=Path)
    parser.add_argument('--version', required=True)
    parser.add_argument('--dmg', type=Path)
    parser.add_argument('--dmg-sha256')
    parser.add_argument('--dmg-build-report', type=Path)
    parser.add_argument('--copied-app', type=Path, help='App already copied in Finder.')
    parser.add_argument(
        '--finder-result',
        choices=('opened', 'blocked'),
        help='Observed first attempt in Finder, supplied by the tester.',
    )
    parser.add_argument('--report', type=Path, help='New JSON evidence file.')
    args = parser.parse_args()
    image_args = (args.dmg, args.dmg_sha256, args.dmg_build_report)
    if any(image_args) and not all(image_args):
        parser.error('Supply --dmg, --dmg-sha256 and --dmg-build-report together.')
    if args.copied_app and (not args.dmg or not args.report):
        parser.error('Provide the disk image and report when verifying a Finder copy.')
    if args.finder_result and not args.copied_app:
        parser.error('Provide the copied app when recording a Finder result.')

    try:
        checksum = digest(args.archive)
        if checksum != args.sha256.lower():
            raise ValueError('The macOS ZIP differs from its expected SHA-256.')
        verify_executable(args.archive, args.version)
        actual = inventory(args.archive, APP_NAME)
        if actual != json.loads(args.runner_inventory.read_text(encoding='utf-8')):
            raise ValueError('The macOS ZIP differs from the native runner inventory.')
        evidence = json.loads(args.runner_acceptance.read_text(encoding='utf-8'))
        if not isinstance(evidence, dict):
            raise ValueError('Native acceptance evidence must be a JSON object.')
        verify_acceptance(evidence, checksum)
        report = {
            'version': args.version,
            'app_zip_sha256': checksum,
            'verified_app_files': len(actual['files']),
        }
        if args.dmg:
            disk_report = json.loads(args.dmg_build_report.read_text(encoding='utf-8'))
            if not isinstance(disk_report, dict):
                raise ValueError('The disk image build report must be a JSON object.')
            report['dmg_sha256'] = verify_disk_image(
                args.dmg, args.dmg_sha256, disk_report, actual, args.version
            )
        if args.copied_app:
            report['finder_copy'] = verify_finder_copy(
                args.dmg, args.copied_app, actual['files'], args.finder_result
            )
        if args.report:
            with args.report.open('x', encoding='utf-8', newline='\n') as stream:
                json.dump(report, stream, indent=2)
                stream.write('\n')
    except (
        OSError,
        KeyError,
        ValueError,
        BadZipFile,
        struct.error,
        plistlib.InvalidFileException,
        subprocess.SubprocessError,
    ) as error:
        parser.exit(1, f'{error}\n')
    print(
        f'Verified {len(actual["files"])} app files and Apple silicon runner acceptance.'
    )
    print(f'SHA-256 {checksum}')
    if args.dmg:
        print(f'DMG SHA-256 {report["dmg_sha256"]}')
    if args.copied_app:
        observation = args.finder_result or 'pending'
        print(f'Verified the copied app. Tester-reported first open: {observation}.')


if __name__ == '__main__':
    main()
