"""Build the Windows eSpeak NG fallback from a verified source archive offline."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

SOURCE_URL = 'https://codeload.github.com/espeak-ng/espeak-ng/tar.gz/refs/tags/1.52.0'
SOURCE_SHA256 = 'bb4338102ff3b49a81423da8a1a158b420124b055b60fa76cfb4b18677130a23'
SOURCE_DIRECTORY = 'espeak-ng-1.52.0'
BUILD_INFO = 'build-info.json'
SOURCE_CHANGES = (
    'Materialize the existing compatibility-header symlink.',
    'Skip fetching Sonic when USE_LIBSONIC is explicitly disabled.',
    'Sort equal dictionary rule groups by their source order.',
)
FALLBACK_FLAGS = (
    '-DCMAKE_BUILD_TYPE=Release',
    '-DCMAKE_C_STANDARD=17',
    '-DBUILD_SHARED_LIBS=ON',
    '-DBUILD_TESTING=OFF',
    '-DFETCHCONTENT_FULLY_DISCONNECTED=ON',
    '-DUSE_LIBSONIC=OFF',
    '-DUSE_LIBPCAUDIO=OFF',
    '-DUSE_MBROLA=OFF',
    '-DUSE_ASYNC=OFF',
)


def digest(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def extract_source(archive: Path, target: Path) -> Path:
    with tarfile.open(archive) as package:
        links = [item for item in package.getmembers() if item.issym()]
        if len(links) != 1 or (
            links[0].name != f'{SOURCE_DIRECTORY}/src/include/espeak/speak_lib.h'
            or links[0].linkname != '../espeak-ng/speak_lib.h'
        ):
            raise ValueError(
                'The verified eSpeak archive has unexpected symbolic links.'
            )
        package.extractall(
            target,
            members=(item for item in package if not item.issym()),
            filter='data',
        )
        header = target / links[0].name
        # Materialize the upstream in-tree header on Windows without symlink rights.
        header.write_bytes((header.parent / links[0].linkname).read_bytes())
    source = target / SOURCE_DIRECTORY
    deps = source / 'cmake/deps.cmake'
    anchor = 'else()\n  FetchContent_Declare(sonic-git'
    text = deps.read_text(encoding='utf-8')
    if text.count(anchor) != 1:
        raise ValueError('The pinned Sonic dependency recipe changed.')
    deps.write_text(
        text.replace(
            anchor,
            'elseif(NOT DEFINED USE_LIBSONIC OR USE_LIBSONIC)\n'
            '  FetchContent_Declare(sonic-git',
        ),
        encoding='utf-8',
        newline='\n',
    )

    compiledict = source / 'src/libespeak-ng/compiledict.c'
    text = compiledict.read_text(encoding='utf-8')
    # Equal names keep source order, independent of addresses assigned by malloc.
    for anchor, replacement in (
        (
            '\tint group3_ix;\n} RGROUP;',
            '\tint group3_ix;\n\tint source_order;\n} RGROUP;',
        ),
        (
            '\t\t\t\trgroup[n_rgroups].group3_ix = ctx->group3_ix;',
            '\t\t\t\trgroup[n_rgroups].group3_ix = ctx->group3_ix;\n'
            '\t\t\t\trgroup[n_rgroups].source_order = n_rgroups;',
        ),
        (
            '\treturn (uintptr_t)a->start - (uintptr_t)b->start;',
            '\treturn a->source_order - b->source_order;',
        ),
    ):
        if text.count(anchor) != 1:
            raise ValueError('The pinned eSpeak dictionary rule code changed.')
        text = text.replace(anchor, replacement)
    compiledict.write_text(text, encoding='utf-8', newline='\n')
    return source


def payload_files(payload: Path) -> dict[str, str]:
    data = payload / 'espeak-ng-data'
    for name in ('phontab', 'phondata', 'phonindex', 'en_dict'):
        if not (data / name).is_file():
            raise ValueError(f'The eSpeak payload is missing {name}.')
    paths = [payload / 'espeak-ng.dll', *sorted(data.rglob('*'))]
    return {
        path.relative_to(payload).as_posix(): digest(path)
        for path in paths
        if path.is_file()
    }


def verify_payload(payload: Path) -> None:
    info = json.loads((payload / BUILD_INFO).read_text(encoding='utf-8'))
    if info.get('changes') != list(SOURCE_CHANGES):
        raise ValueError('The eSpeak payload was built with a different source recipe.')
    files = payload_files(payload)
    if (
        info.get('archive_sha256') != SOURCE_SHA256
        or 'espeak-ng.dll' not in files
        or files != info.get('files')
    ):
        raise ValueError(
            'The eSpeak payload differs from its pinned source build record.'
        )


def build(args: argparse.Namespace) -> None:
    if digest(args.archive) != SOURCE_SHA256:
        raise ValueError('The eSpeak source archive SHA-256 is incorrect.')
    root = args.output.resolve()
    root.mkdir(parents=True)
    source = extract_source(args.archive, root / 'source')
    work = root / 'build'
    install = root / 'install'
    environment = dict(
        os.environ,
        PATH=str(args.gcc.resolve().parent) + os.pathsep + os.environ['PATH'],
    )
    tools = (args.cmake, args.ninja, args.gcc, args.gxx)
    versions = {
        tool.name: {
            'sha256': digest(tool),
            'version': subprocess.check_output(
                [tool.resolve(), '--version'], env=environment, text=True
            ).splitlines()[0],
        }
        for tool in tools
    }
    cmake = args.cmake.resolve()
    flags = (
        *FALLBACK_FLAGS,
        '-DCMAKE_INSTALL_PREFIX=C:/KokoroEspeakNG',
        '-DCMAKE_SHARED_LINKER_FLAGS=-Wl,--no-insert-timestamp',
        '-DCMAKE_EXE_LINKER_FLAGS=-Wl,--no-insert-timestamp',
    )
    with (root / 'build.log').open('wb') as log:
        for command in (
            (
                cmake,
                '-S',
                source,
                '-B',
                work,
                '-G',
                'Ninja',
                f'-DCMAKE_MAKE_PROGRAM={args.ninja.resolve().as_posix()}',
                f'-DCMAKE_C_COMPILER={args.gcc.resolve().as_posix()}',
                f'-DCMAKE_CXX_COMPILER={args.gxx.resolve().as_posix()}',
                *flags,
            ),
            (cmake, '--build', work, '--parallel', str(args.jobs)),
            (cmake, '--install', work, '--prefix', install),
        ):
            subprocess.run(
                command,
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )
    payload = root / 'payload'
    payload.mkdir()
    shutil.copyfile(install / 'bin/libespeak-ng.dll', payload / 'espeak-ng.dll')
    shutil.copytree(install / 'share/espeak-ng-data', payload / 'espeak-ng-data')
    report = {
        'archive': SOURCE_URL,
        'archive_sha256': SOURCE_SHA256,
        'changes': list(SOURCE_CHANGES),
        'generator': 'Ninja',
        'cmake_flags': flags,
        'tools': versions,
        'files': payload_files(payload),
    }
    (payload / BUILD_INFO).write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n'
    )
    verify_payload(payload)
    print(f'eSpeak payload and build record: {payload}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    for name in ('cmake', 'ninja', 'gcc', 'gxx'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    if sys.platform != 'win32' or sys.maxsize <= 2**32 or args.jobs < 1:
        parser.error('Use Windows x64 with Python x64 and a positive job count.')
    try:
        build(args)
    except subprocess.CalledProcessError as error:
        parser.exit(
            error.returncode, f'eSpeak build failed. See {args.output / "build.log"}.\n'
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
