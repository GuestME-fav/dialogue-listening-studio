"""Record the exact files and verified source links for a Windows portable ZIP."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = 'KokoroListeningStudio/'
NATIVE_SUFFIXES = {'.dll', '.exe', '.pyd'}


def digest(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inventory(archive: Path, expected_hash: str) -> dict:
    archive_hash = digest(archive)
    if archive_hash != expected_hash.lower():
        raise ValueError('The portable ZIP does not match its expected SHA-256.')
    files = []
    names = set()
    with ZipFile(archive) as bundle:
        for member in sorted(bundle.infolist(), key=lambda item: item.filename):
            if member.is_dir():
                continue
            if not member.filename.startswith(ROOT):
                raise ValueError(f'File is outside the portable app: {member.filename}')
            name = member.filename.removeprefix(ROOT)
            path = PurePosixPath(name)
            if (
                not name
                or name != path.as_posix()
                or path.is_absolute()
                or '..' in path.parts
                or any(char in name for char in (':', '\\'))
                or name.casefold() in names
            ):
                raise ValueError(f'Invalid or duplicate portable path: {name}')
            names.add(name.casefold())
            with bundle.open(member) as payload:
                files.append(
                    {
                        'path': name,
                        'bytes': member.file_size,
                        'sha256': hashlib.file_digest(payload, 'sha256').hexdigest(),
                    }
                )
    if 'kokorolisteningstudio.exe' not in names:
        raise ValueError('The archive has no KokoroListeningStudio.exe at its root.')
    return {
        'archive': archive.name,
        'archive_sha256': archive_hash,
        'files': files,
        'counts': {
            'files': len(files),
            'native': sum(
                PurePosixPath(item['path']).suffix.lower() in NATIVE_SUFFIXES
                for item in files
            ),
        },
    }


def attach_evidence(report: dict, wheel_proof: Path, sdk_proof: Path) -> None:
    wheel = json.loads(wheel_proof.read_text(encoding='utf-8-sig'))
    sdk = json.loads(sdk_proof.read_text(encoding='utf-8-sig'))
    files = {entry['path']: entry for entry in report['files']}
    counts = Counter()
    for item in wheel['entries']:
        current = files.get(f'_internal/{item["path"]}')
        if current is not None and current['sha256'] == item['sha256']:
            current['wheel_packages'] = item['wheels']
            counts[item['group']] += 1

    sdk_matches = {}
    for module, record in sdk.items():
        for match in record['matches']:
            if not match['same_contents_excluding_signing']:
                continue
            path = f'_internal/PySide6/{match["member"].removeprefix("bin/")}'
            current = files.get(path)
            if current is None or current['sha256'] != match['wheel_sha256']:
                continue
            current['qt_sdk_module'] = module
            sdk_matches[module] = {
                'download': record['archive_url'],
                'sha256': record['archive_sha256'],
                'spdx_sha256': record['sbom_sha256'],
            }
    report['comparison'] = {
        'reference_wheel_inventory_sha256': digest(wheel_proof),
        'reference_sdk_inventory_sha256': digest(sdk_proof),
        'byte_identical_wheel_files': dict(counts),
        'qt_sdk_archives': sdk_matches,
        'qt_sdk_matches': sum('qt_sdk_module' in entry for entry in files.values()),
        'binding_files_with_wheel_only': [
            entry['path']
            for entry in files.values()
            if entry['path'].startswith(('_internal/PySide6/', '_internal/shiboken6/'))
            and PurePosixPath(entry['path']).suffix.lower() in NATIVE_SUFFIXES
            and 'wheel_packages' in entry
            and 'qt_sdk_module' not in entry
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('sha256')
    parser.add_argument('output', type=Path)
    parser.add_argument('--wheel-proof', type=Path)
    parser.add_argument('--qt-sdk-proof', type=Path)
    args = parser.parse_args()
    if bool(args.wheel_proof) != bool(args.qt_sdk_proof):
        parser.error('Provide both reference files or neither.')
    try:
        report = inventory(args.archive, args.sha256)
        if args.wheel_proof:
            attach_evidence(report, args.wheel_proof, args.qt_sdk_proof)
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    print(f'Inventoried {report["counts"]["files"]} files from {report["archive"]}.')


if __name__ == '__main__':
    main()
