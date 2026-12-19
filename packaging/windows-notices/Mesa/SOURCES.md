# Qt software OpenGL renderer

The archived Qt `opengl32sw.dll` and the file from the PySide6 Essentials 6.12.0 Windows x64 wheel have identical PE contents after excluding the certificate table and its signing fields. The binary identifies Mesa 11.2.2 and LLVM 3.6.2. The notices in this directory come from those versions.

- [Qt Windows renderer archive and checksums](https://download.qt.io/development_releases/prebuilt/llvmpipe/windows/)
- [Mesa 11.2.2 release source](https://archive.mesa3d.org/older-versions/11.x/11.2.2/)
- [LLVM 3.6.2 release source and license](https://releases.llvm.org/3.6.2/)

These references identify the published renderer and upstream release trees. The exact Qt renderer build flags, applied patches and linked component list still need to be verified for distribution of this binary.
