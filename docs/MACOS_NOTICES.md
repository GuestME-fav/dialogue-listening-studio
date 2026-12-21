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

Before promoting an arm64 candidate, match the shipped Qt frameworks, plugins and bindings to the corresponding SDK and wheels and resolve their module-specific attributions. Keep the matching source archives available with the release.
