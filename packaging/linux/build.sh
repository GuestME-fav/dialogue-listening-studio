#!/usr/bin/env bash
set -euo pipefail

project="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$project"
[[ "$(uname -s):$(uname -m)" == Linux:x86_64 ]]
python="${PYTHON:-python3.11}"
work="$(realpath -m "${KOKORO_BUILD_ROOT:-.build/linux-x64}")"
release="$(realpath -m "${KOKORO_RELEASE_ROOT:-release/linux-x64}")"
mkdir -p -- "$work" "$release"
if [[ -n "$(ls -A -- "$release")" ]]; then
    echo "Select an empty Linux release directory." >&2
    exit 1
fi

"$python" -m venv "$work/venv"
python="$work/venv/bin/python"
"$python" -m pip install --only-binary=:all: -r packaging/linux/requirements-x64.txt
"$python" -m pip install --no-deps --no-build-isolation .
"$python" -m pip check
version="$("$python" -c 'from importlib.metadata import version; print(version("kokoro-listening-studio"))')"
"$python" -m PyInstaller --noconfirm --clean --distpath "$work/dist" \
    --workpath "$work/pyinstaller" packaging/studio.spec

stage="$(mktemp -d "$work/packages.XXXXXXXX")"
appdir="$stage/DialogueListeningStudio.AppDir"
name=dialogue-listening-studio
install -d "$appdir/usr/lib" "$appdir/usr/bin" "$appdir/usr/share/applications" \
    "$appdir/usr/share/icons/hicolor/192x192/apps"
cp -a "$work/dist/KokoroListeningStudio" "$appdir/usr/lib/$name"
ln -s "../lib/$name/KokoroListeningStudio" "$appdir/usr/bin/$name"
install -m 0644 "packaging/linux/$name.desktop" "$appdir/usr/share/applications/"
install -m 0644 src/kokoro_studio/assets/studio.png \
    "$appdir/usr/share/icons/hicolor/192x192/apps/$name.png"
ln -s "usr/share/applications/$name.desktop" "$appdir/$name.desktop"
ln -s "usr/share/icons/hicolor/192x192/apps/$name.png" "$appdir/$name.png"
cat > "$appdir/AppRun" <<'EOF'
#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
exec "$here/usr/bin/dialogue-listening-studio" "$@"
EOF
chmod 0755 "$appdir/AppRun"
desktop-file-validate "$appdir/$name.desktop"

# The verified tool and runtime are separate downloads. Creating an AppImage
# requires no FUSE mount on the build host.
tool="$work/appimagetool.AppImage"
runtime="$work/appimage-runtime-x86_64"
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
    --output "$tool" https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
echo "e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03  $tool" | sha256sum --check -
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
    --output "$runtime" https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64
echo "617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46  $runtime" | sha256sum --check -
chmod 0755 "$tool"
appimage="DialogueListeningStudio-$version-linux-x86_64.AppImage"
ARCH=x86_64 "$tool" --appimage-extract-and-run --runtime-file "$runtime" \
    "$appdir" "$stage/$appimage"

debroot="$stage/deb"
install -d "$debroot/DEBIAN"
mv "$appdir/usr" "$debroot/usr"
cat > "$debroot/DEBIAN/control" <<EOF
Package: $name
Version: $version
Architecture: amd64
Section: sound
Priority: optional
Maintainer: Dialogue Listening Studio <GuestME-fav@users.noreply.github.com>
Depends: libc6 (>= 2.35), ca-certificates, ffmpeg, libstdc++6, libgl1, libegl1, libfontconfig1, libglib2.0-0t64 | libglib2.0-0, libdbus-1-3, libx11-6, libx11-xcb1, libxcb-cursor0, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-randr0, libxcb-render-util0, libxcb-shape0, libxcb-sync1, libxcb-xfixes0, libxcb-xinerama0, libxkbcommon-x11-0, libpulse0, libpipewire-0.3-0t64 | libpipewire-0.3-0, libasound2t64 | libasound2
Homepage: https://github.com/GuestME-fav/dialogue-listening-studio
Description: Create listening exercises with local speech synthesis
 Write dialogue, direct four expressive voices and export audio from the desktop.
 The speech assets are downloaded from the Voices page when needed.
EOF
install -d "$debroot/usr/share/doc/$name"
install -m 0644 LICENSE "$debroot/usr/share/doc/$name/copyright"
install -m 0644 docs/LINUX_NOTICES.md "$debroot/usr/share/doc/$name/"
deb="${name}_${version}_amd64.deb"
dpkg-deb --root-owner-group -Zxz --build "$debroot" "$stage/$deb"
mv "$stage/$appimage" "$stage/$deb" "$release/"
(
    cd "$release"
    sha256sum -- "$appimage" "$deb" > SHA256SUMS-linux-x86_64.txt
)
"$python" -m pip freeze > "$release/linux-dependencies.txt"
if git rev-parse HEAD >/dev/null 2>&1; then
    git rev-parse HEAD > "$release/linux-build-source.txt"
fi
