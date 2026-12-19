# Qt and Qt for Python source references

These references apply to the PySide6 Essentials, PySide6 Addons and Shiboken6 6.12.1 Windows x64 wheels. [PROVENANCE.json](PROVENANCE.json) records the wheels, source archives, SDK packages, native files and license texts with their SHA-256 values.

| Files in the Windows bundle | Source archive |
| --- | --- |
| Qt Core, GUI, Network, OpenGL and Widgets. Windows platform, TLS and network plugins, Windows styles, TUIO, GIF, ICO and JPEG plugins | [qtbase](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtbase-everywhere-src-6.12.1.tar.xz) |
| Qt QML, QML Meta, QML Models, QML Worker Script and Qt Quick | [qtdeclarative](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtdeclarative-everywhere-src-6.12.1.tar.xz) |
| Qt SVG, SVG icon engine and SVG image plugin | [qtsvg](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtsvg-everywhere-src-6.12.1.tar.xz) |
| ICNS, TGA, TIFF, WBMP and WebP image plugins | [qtimageformats](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtimageformats-everywhere-src-6.12.1.tar.xz) |
| Qt Multimedia, Multimedia Widgets and Windows Media Foundation plugin | [qtmultimedia](https://download.qt.io/official_releases/qt/6.12/6.12.1/submodules/qtmultimedia-everywhere-src-6.12.1.tar.xz) |
| PySide6 binding modules and runtime, Shiboken6 | [PySide/Shiboken source package](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.1-src/pyside-setup-everywhere-src-6.12.1.tar.xz) |

The [SDK attribution list](SDK-ATTRIBUTIONS.md) links the 46 reachable third-party records to their license texts. The `libjpeg-turbo/`, `libtiff/`, `libwebp/` and `Multimedia/` directories preserve supplemental notices from the same Qt source archives.

Qt libraries and bindings are loaded as shared libraries from `_internal/PySide6` and `_internal/shiboken6`. To test compatible modified libraries, keep a copy of the portable folder, close the application and replace the appropriate libraries and plugins at those paths. Keep the Qt framework, PySide6 and Shiboken versions and Windows x64 ABI compatible. The upstream build documentation covers building bindings from the source release with `--limited-api=yes`. [Build Qt for Python from source](https://doc.qt.io/qtforpython-6/building_from_source/index.html)
