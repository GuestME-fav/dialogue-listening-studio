# Windows x64 0.1.3 installer inventory

The SHA-256 of `KokoroListeningStudio-Setup.exe` matched `SHA256.txt` in `release/windows-x64-0.1.3/`. All **9,484 files** in the portable package matched their installed copies by SHA-256. Inno Setup generated additional uninstaller files. The test used a separate per-user directory and uninstalled the application after collecting the inventory.

`release/windows-x64-0.1.3/windows-components.json` records distribution metadata, modules in the PyInstaller archive, library-reported versions, license notice paths and SHA-256 checksums for 15 representative files. The report's SHA-256 is `4bfff92797d9842f0f1c728191f0267f6120bdbf13fe526f9c28b6e3f1e8e63d`.

## Components to review before distribution

| Component | Observed evidence and licensing |
| --- | --- |
| FFmpeg CLI from `imageio-ffmpeg` 0.8.1 | The MP3 encoder identified itself as Gyan's 9.0.2 Essentials build. Its configuration included `--enable-gpl`, `--enable-version3` and `--enable-libmp3lame`. The executable reported GPL v3 or later with `-L`. [FFmpeg](https://ffmpeg.org/legal.html) · [Build provider](https://www.gyan.dev/ffmpeg/builds/) |
| Qt Multimedia FFmpeg | The DLL reported 9.0.1 and `avcodec_license()` reported LGPL 2.1 or later. This copy was used for playback and had its own build configuration. [Qt Multimedia](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html) |
| Qt 6.12.0, PySide6, Qt PDF and Qt Virtual Keyboard | The installed DLLs and plugins included `qpdf.dll` importing `Qt6Pdf.dll` and `qtvirtualkeyboardplugin.dll` importing `Qt6VirtualKeyboard.dll`. Qt publishes Qt Virtual Keyboard under GPL v3 or a commercial license. [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) · [Qt Virtual Keyboard](https://doc.qt.io/qt-6/qtvirtualkeyboard-index.html#licenses-and-attributions) |
| eSpeak NG 1.52.0 and `phonemizer-fork` 3.3.2 | `espeakng-loader` 0.2.4 packaged the eSpeak NG DLL and voice data. Upstream eSpeak NG and the `phonemizer-fork` metadata specify GPL v3 or later. The latter included a license file. [eSpeak NG](https://github.com/espeak-ng/espeak-ng#license-information) · [espeakng-loader](https://pypi.org/project/espeakng-loader/0.2.4/) · [phonemizer-fork](https://pypi.org/project/phonemizer-fork/3.3.2/) |
| SoundFile 0.14.0 and libsndfile 1.2.2 | SoundFile's metadata specifies BSD 3-Clause. The license for the libsndfile DLL is LGPL 2.1 in `_soundfile_data/COPYING`. [libsndfile 1.2.2](https://github.com/libsndfile/libsndfile/blob/1.2.2/COPYING) |
| CPython, NumPy and PyTorch | `python311.dll` reported 3.11.18. NumPy 2.4.6 and PyTorch 2.15.0+cpu included distribution metadata and different license texts for individual components. The report lists the Windows runtime DLLs separately for license review. [CPython license](https://docs.python.org/3.11/license.html) |
| spaCy model and Kokoro assets | The installer bundled `en_core_web_sm` 3.8.0. Its `meta.json` records MIT and lists data sources separately. The package included Kokoro 0.9.4 code. The app retrieved model and voice files from Hugging Face on demand. The inventory found no `.pt`, `.pth`, `.safetensors` or `.onnx` files. The model card identifies the weights as Apache-2.0 and documents the voices separately. [spaCy](https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0) · [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M) · [Voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) |

## Differences from the build environment

- `validated-environment.txt` listed 112 packages. The installed copy contained 93 `dist-info` records, 92 of which matched the recorded build versions. The other record was setuptools 79.0.1, which `pip freeze` omits by default on Python 3.11. These counts come from different sources. [pip freeze documentation](https://pip.pypa.io/en/stable/cli/pip_freeze/)
- The installed copy lacked separate PySide6 metadata but included its DLLs and archive modules. The same archive also contained `_pytest` and `iniconfig`. Use the installed files and archive members to verify removals when reducing the package.
- The Qt and eSpeak NG directories contained no files matching `LICENSE`, `COPYING`, `NOTICE` or `COPYRIGHT`. The `espeakng-loader` and `tokenizers` metadata also required a comparison with their release-specific source licenses.

## Follow-up identified by the inventory

1. Remove Qt PDF, Qt Virtual Keyboard and unnecessary test modules. Verify packaged startup, offline synthesis, text entry, playback and WAV/MP3 export after the change.
2. Prepare notices and trace the exact source for bundled binaries, beginning with both FFmpeg builds, Qt and eSpeak NG. Record PyInstaller and Inno Setup compiler terms separately. The build used Inno Setup 6.7.4 in the compiler's `Non-commercial use only` mode. [PyInstaller](https://pyinstaller.org/en/stable/license.html) · [Inno Setup license](https://jrsoftware.org/files/is/license.txt) · [Inno Setup publisher](https://jrsoftware.org/inno-setup)
3. Confirm the project license with the owner after reviewing the final distribution. Review the licenses, attribution and versions separately if the distribution begins to bundle model weights or voice files.
