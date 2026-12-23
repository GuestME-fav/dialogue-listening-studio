<p align="center">
  <img src="src/kokoro_studio/assets/studio.png" width="82" height="82" alt="Dialogue Listening Studio logo">
</p>

<h1 align="center">Dialogue Listening Studio</h1>

<p align="center">Create and edit English listening exercises with local text-to-speech.</p>

<p align="center">
  <a href="https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.0-preview/DialogueListeningStudio-Windows-x64-Setup.exe">
    <img src="https://img.shields.io/badge/Windows_x64-Download_Setup_.exe-215db0?style=for-the-badge" alt="Download Windows x64 Setup EXE">
  </a>
  <a href="https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.4-macos-preview/DialogueListeningStudio-0.2.4-macos-arm64.dmg">
    <img src="https://img.shields.io/badge/macOS_Apple_silicon-Download_Preview_.dmg-454b58?style=for-the-badge" alt="Download macOS Apple silicon preview DMG">
  </a>
</p>

[Windows release notes and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.0-preview) · [macOS preview notes and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) · [User guide](docs/USER_GUIDE.md) · [Privacy](docs/PRIVACY.md) · [MIT License](LICENSE)

## Features

- Turn English prose or a dialogue with up to four speakers into audio. Choose US and UK voices and adjust pitch, speed, and pauses.
- Preview audio and export WAV or MP3. Save, reopen, and delete local projects from the Projects page.
- Switch between English and Vietnamese in the desktop settings. Use the Help page to view the guide, license, and privacy policy.
- Generate and store audio locally. Standard voices use Kokoro-82M and download model and voice assets as needed. DLS reuses them offline. [Kokoro model source](https://huggingface.co/hexgrad/Kokoro-82M)
- The current Windows x64 source supports an optional expressive mode with Qwen3-TTS for character directions and emotion cues. Its runtime and model are separate, verified downloads. [Expressive speech setup](docs/USER_GUIDE.md#direct-a-characters-voice-on-windows-x64)

Windows x64 and the macOS 15 preview for Apple silicon are tested. [macOS build guide](BUILD_MACOS.md)

## Install on Windows

Download and run the setup EXE, then open **Dialogue Listening Studio 0.2.0** from Start. This unsigned preview uses the installed Microsoft Visual C++ v14 Redistributable x64. MP3 export uses local FFmpeg with `libmp3lame` on PATH. First generation downloads the Kokoro model and selected voices. [Windows runtime requirements](BUILD_DESKTOP.md#visual-c-runtime-on-the-target-machine) · [Code signing policy](docs/SIGNING_WINDOWS.md)

The release also provides a portable ZIP. Verify its SHA-256 against `SHA256SUMS.txt`, extract it, and open `KokoroListeningStudio.exe`. Use Windows Settings to uninstall the setup version, or close the portable app and delete its extracted folder. Projects, exported audio, and model caches are stored separately. [Portable ZIP and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.0-preview) · [Storage and network activity](docs/PRIVACY.md)

## Try the macOS preview

1. On an Apple silicon Mac running macOS 15, use the macOS download button and double-click the `.dmg` in **Downloads**.
2. In the disk image window, drag **Dialogue Listening Studio.app** onto the **Applications** shortcut. Open the copied app from **Applications** in Finder. The preview uses an ad hoc signature. If macOS prompts you, follow [Apple's instructions for reviewing the Gatekeeper alert](https://support.apple.com/en-us/102445).
3. Connect to the internet for the first generation so the app can download the selected Kokoro assets. Later runs can use the downloaded voices offline. WAV export is built in. For MP3 export, make [FFmpeg with `libmp3lame`](https://ffmpeg.org/download.html) available on PATH or at `/opt/homebrew/bin/ffmpeg`.

The preview release also includes the ZIP and SHA-256 checksums for both downloads. [macOS preview assets](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) · [Finder preview testing](docs/MACOS_FINDER_QA.md)

## Run the desktop app from source on Windows

Install Python 3.11 x64 and open PowerShell in the directory containing `pyproject.toml`. If you hit Windows path limits during installation or startup, move the project to a shorter path.

```powershell
py -3.11 -m venv .venv-dev
.\.venv-dev\Scripts\python.exe -m pip install --constraint requirements-lock-windows.txt -r requirements-desktop.txt
.\.venv-dev\Scripts\python.exe desktop.py
```

If Python 3.11 is on PATH and the `py` launcher is unavailable, check `python --version` and run `python -m venv .venv-dev`. The first generation downloads the Kokoro ONNX model, about 326 MB, plus about 0.5 MB per selected voice. Use previously downloaded voices offline. WAV export is built in. To export MP3 from the source build, put FFmpeg with `libmp3lame` on PATH.

## Enter dialogue and export audio

```text
Rosy: Hello, Emily! How was your trip?
Emily: It was great. I bought a blue bag.
Rosy: That sounds nice!
```

The desktop app accepts unlabeled prose with a single speaker. Dialogue speaker names are case-sensitive. Markdown labels such as `**Rosy:**` also work. An unlabeled continuation line is appended to the previous turn. The preview is a temporary 24 kHz mono WAV. Choose **Save WAV** or **Save MP3** to keep the result. The app encodes MP3 at 192 kbps when you request an export.

If a voice is missing from the cache while offline, select a downloaded voice and choose **Generate audio** again. Connect to the internet before generating with a missing model or voice.

On Windows, eSpeak NG needs a writable cache with an ASCII path. It tries `LOCALAPPDATA`, `PROGRAMDATA`, then the temporary directory. To choose an explicit cache root, set `KOKORO_ESPEAK_DATA_DIR` to a directory such as `C:\KokoroCache`. The app creates subdirectories for the data and verifies a SHA-256 manifest. Desktop logs are stored in `%LOCALAPPDATA%\KokoroListeningStudio\logs\`.

Install `requirements.txt` and run `python app.py` for the optional local Gradio interface. It runs at `127.0.0.1:7860`, requires speaker labels in the script, and uses local FFmpeg for MP3 export.

## Privacy, licensing, and code signing

Text, speech processing, and audio stay on the machine running the app. See [data flow and network activity](docs/PRIVACY.md). Project code is licensed under the [MIT License](LICENSE). Models and libraries have their own [licenses and source references](docs/PUBLIC_DEPENDENCIES.md). See the [Code signing policy](docs/SIGNING_WINDOWS.md) for the current Windows preview status.

## Development and releases

- [Run CI locally](docs/DEVELOPMENT.md#run-ci-locally) with `python scripts/ci.py verify` on Python 3.11.
- [Development and testing](docs/DEVELOPMENT.md) covers the speech engine boundaries, local storage, and platform-specific test commands.
- [Build on Windows](BUILD_DESKTOP.md) covers the portable package and installer.
- [Build the macOS candidate](BUILD_MACOS.md) covers verification and packaging on Apple silicon.
- The [technical audit](docs/AUDIT.md) records findings and outstanding acceptance work.
- [CHECKPOINT.md](CHECKPOINT.md) records the current status. [AGENTS.md](AGENTS.md) guides contributors and AI assistants.
- The [release guide](docs/RELEASING.md) describes preparing public releases.
