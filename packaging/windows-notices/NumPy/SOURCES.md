# NumPy and OpenBLAS sources for Windows

The Windows build starts with the PyPI NumPy 2.4.6 Windows x64 wheel for CPython 3.11. `BUILD-INFO.json` records its SHA-256 and the packed result. [NumPy 2.4.6 wheel](https://pypi.org/project/numpy/2.4.6/#files) · [NumPy 2.4.6 source](https://github.com/numpy/numpy/tree/v2.4.6)

`scripts/build_numpy_windows.py` changes the imported C++ runtime library name in two extensions to `msvcp140.dll` and omits the wheel's private copy of the runtime. It checks the import table and preserves the executable code. The OpenBLAS DLL and license files remain byte-identical to the PyPI wheel. The included NumPy license identifies the OpenBLAS variant and upstream source. [SciPy OpenBLAS wheel sources](https://github.com/MacPython/openblas-libs)

Windows uses the Microsoft Visual C++ v14 Redistributable x64 installed separately on the machine. [Microsoft download and compatibility information](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist)
