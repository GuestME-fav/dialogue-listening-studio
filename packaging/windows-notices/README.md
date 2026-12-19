# Third-party notices for Dialogue Listening Studio on Windows

Open this folder beside `KokoroListeningStudio.exe` in the installed or portable app. The application's MIT license is in `LICENSE.txt` beside the executable. Additional license files supplied by Python packages are in the corresponding `_internal` package and metadata directories.

| Component | Notices in this folder | Upstream |
| --- | --- | --- |
| Qt, PySide6 and Shiboken 6.12.1 | [Qt/](Qt/) contains the open-source license texts and notices for the bundled native files. | [Module and plugin source references](Qt/SOURCES.md) |
| eSpeak NG 1.52.0 and phonemizer-fork 3.3.2 | [eSpeak-NG/](eSpeak-NG/) contains the eSpeak NG license files, the loader's MIT license and the license supplied in the phonemizer-fork wheel. | [eSpeak NG and loader source references](eSpeak-NG/SOURCES.md) |
| CPython 3.11 | [CPython/LICENSE.txt](CPython/LICENSE.txt) comes from the Python installation used for this build. | [Python license and history](https://docs.python.org/3.11/license.html) |
| NumPy 2.4.6 and OpenBLAS | [NumPy/](NumPy/SOURCES.md) contains the wheel licenses and records the local build change for the Windows C++ runtime. | [NumPy 2.4.6](https://github.com/numpy/numpy/tree/v2.4.6) |
| ONNX Runtime 1.32.0 | [ONNX-Runtime/](ONNX-Runtime/SOURCES.md) contains the MIT license, third-party notices and file hashes. | [ONNX Runtime 1.32.0](https://github.com/microsoft/onnxruntime/tree/v1.32.0) |
| num2words 0.5.14 | [num2words/COPYING](num2words/COPYING) contains the LGPL terms from the wheel. | [num2words source distribution](https://pypi.org/project/num2words/0.5.14/#files) |
| PyInstaller 6.22.3 | [PyInstaller/COPYING.txt](PyInstaller/COPYING.txt) contains the GPL terms and bootloader exception. | [PyInstaller source distribution](https://pypi.org/project/pyinstaller/6.22.3/#files) |

After closing the application, users can replace `_internal/num2words/` and `_internal/phonemizer/` with compatible Python sources and relaunch. The source distributions are published with SHA-256 checksums. [num2words 0.5.14](https://pypi.org/project/num2words/0.5.14/#files) · [phonemizer-fork 3.3.2](https://pypi.org/project/phonemizer-fork/3.3.2/#files)

Windows uses Qt's Windows Media Foundation backend to preview WAV files. MP3 export uses FFmpeg with `libmp3lame` installed separately on the user's machine.

Kokoro-82M weights and voices are downloaded separately at runtime. See the publisher's [model card and dataset credits](https://huggingface.co/hexgrad/Kokoro-82M/blob/f3ff3571791e39611d31c381e3a41a3af07b4987/README.md).
