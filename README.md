<p align="center">
  <img src="src/kokoro_studio/assets/studio.png" width="82" height="82" alt="Dialogue Listening Studio logo">
</p>

<h1 align="center">Dialogue Listening Studio</h1>

<p align="center">Create and edit English listening exercises with local text-to-speech.</p>

<p align="center">
  <a href="https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.5-preview/DialogueListeningStudio-Windows-x64-Setup.exe">
    <img src="https://img.shields.io/badge/Windows_x64-Download_Setup_.exe-215db0?style=for-the-badge" alt="Download Windows x64 Setup EXE">
  </a>
  <a href="https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.5-preview/DialogueListeningStudio-0.2.5-macos-arm64.dmg">
    <img src="https://img.shields.io/badge/macOS_Apple_silicon-Download_Preview_.dmg-454b58?style=for-the-badge" alt="Download macOS Apple silicon preview DMG">
  </a>
  <a href="https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.5-linux-preview/dialogue-listening-studio_0.2.5_amd64.deb">
    <img src="https://img.shields.io/badge/Debian_x86__64-Download_.deb-a80030?style=for-the-badge" alt="Download the Debian x86_64 package">
  </a>
  <a href="https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.5-linux-preview/DialogueListeningStudio-0.2.5-linux-x86_64.AppImage">
    <img src="https://img.shields.io/badge/Linux_x86__64-Download_AppImage-326451?style=for-the-badge" alt="Download the Linux x86_64 AppImage">
  </a>
</p>

[0.2.5 preview notes and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.5-preview) · [User guide](docs/USER_GUIDE.md) · [Privacy](docs/PRIVACY.md) · [MIT License](LICENSE)

## Features

- Turn English prose or a dialogue with up to four speakers into audio. Choose voices and adjust character pitch and dialogue pauses.
- Preview audio and export WAV or MP3. Save, reopen, and delete local projects from the Projects page.
- Switch between English and Vietnamese in the desktop settings. Use the Help page to view the guide, license, and privacy policy.
- Generate and store audio locally. The desktop offers four expressive Qwen3-TTS voices with editable profiles and automatic pacing adjustments. Download the shared files once in **Voices**, then generate offline. [Expressive speech setup](docs/USER_GUIDE.md#expressive-voices-on-desktop)

Preview builds target Windows x64, Apple silicon running macOS 15 or later, and compatible Linux x86_64 systems. [macOS build guide](BUILD_MACOS.md) · [Linux build guide](BUILD_LINUX.md)

## Install on Windows

Download and run the setup EXE, then open **Dialogue Listening Studio 0.2.5** from Start. The unsigned preview uses the installed Microsoft Visual C++ v14 Redistributable x64. MP3 export uses local FFmpeg with `libmp3lame` on PATH. Open **Voices** and choose **Download voice files** to set up speech. [Windows runtime requirements](BUILD_DESKTOP.md#visual-c-runtime-on-the-target-machine) · [Code signing policy](docs/SIGNING_WINDOWS.md)

Use Windows Settings to uninstall the app. Projects, exported audio, and model caches are stored separately. [Storage and network activity](docs/PRIVACY.md)

## Try the macOS preview

1. On an Apple silicon Mac running macOS 15, use the macOS download button and double-click the `.dmg` in **Downloads**.
2. In the disk image window, drag **Dialogue Listening Studio.app** onto the **Applications** shortcut. Open the copied app from **Applications** in Finder. The preview uses an ad hoc signature. If macOS prompts you, follow [Apple's instructions for reviewing the Gatekeeper alert](https://support.apple.com/en-us/102445).
3. Open **Voices** and choose **Download voice files**. After setup the app generates audio offline. WAV export is built in. For MP3 export, make FFmpeg with `libmp3lame` available on PATH or at `/opt/homebrew/bin/ffmpeg`. [FFmpeg downloads](https://ffmpeg.org/download.html)

The preview release includes SHA-256 checksums for the installers. [Finder preview testing](docs/MACOS_FINDER_QA.md)

## Install on Linux

On Debian 13 x86_64, open the `.deb` in your desktop package installer or run `sudo apt install ./dialogue-listening-studio_0.2.5_amd64.deb`. Open **Dialogue Listening Studio** from the applications menu.

On a compatible Linux desktop, make the AppImage executable and open it. It requires glibc 2.35 or newer and a CPU with AVX2, FMA and F16C. Install system FFmpeg for MP3 export. [Installation and FUSE fallback](BUILD_LINUX.md#install-and-run) · [Linux checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.5-linux-preview)

## Run the desktop app from source on Windows

Install Python 3.11 x64 and open PowerShell in the directory containing `pyproject.toml`. If you hit Windows path limits during installation or startup, move the project to a shorter path.

```powershell
py -3.11 -m venv .venv-dev
.\.venv-dev\Scripts\python.exe -m pip install --constraint requirements-lock-windows.txt -r requirements-desktop.txt
.\.venv-dev\Scripts\python.exe desktop.py
```

If Python 3.11 is on PATH and the `py` launcher is unavailable, check `python --version` and run `python -m venv .venv-dev`. Download the shared expressive voice files in **Voices** before generating the first dialogue. WAV export is built in. To export MP3 from the source build, put FFmpeg with `libmp3lame` on PATH.

## Enter dialogue and export audio

```text
Rosy: Hello, Emily! How was your trip?
Emily: It was great. I bought a blue bag.
Rosy: That sounds nice!
```

The desktop app accepts unlabeled prose with a single speaker. Dialogue speaker names are case-sensitive. Markdown labels such as `**Rosy:**` also work. An unlabeled continuation line is appended to the previous turn. The preview is a temporary 24 kHz mono WAV. Choose **Save WAV** or **Save MP3** to keep the result. The app encodes MP3 at 192 kbps when you request an export.

The four desktop voices share one model. Complete the download in **Voices** while connected to the internet, then generate offline.

Windows source builds use `%LOCALAPPDATA%\DialogueListeningStudio\logs\` for a new profile. Existing profiles may use the original folder name. Open **Projects** to find the data folder in use. [Storage and network activity](docs/PRIVACY.md)

The optional legacy Gradio interface uses the Kokoro engine. Install `requirements.txt` and run `python app.py` to open it at `127.0.0.1:7860`. Use speaker labels in the script and install local FFmpeg to export MP3.

## Privacy, licensing, and code signing

Text, speech processing, and audio stay on the machine running the app. See [data flow and network activity](docs/PRIVACY.md). Project code is licensed under the [MIT License](LICENSE). Models and libraries have their own [licenses and source references](docs/PUBLIC_DEPENDENCIES.md). See the [Code signing policy](docs/SIGNING_WINDOWS.md) for the current Windows preview status.

## Development and releases

- [Run CI locally](docs/DEVELOPMENT.md#run-ci-locally) with `python scripts/ci.py verify` on Python 3.11.
- [Development and testing](docs/DEVELOPMENT.md) covers the speech engine boundaries, local storage, and platform-specific test commands.
- [Build on Windows](BUILD_DESKTOP.md) covers the portable package and installer.
- [Build the macOS candidate](BUILD_MACOS.md) covers verification and packaging on Apple silicon.
- [Build on Linux](BUILD_LINUX.md) covers the AppImage, Debian package and offline installation tests.
- The [technical audit](docs/AUDIT.md) records findings and outstanding acceptance work.
- [CHECKPOINT.md](CHECKPOINT.md) records the current status. [AGENTS.md](AGENTS.md) guides contributors and AI assistants.
- The [release guide](docs/RELEASING.md) describes preparing public releases.
