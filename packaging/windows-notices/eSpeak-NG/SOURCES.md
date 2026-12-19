# eSpeak NG source references

The eSpeak NG DLL and language data used by default in QA builds come from espeakng-loader 0.2.4 and match the assets published for the loader's `v0.1.0` release. The loader's source recipe selects eSpeak NG 1.52.0 and configures a shared Release build. The GPL text supplied by phonemizer-fork 3.3.2 is included separately.

- [eSpeak NG 1.52.0 source](https://github.com/espeak-ng/espeak-ng/tree/1.52.0)
- [espeakng-loader 0.2.4 source tree and build files](https://github.com/thewh1teagle/espeakng-loader/tree/146599e29be31bf17d99f0bcb7dbb2f92aef3d95)
- [MIT license in the upstream loader tree](https://github.com/thewh1teagle/espeakng-loader/blob/0ddc87adf77e5850d7eeb542ac8a87d421b64daa/LICENSE)
- [Loader release assets](https://github.com/thewh1teagle/espeakng-loader/releases/tag/v0.1.0)
- [phonemizer-fork 3.3.2 release](https://pypi.org/project/phonemizer-fork/3.3.2/)

The Python loader from wheel 0.2.4 matches `src/espeakng_loader/__init__.py` in commit `0ddc87adf77e5850d7eeb542ac8a87d421b64daa` after normalizing line endings and trailing whitespace. `loader-MIT.txt` is the license from that commit, with SHA-256 `b05c73bb1335b4320ec97edff106b3991c12d0acdc6e899c96f061a15039119f`. The license evidence refers to the Python wrapper. The precise build toolchain for the loader publisher's DLL and data remains unverified.

When `BUILD-INFO.json` is present, Kokoro Listening Studio has rebuilt the eSpeak NG DLL and data using `scripts/build_espeak_windows.py` from the accompanying Kokoro Listening Studio source release. The manifest identifies the eSpeak NG 1.52.0 source archive, local changes, compilation flags, tool versions, and SHA-256 of each file. License texts and source references for the statically linked toolchain libraries are in [MinGW/](MinGW/SOURCES.md).

The current Windows source recipe also preserves source order when compiled dictionary rule groups share the same name. It applies the change directly to the pinned upstream `compiledict.c` and records it in the build manifest.
