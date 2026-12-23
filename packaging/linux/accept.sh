#!/usr/bin/env bash
set -euo pipefail

# Run the very same files users will download, using an empty Debian 13 home.
packages="$(realpath "$1")"
assets="$(realpath "$2")"
reports="$(realpath -m "$3")"
mkdir -p "$reports"
(
    cd "$packages"
    sha256sum --check SHA256SUMS-linux-x86_64.txt
)
qa="$(mktemp -d)"
trap 'rm -rf -- "$qa"' EXIT
mkdir "$qa/packages"
cp "$packages/"*.deb "$qa/packages/"
docker build -t dls-linux-qa -f packaging/linux/qa.Dockerfile "$qa"

docker run --rm -i --network none \
    --mount "type=bind,src=$packages,dst=/packages,readonly" \
    --mount "type=bind,src=$assets,dst=/assets,readonly" \
    -e LANG=C.UTF-8 \
    -e DLS_EXPRESSIVE_RUNTIME_ZIP=/assets/runtime.zip \
    -e DLS_EXPRESSIVE_MODEL=/assets/model.gguf \
    dls-linux-qa bash -se <<'EOF' | tee "$reports/linux-debian13-acceptance.log"
set -euo pipefail
. /etc/os-release
[[ "$VERSION_CODENAME" = trixie ]]
printf 'Debian %s, %s\n' "$VERSION_ID" "$(getconf GNU_LIBC_VERSION)"
dpkg-query -W dialogue-listening-studio
desktop-file-validate /usr/share/applications/dialogue-listening-studio.desktop
internal=/usr/lib/dialogue-listening-studio/_internal
plugin="$internal/PySide6/Qt/plugins/platforms/libqxcb.so"
dependencies=$(LD_LIBRARY_PATH="$internal" ldd "$plugin")
if grep -F 'not found' <<< "$dependencies"; then
    exit 1
fi
pulseaudio --start --exit-idle-time=-1
sink=$(pactl load-module module-null-sink sink_name=dls_qa)
pactl set-default-sink dls_qa
trap 'pactl unload-module "$sink"' EXIT

work=$(mktemp -d)
appimage=(/packages/*.AppImage)
run_app() {
    output=$1
    shift
    if ! xvfb-run -a "$@" --verify-bundle "$output"; then
        if [[ -f "$output/logs/studio.log" ]]; then
            cat "$output/logs/studio.log" >&2
        fi
        return 1
    fi
}
run_app "$work/deb" dialogue-listening-studio
run_app "$work/appimage" "${appimage[0]}" --appimage-extract-and-run
for mode in deb appimage; do
    report="$work/$mode/bundle-acceptance.json"
    test -s "$report"
    for result in expressive_only generation_stopped_safely playback_advanced generated_and_reopened; do
        grep -Fq "\"$result\": true" "$report"
    done
    printf '%s acceptance\n' "$mode"
    cat "$report"
    for format in wav mp3; do
        audio=("$work/$mode/"*."$format")
        ffmpeg -v error -xerror -i "${audio[0]}" -f null -
    done
done
EOF
