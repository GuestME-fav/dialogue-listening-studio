"""Build the Windows eSpeak payload using verified upstream tool archives."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from build_espeak_windows import SOURCE_SHA256, SOURCE_URL
from downloads import verified_download

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'packaging/windows-espeak-toolchain.json'


def prepare(output: Path, downloads: Path) -> None:
    lock = json.loads(LOCK.read_text(encoding='utf-8'))
    output.mkdir(parents=True)
    downloads.mkdir(parents=True, exist_ok=True)
    source = verified_download(
        downloads, 'espeak-ng-1.52.0.tar.gz', SOURCE_URL, SOURCE_SHA256
    )

    cmake = lock['cmake']
    with ZipFile(
        verified_download(downloads, cmake['file'], cmake['url'], cmake['sha256'])
    ) as package:
        package.extractall(output)
    ninja = lock['ninja']
    with ZipFile(
        verified_download(downloads, ninja['file'], ninja['url'], ninja['sha256'])
    ) as package:
        with package.open(ninja['member']) as source_file:
            with (output / 'ninja.exe').open('xb') as destination:
                shutil.copyfileobj(source_file, destination)

    for package in lock['msys2']:
        name = package['file']
        archive = verified_download(
            downloads, name, lock['msys2_base_url'] + name, package['sha256']
        )
        subprocess.run(['tar.exe', '-xf', archive, '-C', output, 'ucrt64'], check=True)

    gcc_bin = output / 'ucrt64/bin'
    cmake_bin = output / Path(cmake['file']).stem / 'bin'
    subprocess.run(
        [
            sys.executable,
            ROOT / 'scripts/build_espeak_windows.py',
            source,
            output / 'espeak',
            '--cmake',
            cmake_bin / 'cmake.exe',
            '--ninja',
            output / 'ninja.exe',
            '--gcc',
            gcc_bin / 'gcc.exe',
            '--gxx',
            gcc_bin / 'g++.exe',
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'output', type=Path, help='A new directory for the toolchain and payload.'
    )
    parser.add_argument(
        '--downloads', type=Path, help='An optional directory for verified archives.'
    )
    args = parser.parse_args()
    if sys.platform != 'win32' or sys.maxsize <= 2**32:
        parser.error('Use Windows x64 with Python x64.')
    output = args.output.resolve()
    downloads = args.downloads.resolve() if args.downloads else output / 'downloads'
    try:
        prepare(output, downloads)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
