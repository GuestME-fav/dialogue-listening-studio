# SoundFile and libsndfile source references

The `libsndfile_x64.dll` from SoundFile 0.14.0 is libsndfile 1.2.2. It matches the library from the submodule recorded by the SoundFile release. The Windows triplet builds libsndfile as a DLL and sets its dependencies to static linkage. The `license_notes.md` from the wheel credits those codec libraries.

| Component | Source |
| --- | --- |
| SoundFile 0.14.0 | [Python source release](https://github.com/bastibe/python-soundfile/tree/0.14.0) |
| libsndfile 1.2.2 | [Upstream source release](https://github.com/libsndfile/libsndfile/releases/tag/1.2.2) and [Windows binary submodule](https://github.com/bastibe/libsndfile-binaries/tree/a3e6f9769d0c7e91d2d036cf0fdbe5b4bbf18b87) |
| FLAC 1.4.3 | [Source release](https://downloads.xiph.org/releases/flac/flac-1.4.3.tar.xz) |
| libvorbis 1.3.7 | [Source release](https://downloads.xiph.org/releases/vorbis/libvorbis-1.3.7.tar.xz) |
| Opus 1.5.2 | [Source release](https://downloads.xiph.org/releases/opus/opus-1.5.2.tar.gz) |

The DLL identifies the FLAC, libvorbis and Opus versions above. The build invokes `vcpkg update` without pinning the revision. Exact port revisions and patches, the compiler version and the exact Ogg, LAME and mpg123 releases still need to be confirmed. [Windows build workflow](https://github.com/bastibe/libsndfile-binaries/blob/a3e6f9769d0c7e91d2d036cf0fdbe5b4bbf18b87/.github/workflows/build-libs.yml)
