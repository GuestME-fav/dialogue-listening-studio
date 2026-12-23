"""Stage the verified third-party notices beside the Windows executable."""

import argparse
import json
import sys
from importlib.metadata import distribution, version
from pathlib import Path
from shutil import copyfile, copytree, ignore_patterns

from build_espeak_windows import BUILD_INFO, digest, verify_payload

NOTICE_SOURCE = Path(__file__).resolve().parent.parent / 'packaging' / 'windows-notices'

# These wheels supply files and license notices for the distribution.
REVIEWED_VERSIONS = {
    'espeakng-loader': '0.2.4',
    'num2words': '0.5.14',
    'phonemizer-fork': '3.3.2',
    'pyinstaller': '6.22.3',
    'truststore': '0.10.5',
}


def wheel_license(package: str, filename: str = 'LICENSE') -> Path:
    installed = distribution(package)
    (record,) = (
        file
        for file in installed.files or ()
        if file.name == filename and file.parts[0].endswith('.dist-info')
    )
    return installed.locate_file(record)


def verify_qt_notices(internal: Path, notices: Path) -> None:
    provenance = json.loads((notices / 'PROVENANCE.json').read_text(encoding='utf-8'))
    for wheel in provenance['wheels']:
        installed = version(wheel['name'])
        if installed != provenance['version']:
            raise ValueError(
                f'{wheel["name"]} {installed} does not match the reviewed Qt release.'
            )

    native_files = {
        path.relative_to(internal).as_posix(): digest(path)
        for name in ('PySide6', 'shiboken6')
        for path in (internal / name).rglob('*')
        if path.is_file() and path.suffix.casefold() in ('.dll', '.pyd')
    }
    expected = {
        name: record['sha256'] for name, record in provenance['native_files'].items()
    }
    differences = {
        name
        for name in native_files.keys() | expected.keys()
        if native_files.get(name) != expected.get(name)
    }
    if differences:
        raise ValueError(
            'Qt native files differ from the notices: ' + ', '.join(sorted(differences))
        )

    texts = {
        text['file']: text['sha256']
        for record in provenance['attributions'].values()
        for text in record['texts']
    }
    texts.update(
        (name, record['sha256'])
        for name, record in provenance['supplemental_notices'].items()
    )
    for name, expected_hash in texts.items():
        if digest(notices / name) != expected_hash:
            raise ValueError(
                f'Qt license text differs from the reviewed source: {name}'
            )


def numpy_notices(internal: Path, report: Path) -> dict[str, Path]:
    provenance = json.loads(report.read_text(encoding='utf-8'))
    native = provenance['changed_importers'] | provenance['unchanged_libraries']
    for name, expected_hash in native.items():
        if digest(internal / name) != expected_hash:
            raise ValueError(
                f'Packaged NumPy file differs from the reviewed wheel: {name}'
            )
    if (internal / provenance['removed']).exists():
        raise ValueError('NumPy packaged a private copy of the system C++ runtime.')
    installed = distribution('numpy')
    return {
        'NumPy/BUILD-INFO.json': report,
        **{
            f'NumPy/{path.relative_to(path.parts[0]).as_posix()}': installed.locate_file(
                path
            )
            for path in installed.files or ()
            if len(path.parts) > 2
            and path.parts[0].endswith('.dist-info')
            and path.parts[1] == 'licenses'
        },
    }


def onnx_notices(internal: Path) -> dict[str, Path]:
    manifest = NOTICE_SOURCE / 'ONNX-Runtime/PROVENANCE.json'
    provenance = json.loads(manifest.read_text(encoding='utf-8'))
    installed = distribution('onnxruntime')
    if installed.version != provenance['version']:
        raise ValueError('ONNX Runtime version differs from the reviewed wheel.')

    runtime = internal / 'onnxruntime'
    native = {
        path.relative_to(runtime).as_posix(): digest(path)
        for path in runtime.rglob('*')
        if path.is_file() and path.suffix.casefold() in ('.dll', '.pyd')
    }
    if native != provenance['native_files']:
        raise ValueError(
            'Packaged ONNX Runtime native files differ from the reviewed wheel.'
        )

    notices = {}
    for name, expected in provenance['notices'].items():
        path = installed.locate_file(f'onnxruntime/{name}')
        if digest(path) != expected:
            raise ValueError(
                f'ONNX Runtime notice differs from the reviewed wheel: {name}'
            )
        notices[f'ONNX-Runtime/{name}'] = path
    return notices


def stage_notices(bundle: Path, numpy_info: Path) -> None:
    if not (bundle / 'KokoroListeningStudio.exe').is_file():
        raise ValueError(f'Expected the Windows portable build at {bundle}')
    for package, reviewed in REVIEWED_VERSIONS.items():
        installed = version(package)
        if installed != reviewed:
            raise ValueError(
                f'Review the Windows notices for {package} {installed}. '
                f'The current notices were verified for {reviewed}.'
            )
    verify_qt_notices(bundle / '_internal', NOTICE_SOURCE / 'Qt')

    for module in ('num2words', 'phonemizer'):
        if not (bundle / '_internal' / module / '__init__.py').is_file():
            raise ValueError(f'Packaged {module} must be available as Python source.')
    installed_notices = {
        'CPython/LICENSE.txt': Path(sys.base_prefix) / 'LICENSE.txt',
        'num2words/COPYING': wheel_license('num2words', 'COPYING'),
        'eSpeak-NG/phonemizer-fork-LICENSE': wheel_license('phonemizer-fork'),
        'PyInstaller/COPYING.txt': wheel_license('pyinstaller', 'COPYING.txt'),
        'truststore/LICENSE': wheel_license('truststore'),
        **numpy_notices(bundle / '_internal', numpy_info),
        **onnx_notices(bundle / '_internal'),
    }
    espeak = bundle / '_internal/espeakng_loader'
    local_espeak = (espeak / BUILD_INFO).is_file()
    if local_espeak:
        verify_payload(espeak)
        installed_notices['eSpeak-NG/BUILD-INFO.json'] = espeak / BUILD_INFO
    for source in installed_notices.values():
        if not source.is_file():
            raise FileNotFoundError(f'Missing third-party notice: {source}')

    target = bundle / 'ThirdPartyNotices'
    excluded = ['FFmpeg-CLI', 'FFmpeg-Qt', 'Mesa', 'SoundFile']
    if not local_espeak:
        excluded.append('MinGW')
    copytree(
        NOTICE_SOURCE,
        target,
        ignore=ignore_patterns(*excluded),
    )
    for relative, source in installed_notices.items():
        output = target / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        copyfile(source, output)
    copyfile(NOTICE_SOURCE.parents[1] / 'LICENSE', bundle / 'LICENSE.txt')
    print(f'Windows third-party notices: {target}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'bundle', type=Path, help='Path to the PyInstaller Windows app directory'
    )
    parser.add_argument('--numpy-info', required=True, type=Path)
    args = parser.parse_args()
    stage_notices(args.bundle, args.numpy_info)
