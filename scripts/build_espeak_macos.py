"""Build the macOS eSpeak loader payload from the pinned eSpeak NG source."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import espeakng_loader
from build_espeak_windows import (
    BUILD_INFO,
    FALLBACK_FLAGS,
    SOURCE_CHANGES,
    SOURCE_SHA256,
    SOURCE_URL,
    digest,
    extract_source,
)

ROOT = Path(__file__).resolve().parents[1]
FLAGS = (
    *FALLBACK_FLAGS,
    '-DCMAKE_OSX_ARCHITECTURES=arm64',
    '-DCMAKE_OSX_DEPLOYMENT_TARGET=14.0',
    '-DCMAKE_INSTALL_PREFIX=/opt/kokoro-espeak',
    # Bundle resource paths can exceed eSpeak 1.52's 160-byte POSIX default.
    '-DCMAKE_C_FLAGS=-DN_PATH_HOME=1024',
)


def build(archive: Path, output: Path) -> None:
    if digest(archive) != SOURCE_SHA256:
        raise ValueError('The eSpeak source archive SHA-256 is incorrect.')

    source = extract_source(archive, output / 'source')
    work = output / 'work'
    install = output / 'install'
    for command in (
        ('cmake', '-S', source, '-B', work, '-G', 'Ninja', *FLAGS),
        ('cmake', '--build', work, '--parallel', str(min(4, os.cpu_count() or 1))),
        ('cmake', '--install', work, '--prefix', install),
    ):
        subprocess.run(command, check=True)

    package = output / 'espeakng_loader'
    package.mkdir()
    shutil.copyfile(espeakng_loader.__file__, package / '__init__.py')
    library = package / 'libespeak-ng.dylib'
    shutil.copyfile(install / 'lib/libespeak-ng.dylib', library)
    data = package / 'espeak-ng-data'
    shutil.copytree(install / 'share/espeak-ng-data', data)
    for license_path in sorted(source.glob('COPYING*')):
        shutil.copyfile(license_path, package / license_path.name)
    loader_license = ROOT / 'packaging/windows-notices/eSpeak-NG/loader-MIT.txt'
    shutil.copyfile(loader_license, package / 'espeakng-loader-LICENSE')

    if (
        subprocess.check_output(['/usr/bin/lipo', '-archs', library], text=True).strip()
        != 'arm64'
    ):
        raise ValueError('Expected an arm64 eSpeak library.')
    files = [library, *(path for path in sorted(data.rglob('*')) if path.is_file())]
    report = {
        'archive': SOURCE_URL,
        'archive_sha256': SOURCE_SHA256,
        'changes': list(SOURCE_CHANGES),
        'generator': 'Ninja',
        'cmake_flags': list(FLAGS),
        'tools': {
            tool: subprocess.check_output([tool, '--version'], text=True).splitlines()[
                0
            ]
            for tool in ('cmake', 'ninja', 'clang')
        },
        'files': {path.relative_to(package).as_posix(): digest(path) for path in files},
    }
    (package / BUILD_INFO).write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if sys.platform != 'darwin' or platform.machine() != 'arm64':
        parser.error('Use an Apple silicon macOS host.')
    build(args.archive.resolve(), args.output.resolve())


if __name__ == '__main__':
    main()
