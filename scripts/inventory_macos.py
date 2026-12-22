"""Verify and record the files distributed in a macOS app ZIP."""

import argparse
import hashlib
import json
import os
import stat
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from build_espeak_windows import SOURCE_SHA256, digest

MEDIA_LIBRARIES = (
    'libavcodec.',
    'libavformat.',
    'libavutil.',
    'libavfilter.',
    'libavdevice.',
    'libswresample.',
    'libswscale.',
    'libpostproc.',
)


def inventory(archive: Path, app_name: str) -> dict:
    app_prefix = f'{app_name}.app/'
    files = {}
    with ZipFile(archive) as bundle:
        for item in sorted(bundle.infolist(), key=lambda member: member.filename):
            if not item.filename.startswith(app_prefix):
                raise ValueError(f'Unexpected macOS archive member: {item.filename}')
            if item.is_dir():
                continue
            name = item.filename.removeprefix(app_prefix)
            path = PurePosixPath(name)
            if (
                path.as_posix() != name
                or path.is_absolute()
                or '..' in path.parts
                or name in files
            ):
                raise ValueError(f'Invalid or duplicate bundle path: {name}')
            if path.name.startswith(MEDIA_LIBRARIES + ('ffmpeg-',)) or path.name in {
                'libffmpegmediaplugin.dylib',
                'ffmpeg',
            }:
                raise ValueError(f'Unexpected bundled FFmpeg component: {name}')
            if 'qtvirtualkeyboard' in name.casefold() or 'hf_xet' in path.parts:
                raise ValueError(f'Unexpected optional component: {name}')
            mode = item.external_attr >> 16
            with bundle.open(item) as payload:
                files[name] = {
                    'path': name,
                    'bytes': item.file_size,
                    'sha256': hashlib.file_digest(payload, 'sha256').hexdigest(),
                    'kind': 'symlink' if stat.S_ISLNK(mode) else 'file',
                }

        for required in (
            'Contents/MacOS/KokoroListeningStudio',
            'Contents/Frameworks/PySide6/Qt/plugins/multimedia/libdarwinmediaplugin.dylib',
            'Contents/Frameworks/espeakng_loader/libespeak-ng.dylib',
            'Contents/Resources/espeakng_loader/COPYING',
            'Contents/Resources/espeakng_loader/espeakng-loader-LICENSE',
            'Contents/Resources/ThirdPartyNotices/Qt/LGPL-3.0-only.txt',
        ):
            if required not in files or files[required]['kind'] != 'file':
                raise ValueError(f'Missing required bundle file: {required}')
        espeak_path = 'Contents/Resources/espeakng_loader/'
        report = json.loads(bundle.read(f'{app_prefix}{espeak_path}build-info.json'))
        if report['archive_sha256'] != SOURCE_SHA256:
            raise ValueError('Unexpected eSpeak source hash in the bundle.')
        # PyInstaller may re-sign the dylib, but the staged voice data is unchanged.
        data = {
            name.removeprefix(espeak_path): item['sha256']
            for name, item in files.items()
            if name.startswith(f'{espeak_path}espeak-ng-data/')
        }
        expected = {
            name: sha
            for name, sha in report['files'].items()
            if name.startswith('espeak-ng-data/')
        }
        if not expected or data != expected:
            raise ValueError(
                'Bundled eSpeak voice data does not match the source build record.'
            )

    return {
        'archive': archive.name,
        'archive_sha256': digest(archive),
        'espeak_source_sha256': report['archive_sha256'],
        'files': list(files.values()),
    }


def check_app_copy(app: Path, files: list[dict]) -> None:
    """Check the copied app's file contents and internal links against its ZIP."""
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('app_name')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = inventory(args.archive, args.app_name)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(f'Inventoried {len(result["files"])} files in {result["archive"]}.')


if __name__ == '__main__':
    main()
