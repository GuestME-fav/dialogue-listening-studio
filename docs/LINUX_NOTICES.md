# Linux component notices

Dialogue Listening Studio is distributed under the MIT license. The Linux packages use the following open-source components. The build records the installed wheel versions in `linux-dependencies.txt`.

| Component | Source and use |
| --- | --- |
| Qt, PySide6 and Shiboken 6.12.1 | Qt Widgets and Qt Multimedia provide the desktop and WAV playback. The bundle includes LGPL and GPL texts and Python wheel notices. [Qt modules](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/) · [PySide6 source](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.1-src/) |
| FFmpeg libraries from the Qt wheel | Qt Multimedia uses the wheel's FFmpeg libraries for playback. The system FFmpeg command encodes MP3 exports. [Qt playback and build sources](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html) · [FFmpeg sources](https://ffmpeg.org/download.html) |
| NumPy 2.4.6 | NumPy processes PCM audio and pitch. The wheel includes its third-party notices. [NumPy source](https://github.com/numpy/numpy/tree/v2.4.6) |
| PyInstaller 6.22.3 | PyInstaller packages the Python app and its dependencies. [Bootloader, license and exception](https://github.com/pyinstaller/pyinstaller/tree/v6.22.3) · [Python 3.11 sources](https://www.python.org/downloads/source/) |
| Truststore 0.10.5 | Truststore uses the native certificate store to verify downloads. [Truststore source](https://github.com/sethmlarson/truststore/tree/0.10.5) |
| AppImage Type 2 runtime | The AppImage embeds the Type 2 launcher. The build pins the runtime downloaded from the official source project. [Runtime source and license](https://github.com/AppImage/type2-runtime) |

The shared expressive model and speech.cpp executable are verified first-use downloads. Their model and runtime notices are on the [public dependencies page](PUBLIC_DEPENDENCIES.md).
