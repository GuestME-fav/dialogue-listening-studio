import json
import os
import sys
from importlib.metadata import version
from pathlib import Path
from runpy import run_path

from PyInstaller.utils.hooks import collect_all, copy_metadata

root = Path(SPECPATH).parent
is_macos = sys.platform == 'darwin'
is_windows = sys.platform == 'win32'
is_linux = sys.platform == 'linux'
espeak_macos = os.environ.get('KLS_MACOS_ESPEAK_PACKAGE') if is_macos else None
if is_macos and not espeak_macos:
    raise ValueError('Build the macOS eSpeak package through packaging/macos/build.sh.')
app_version = version('kokoro-listening-studio')
branding = run_path(str(root / 'src/kokoro_studio/branding.py'))
logo = branding['LOGO_PATH']
espeak_override = os.environ.get('KLS_WINDOWS_ESPEAK_PAYLOAD') if is_windows else None
binaries, datas, hiddenimports = [], [(str(logo), 'kokoro_studio/assets')], []
help_documents = run_path(str(root / 'src/kokoro_studio/ui/desktop_text.py'))['DOCUMENTS']
for _, name in help_documents:
    datas.append((str(root / name), str(Path('kokoro_studio/assets/help') / Path(name).parent)))
if is_macos or is_linux:
    notices = 'LINUX_NOTICES.md' if is_linux else 'MACOS_NOTICES.md'
    datas.append((str(root / 'docs' / notices), 'ThirdPartyNotices'))
    datas.extend(copy_metadata('truststore'))
    for name in ('LGPL-3.0-only.txt', 'GPL-3.0-only.txt', 'GPL-2.0-only.txt'):
        datas.append((str(root / 'packaging/windows-notices/Qt' / name), 'ThirdPartyNotices/Qt'))
excluded_modules = [
    'gradio', 'IPython', 'notebook', 'pytest', 'torch', 'kokoro',
    'spacy_curated_transformers',
]
if is_windows or is_macos or is_linux:
    excluded_modules.extend((
        '_pytest', 'iniconfig', 'pluggy', 'py', 'spacy.tests', 'soundfile',
        '_soundfile', 'imageio_ffmpeg', 'hf_xet',
    ))
# Collect data and modules resolved by native libraries and dynamic imports.
modules = (
    'misaki',
    'espeakng_loader',
    'phonemizer',
    'language_tags',
    'spacy',
    'en_core_web_sm',
    'huggingface_hub',
)
if is_linux:
    excluded_modules.extend((*modules, 'onnxruntime', 'num2words'))
    modules = ()
for name in modules:
    extra_data, extra_binaries, extra_imports = collect_all(name)
    if espeak_macos and name == 'espeakng_loader':
        payload = Path(espeak_macos)
        extra_binaries = [(str(payload / 'libespeak-ng.dylib'), 'espeakng_loader')]
        extra_data = [
            (str(path), 'espeakng_loader/espeak-ng-data' if path.is_dir() else 'espeakng_loader')
            for path in sorted(payload.iterdir())
            if path.name == 'espeak-ng-data' or path.name == 'build-info.json'
            or path.name.startswith('COPYING') or path.name.endswith('-LICENSE')
        ]
    if espeak_override and name == 'espeakng_loader':
        tools = run_path(str(root / 'scripts/build_espeak_windows.py'))
        payload = Path(espeak_override)
        tools['verify_payload'](payload)
        extra_data = [
            entry for entry in extra_data
            if 'espeak-ng-data' not in Path(entry[1]).parts
            and Path(entry[0]).name.casefold() != 'espeak-ng.dll'
        ]
        extra_binaries = [
            entry for entry in extra_binaries
            if Path(entry[0]).name.casefold() != 'espeak-ng.dll'
        ]
        extra_data.extend((
            (str(payload / 'espeak-ng-data'), 'espeakng_loader/espeak-ng-data'),
            (str(payload / 'build-info.json'), 'espeakng_loader'),
        ))
        extra_binaries.append((str(payload / 'espeak-ng.dll'), 'espeakng_loader'))
    datas.extend(extra_data)
    binaries.extend(extra_binaries)
    hiddenimports.extend(extra_imports)

metadata = (
    'misaki',
    'espeakng-loader',
    'phonemizer-fork',
    'spacy',
    'huggingface-hub',
    'onnxruntime',
)
qt_metadata = ('PySide6-Essentials', 'PySide6-Addons', 'shiboken6', 'numpy', 'pyinstaller')
if is_linux:
    metadata = qt_metadata
elif is_macos:
    metadata += (*qt_metadata, 'num2words')
for name in metadata:
    datas.extend(copy_metadata(name, recursive=True))

analysis = Analysis(
    [str(root / 'desktop.py')],
    pathex=[str(root / 'src'), *([str(Path(espeak_macos).parent)] if espeak_macos else [])],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=excluded_modules,
    # Keep these libraries as editable Python files in the Windows bundle.
    module_collection_mode={'num2words': 'py', 'phonemizer': 'py'} if is_windows else None,
)
# Direct installs from disk record paths to the build host's wheel files.
analysis.datas = [
    entry for entry in analysis.datas
    if Path(entry[0]).name != 'direct_url.json'
    or not json.loads(Path(entry[1]).read_text(encoding='utf-8'))['url'].startswith('file:')
]
if is_windows or is_macos:
    # The spaCy wheel already contains compiled extensions for the target platform.
    analysis.datas = [
        entry for entry in analysis.datas
        if not (
            Path(entry[0]).as_posix().startswith('spacy/')
            and Path(entry[0]).suffix in {'.c', '.cpp', '.pxd', '.pyx'}
        )
    ]
if is_macos:
    # AVFoundation previews WAV. MP3 export uses a separately installed encoder.
    media_names = ('libavcodec.', 'libavformat.', 'libavutil.', 'libavfilter.',
                   'libavdevice.', 'libswresample.', 'libswscale.', 'libpostproc.')

    def excluded_macos_file(path):
        name = Path(path).name.casefold()
        return (
            name == 'libffmpegmediaplugin.dylib' or name.startswith(media_names)
            or 'qtvirtualkeyboard' in path.casefold()
            or path.casefold().startswith('hf_xet-')
        )

    def keep_macos_entry(entry):
        name, source, kind = entry
        return not excluded_macos_file(name) and (
            kind != 'SYMLINK' or not excluded_macos_file(source)
        )

    analysis.binaries = [entry for entry in analysis.binaries if keep_macos_entry(entry)]
    analysis.datas = [entry for entry in analysis.datas if keep_macos_entry(entry)]
    if not any(Path(entry[0]).name == 'libdarwinmediaplugin.dylib' for entry in analysis.binaries):
        raise ValueError('The macOS bundle requires the AVFoundation media plugin.')
if is_windows:
    # Use Windows and the installed Redistributable for the shared C runtimes.
    system_crt = set(
        (root / 'packaging' / 'windows-system-crt.txt').read_text(encoding='ascii').splitlines()
    )

    def is_windows_runtime(entry):
        name = Path(entry[0]).name.casefold()
        return (
            name in system_crt
            or name == 'ucrtbase.dll'
            or name.startswith(('api-ms-win-', 'ext-ms-win-'))
        )

    # The Windows bundle uses native WAV playback and paints Qt Widgets with raster.
    unused_qt_files = {
        'pyside6/avcodec-63.dll',
        'pyside6/avformat-63.dll',
        'pyside6/avutil-61.dll',
        'pyside6/opengl32sw.dll',
        'pyside6/qt6pdf.dll',
        'pyside6/qt6virtualkeyboard.dll',
        'pyside6/plugins/imageformats/qpdf.dll',
        'pyside6/plugins/platforminputcontexts/qtvirtualkeyboardplugin.dll',
        'pyside6/plugins/multimedia/ffmpegmediaplugin.dll',
        'pyside6/swresample-7.dll',
        'pyside6/swscale-10.dll',
    }
    analysis.binaries = [
        entry for entry in analysis.binaries
        if Path(entry[0]).as_posix().casefold() not in unused_qt_files
        and not is_windows_runtime(entry)
    ]
    # collect_all can include spaCy's tests again as raw source and test fixtures.
    analysis.datas = [
        entry for entry in analysis.datas
        if not Path(entry[0]).as_posix().casefold().startswith(
            ('spacy/tests/', 'iniconfig-', 'pluggy-', 'soundfile-', '_soundfile_data/', 'hf_xet-')
        )
        and not is_windows_runtime(entry)
    ]

version_resource = None
if is_windows:
    from packaging.version import Version
    from PyInstaller.utils.win32.versioninfo import (
        FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo,
        VarStruct, VSVersionInfo,
    )

    parsed_version = Version(app_version)
    numeric_version = (parsed_version.major, parsed_version.minor, parsed_version.micro, 0)
    version_resource = VSVersionInfo(
        ffi=FixedFileInfo(filevers=numeric_version, prodvers=numeric_version, fileType=1),
        kids=[
            StringFileInfo([StringTable('040904b0', [
                StringStruct('FileDescription', branding['APP_NAME']),
                StringStruct('FileVersion', app_version),
                StringStruct('OriginalFilename', 'KokoroListeningStudio.exe'),
                StringStruct('ProductName', branding['APP_NAME']),
                StringStruct('ProductVersion', app_version),
            ])]),
            VarFileInfo([VarStruct('Translation', [1033, 1200])]),
        ],
    )

pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name='KokoroListeningStudio',
    console=False,
    icon=str(logo.with_suffix('.ico')) if is_windows else None,
    version=version_resource,
    target_arch='arm64' if is_macos else None,
)
bundle = COLLECT(
    exe,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    name='KokoroListeningStudio',
)

if is_macos:
    app = BUNDLE(
        bundle,
        name=f'{branding["APP_NAME"]}.app',
        icon=str(logo.with_suffix('.icns')),
        bundle_identifier='org.kokorolisteningstudio.desktop',
        version=app_version,
        info_plist={'CFBundleVersion': app_version},
    )
