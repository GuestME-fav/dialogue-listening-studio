# Build an Apple silicon macOS candidate

A Mac with Apple silicon or an arm64 macOS runner can verify the runtime and produce an `.app`. The 0.2.4 voice library and unsaved draft candidate passed on the hosted macOS 15.8.3 arm64 runner. Local Mac builds require the Xcode Command Line Tools, CMake and Ninja. [0.2.4 build and test run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51140733199/attempts/2)

## Check the host before installing dependencies

Run these read-only commands from the project directory on the Mac that will build the app.

```bash
uname -m
sw_vers -productVersion
sysctl hw.logicalcpu hw.memsize
df -h . "${TMPDIR:-/tmp}"
xcode-select -p
cmake --version
ninja --version
python3.11 -c 'import platform, sys; print(platform.machine(), sys.version.split()[0])'
```

Confirm that the operating system and Python both report `arm64`. Check free space on the checkout volume, in temporary storage, and in the volume selected by `--build-root` if you override it. The first build needs space for a venv, model cache, build workspace, app bundle, and ZIP. Install Python 3.11 arm64 or the Xcode Command Line Tools if needed, then check again. Apple's macOS VM procedure requires an Apple silicon host. [Apple Virtualization](https://developer.apple.com/documentation/virtualization/running-macos-in-a-virtual-machine-on-apple-silicon)

## Build on macOS

When transferring from Windows, use the source ZIP for the same version. Run `shasum -a 256 -c kokoro-listening-studio-0.2.4-source.zip.sha256` next to the archive, or use the checksum filename supplied with the handoff. Extract the ZIP and open the directory containing `pyproject.toml`. Run the repository's local CI entry point on the Mac.

```bash
python3.11 scripts/ci.py build --macos-dmg
```

Run this command directly on an Apple silicon Mac or inside a macOS arm64 guest on an Apple silicon host. The Windows CI verification job covers workflow syntax and shared tests. Packaging and the extracted-app acceptance step use macOS tools and AVFoundation in the arm64 build environment. [Apple Virtualization](https://developer.apple.com/documentation/virtualization/running-macos-in-a-virtual-machine-on-apple-silicon) · [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

The GitHub job runs the same command from the unpacked source ZIP that it ships with the app. Before pushing to `qa/macos-arm64`, run `python scripts/ci.py verify` locally. Pushes to that branch trigger the native packaging workflow, which checks the ZIP SHA-256 and verifies `SOURCE-MANIFEST.sha256` against the extracted files. The command runs `packaging/macos/build.sh` with the active Python 3.11. The script creates a platform venv, applies `packaging/macos/requirements-arm64.txt`, builds eSpeak with CMake and Ninja from the pinned source, and checks Ruff, Qt, FFmpeg and Kokoro before packaging. The first run downloads dependencies, the model and voices, followed by offline integration tests. Set `KOKORO_ESPEAK_ARCHIVE` to use a previously downloaded source archive. Use `--build-root` to change temporary build storage and `--release-root` to save a new handoff to an empty directory. When invoking Bash directly, set `PYTHON`, `KOKORO_BUILD_ROOT`, and `KOKORO_RELEASE_ROOT` as needed.

The spaCy model uses a separate wheel with a pinned SHA-256. The packaged app previews WAV through AVFoundation. To export MP3, install FFmpeg with `libmp3lame` on PATH or in `/opt/homebrew/bin`. The source tests can use the encoder supplied by `imageio-ffmpeg`. [FFmpeg downloads](https://ffmpeg.org/download.html) · [Qt media backends](https://doc.qt.io/qt-6/qtmultimedia-index.html#native-backends)

PyInstaller creates `Dialogue Listening Studio.app`. The script checks its arm64 executable and ad hoc signature, loads the packaged eSpeak library with US and UK voice data, verifies audio-session initialization, and creates a ZIP with `ditto` to preserve the bundle. With `--macos-dmg`, CI tests the ZIP first and then builds and verifies a DMG from that same ZIP. The handoff contains both packages, both checksum lists, the dependency versions and the JSON reports. Use `python3.11 scripts/ci.py build` for the ZIP only. **macOS Apple Silicon candidate** uses the `macos-15` runner. The ONNX Runtime wheel for Python 3.11 arm64 requires macOS 14 or later. [ONNX Runtime wheels](https://pypi.org/project/onnxruntime/1.32.0/#files) · [PyInstaller on macOS](https://pyinstaller.org/en/stable/feature-notes.html#macos-multi-arch-support)

## Acceptance on a Mac

The build extracts the finished ZIP, verifies its ad hoc signature, and runs the extracted `.app` with `--verify-bundle` and a new temporary test directory. Four speakers share two preloaded US and UK voice presets and use distinct pitches in offline mode. The check verifies playback progress and seeking, Unicode WAV and MP3 exports, and the names, voices, pitches and WAV from a reopened project. It confirms that deletion reclaims database space while preserving the exports. It checks audio session cleanup and decodes the MP3 with the external encoder. `macos-bundle-acceptance.json` records the results and the exact ZIP's SHA-256.

Use the first-open checklist on a Mac to record the macOS version and any Finder warning. For full acceptance, generate a dialogue with US and UK voices and four different speaker pitch values. Save and reopen the project, then confirm the values are restored. Listen, seek with the mouse and keyboard, and save WAV and MP3 to Unicode paths. Disconnect the network and repeat with downloaded voices. Check the eSpeak cache, logs in `~/Library/Logs/KokoroListeningStudio/`, and temporary audio cleanup after exit. Establish the minimum macOS version from tested systems. [Finder checklist](docs/MACOS_FINDER_QA.md)

The ZIP is an acceptance candidate. Gatekeeper checks Developer ID and notarization by default for apps downloaded outside the App Store. Apple Developer Program enrollment is a separate distribution decision. Building from source and running the hosted QA job use the free toolchain. [Gatekeeper](https://support.apple.com/en-us/102445) · [Apple Developer Program membership](https://developer.apple.com/programs/whats-included/)

## Binary release review

The 0.2.1 acceptance ZIP contains the `imageio-ffmpeg` command-line encoder, the Qt FFmpeg media plugin and its media libraries, and the eSpeak NG libraries from the loader wheel. Keep this archive identified as QA. Prepare platform-specific notices and corresponding source records before creating a macOS release asset. The reviewed Windows notices cover a different set of native files. [FFmpeg source and license checklist](https://ffmpeg.org/legal.html) · [Qt platform media backends](https://doc.qt.io/qt-6/qtmultimedia-index.html#native-backends)

The current recipe uses AVFoundation and a separately installed FFmpeg and builds eSpeak from pinned source. The 0.2.4 handoff records exact-bundle playback and exports, and includes a companion archive for the Qt module and plugin attributions. Carry the companion archive, source references, and checksums with the release. Confirm the public signature status before promotion. [macOS component notices](docs/MACOS_NOTICES.md)

## Use a macOS runner from Windows

1. Push the candidate commit and `.github/workflows/macos.yml` to `qa/macos-arm64`. The branch runs on the standard GitHub-hosted arm64 runner, which is free for public repositories. [GitHub-hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
2. Open **macOS Apple Silicon candidate** under **Actions** to view the build. When the workflow is present on the default branch, repository maintainers can also start it manually for a chosen branch. [Manual workflow runs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
3. After the job passes, download `Dialogue-Listening-Studio-macOS-arm64` within one day. Save the tested packages, source ZIP and release evidence together. From the artifact directory run `shasum -a 256 -c SHA256SUMS-HANDOFF.txt` on a Mac or compare the recorded digests with `Get-FileHash` on Windows. Check the commit, workflow run and run attempt in `macos-build-source.txt` against GitHub before tagging. `validated-environment.txt` records the dependency versions used on the runner.

The job runs the preview verifier before upload. Run it again from the project directory after downloading the artifact. Use the ZIP SHA-256 from the completed arm64 job.

```text
python scripts/verify_macos_release.py <app-zip> <sha256> <macos-inventory.json> <macos-bundle-acceptance.json> --version 0.2.4
```

The verifier runs on Windows or macOS. It checks the bundle version and arm64 executable, recalculates the full file inventory, and requires all four pitch values and the local project and audio results from the exact ZIP. The runner verifies the ad hoc signature and exercises the packaged app. Save the successful runner link alongside the preview assets.

## Create a Finder disk image

Use macOS arm64 and the SHA-256 of the accepted app ZIP.

```text
python scripts/build_macos_dmg.py <app-zip> <sha256> <output.dmg> --version 0.2.4
```

The image presents the app and an Applications shortcut. The build mounts the image, copies the app to a temporary Applications directory, compares every bundle file and symlink with the accepted ZIP, and checks its signature. The command leaves the DMG and its JSON acceptance report. The standalone `qa/macos-dmg` workflow reproduces the historical preview from its published app ZIP.

## Verify the DMG and a Finder copy

Obtain the files, checksums and JSON reports from the same preview release. The verifier runs on Windows or macOS to bind the DMG to the exact ZIP that passed the arm64 generation and playback checks. It validates the runner's copy checks along with both downloads. [Published 0.2.4 preview assets](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview)

```text
python scripts/verify_macos_release.py <app-zip> <zip-sha256> <macos-inventory.json> <macos-bundle-acceptance.json> --version 0.2.4 --dmg <disk-image> --dmg-sha256 <dmg-sha256> --dmg-build-report <disk-image.json> --report preview-verification.json
```

After the Finder test, run the same command on the Apple silicon Mac with `--copied-app "/Applications/Dialogue Listening Studio.app"` and a fresh `--report` filename. Use the actual app path when it was copied to a separate test folder. Pass `--finder-result opened` or `--finder-result blocked` to record what the tester saw on the first attempt. The script verifies the installed copy byte for byte, checks its native signature and records the presence of quarantine attributes. The report identifies the first-open outcome as the tester's observation. [Finder checklist](docs/MACOS_FINDER_QA.md)

## Test the expressive preview on Apple silicon

Use macOS 15 or later on Apple silicon with native Python 3.11. The approved upstream `speech` executable advertises macOS 15 in its Mach-O deployment target. The adapter verifies the runtime archive and model SHA-256, extracts the standalone executable to temporary storage, and runs inference on the CPU. Use this QA procedure before offering expressive speech on macOS. The published 0.2.4 DMG uses Kokoro.

1. Download the [speech.cpp 0.20.0 macOS arm64 ZIP](https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/speech-0.20.0-macos-arm64-metal.zip) and confirm SHA-256 `51a42cc2b0ad5e084de9f82d9d382af9b777bfeb4f7f058c7fcbc1607940be3a`. Put it and the [pinned Qwen3-TTS GGUF](docs/USER_GUIDE.md#direct-a-characters-voice-on-windows-x64) on a local drive.
2. Run the same native QA entry point used by the manually started **Native expressive speech QA** workflow. The command checks that different directions produce different audio and that the Qt editor can generate and reopen a four-character project and write playable WAV and MP3. Keep the JUnit XML with the tested source revision.

```bash
python scripts/ci.py expressive --runtime-zip "/path/to/runtime.zip" \
  --model "/path/to/model.gguf" --report expressive-macos.xml
```

The workflow uses one Apple silicon runner and has a 12-minute timeout. GitHub requires the workflow on the default branch before it can be dispatched. The original 0.2.4 DMG still needs the separate first-open check from Finder. [Workflow](.github/workflows/macos-expressive.yml) · [Manual workflow requirements](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
