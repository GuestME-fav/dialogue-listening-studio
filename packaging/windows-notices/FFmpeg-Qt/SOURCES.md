# FFmpeg shared libraries for Qt Multimedia

The five FFmpeg 9.0.1 DLLs come from the PySide6 Addons 6.12.0 Windows x64 wheel and match the official Qt 6.12.0 Windows x64 SDK media package after excluding PE signing fields. The attribution file and text under `Qt-attributions/` are from the Qt Multimedia 6.12.0 source archive. Qt's [SDK attribution records](../Qt/SDK-ATTRIBUTIONS.md) describe dependencies of those binaries.

- [FFmpeg 9.0.1 release source](https://ffmpeg.org/releases/ffmpeg-9.0.1.tar.gz)
- [Qt Windows shared FFmpeg recipe](https://github.com/qt/qt5/blob/ef25002ed292b132d1ed3246bfcee1d24a9cd966/coin/provisioning/common/windows/install-ffmpeg.ps1)
- [Common FFmpeg build options used by Qt](https://github.com/qt/qt5/blob/ef25002ed292b132d1ed3246bfcee1d24a9cd966/coin/provisioning/common/shared/ffmpeg_config_options.txt)

The options in the packaged `avcodec-63.dll` match the Qt recipe for Windows x64 and identify the zlib 1.3.1 build path. The zlib license here is from that [upstream zlib release](https://zlib.net/fossils/zlib-1.3.1.tar.gz). The exact toolchain, dependency builds and any additional patches applied to the wheel binaries still need to be verified.
