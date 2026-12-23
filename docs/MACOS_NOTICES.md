# macOS component notices

Dialogue Listening Studio is released under the MIT license. The arm64 candidate has separate notices for its bundled native dependencies. Use the file hashes in `macos-inventory.json` and the versions in `validated-environment.txt` to identify the build.

| Component | Source and use |
| --- | --- |
| Qt and PySide6 6.12.0 | The app uses Qt Widgets and the AVFoundation media backend for WAV preview. The packaged Qt notices provide LGPL-3.0 and GPL texts. [Qt 6.12.0 source archives](https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/) · [PySide6 and Shiboken 6.12.0 source](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.0-src/) · [Qt licensing](https://doc.qt.io/qt-6/licensing.html) |
| eSpeak NG 1.52.0 | The dylib and voice data are built from the pinned source archive. The bundle carries upstream licenses, the loader's MIT license and `build-info.json` with source hash, toolchain, patches, flags and data hashes. [eSpeak source archive](https://codeload.github.com/espeak-ng/espeak-ng/tar.gz/refs/tags/1.52.0) · [Loader source](https://github.com/thewh1teagle/espeakng-loader/tree/0ddc87adf77e5850d7eeb542ac8a87d421b64daa) |
| ONNX Runtime 1.32.0 | The CPU runtime runs the pinned Kokoro model locally. [ONNX Runtime source](https://github.com/microsoft/onnxruntime/tree/v1.32.0) |
| NumPy 2.4.6 | NumPy handles PCM processing and pitch adjustment. The package includes its wheel notices. [NumPy source](https://github.com/numpy/numpy/tree/v2.4.6) |
| PyInstaller 6.22.3 | PyInstaller creates the executable bundle. [Bootloader source, license and exception](https://github.com/pyinstaller/pyinstaller/tree/v6.22.3) |
| FFmpeg | MP3 export invokes a separately installed encoder with `libmp3lame`. The bundle inventory rejects FFmpeg libraries and executables and the Qt FFmpeg media plugin. [FFmpeg project](https://ffmpeg.org/) |

The build excludes Qt Virtual Keyboard and the optional Hugging Face Xet extension. Kokoro audio assets are downloaded on demand as specified in the privacy policy.

The 0.2.4 handoff includes `DialogueListeningStudio-0.2.4-macOS-Qt-Notices.zip` for the exact app ZIP. All 37 shipped Qt frameworks and plugins matched the arm64 code sections in the official macOS Qt 6.12.0 SDK. The five SDK SPDX documents identify 45 reachable third-party attribution records. The companion archive includes those records, the vendor license texts, and the module source archive hashes. A separate comparison matched 63 Qt, PySide, Shiboken, NumPy and ONNX Runtime code sections to the published wheels. These are code-section comparisons and preserve the distinction between identified machine code and bundle signatures. [macOS Qt SDK repository](https://download.qt.io/online/qtsdkrepository/mac_x64/desktop/qt6_6120/qt6_6120/) · [Qt SPDX documentation](https://doc.qt.io/qt-6/sbom.html)

Keep the companion notices, matching source archives and checksum manifest available with the distribution.

The local voice library and unsaved draft candidate has app ZIP SHA-256 `27ee738732a9662f7b4f6e9638f695d1b5d0b1b5238c1487a30770d47c06d1c8`. Its matching Qt notices ZIP has SHA-256 `2bc207c9faa6fc99077463acf58d3959e85c89ed699937c7bbe68e635713ca38`. Verification matched 37 Qt SDK code sections, 63 code sections from five wheels, and all 364 eSpeak data file hashes in the bundled build record. The eSpeak dylib's arm64 code section matches the earlier preview. [Native run, attempt 2](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51140733199/attempts/2)

## Deployment metadata in the 0.2.4 preview

Static inspection of the approved ZIP found an arm64 Mach-O slice in all 196 native files inspected. Eleven PySide6 and Shiboken bindings mark macOS 26 in their arm64 deployment commands. The matching upstream wheel members carry the same values, while the wheel filenames specify macOS 14. The exact app ZIP passed playback and export on the macOS 15.8.3 runner. Use that verified runtime result when describing the preview and record the Finder test version separately. [PySide6 Essentials wheel](https://pypi.org/project/PySide6-Essentials/6.12.0/#files) · [PySide6 Addons wheel](https://pypi.org/project/PySide6-Addons/6.12.0/#files) · [Apple silicon acceptance](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51057720724)
