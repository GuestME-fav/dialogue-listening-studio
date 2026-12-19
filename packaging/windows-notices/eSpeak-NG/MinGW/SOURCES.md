# Toolchain libraries in the source-built eSpeak NG DLL

The eSpeak NG Windows build statically links GCC runtime libraries, MinGW-w64 startup code and winpthreads. The compiler is MSYS2 UCRT64 GCC 16.2.0-7. MinGW-w64 CRT and winpthreads are from package revision 14.0.0.r777.g38da246f8-2. The license files in these directories come from the installed packages.

| Library | Notices | MSYS2 source and build recipe | SHA-256 |
| --- | --- | --- | --- |
| libgcc and libstdc++ | [GNU GPL v3](GCC/COPYING3) and [GCC Runtime Library Exception](GCC/COPYING.RUNTIME) | [mingw-w64-gcc-16.2.0-7](https://mirror.msys2.org/mingw/sources/mingw-w64-gcc-16.2.0-7.src.tar.zst) | `bdd1b2cd820cd67d38b42a174180bdd589b80b97af1a8b042d6c4da9176bac93` |
| MinGW-w64 CRT | [COPYING](CRT/COPYING), [runtime notices](CRT/COPYING.MinGW-w64-runtime.txt) and [MinGW-w64 notices](CRT/COPYING.MinGW-w64.txt) | [mingw-w64-crt-14.0.0.r777.g38da246f8-2](https://mirror.msys2.org/mingw/sources/mingw-w64-crt-14.0.0.r777.g38da246f8-2.src.tar.zst) | `21652f591b9a7230b89ff0635c86eb0c9fabb90fef31527325ccea2f357b5566` |
| winpthreads | [COPYING](Winpthreads/COPYING) | [mingw-w64-winpthreads-14.0.0.r777.g38da246f8-2](https://mirror.msys2.org/mingw/sources/mingw-w64-winpthreads-14.0.0.r777.g38da246f8-2.src.tar.zst) | `7d9ae822487749732b49471da08490e239f3d690ff23faf6e18fe4faa5913c7a` |

The Windows library imports in the reviewed DLL are system libraries. The statically linked library code was identified separately using defined symbols such as `_Unwind_Resume`, `__cxa_throw`, `__mingw_pformat` and `pthread_create`.
