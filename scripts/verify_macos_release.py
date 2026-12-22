"""Verify that a macOS preview ZIP matches its arm64 runner evidence."""

import argparse
import json
import plistlib
import re
import struct
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from inventory_macos import digest, inventory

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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('sha256', help='ZIP digest from the native runner.')
    parser.add_argument('runner_inventory', type=Path)
    parser.add_argument('runner_acceptance', type=Path)
    parser.add_argument('--version', required=True)
    args = parser.parse_args()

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
    except (
        OSError,
        KeyError,
        ValueError,
        BadZipFile,
        struct.error,
        plistlib.InvalidFileException,
    ) as error:
        parser.exit(1, f'{error}\n')
    print(f'Verified {len(actual["files"])} macOS arm64 files and native acceptance.')
    print(f'SHA-256 {checksum}')


if __name__ == '__main__':
    main()
