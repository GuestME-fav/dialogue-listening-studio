# Dialogue Listening Studio

Dialogue Listening Studio is an independent project that uses Kokoro-82M to create English listening exercises on your computer. Enter prose or a dialogue with up to four speakers, choose US or UK English voices, adjust the speed and pauses, and preview or save WAV and MP3 audio. Development prioritizes Windows x64, followed by macOS on Apple silicon from the same source. [Model source](https://huggingface.co/hexgrad/Kokoro-82M)

## Run or remove the Windows portable preview

Download the Windows x64 portable ZIP and its checksum from the preview page. Verify the ZIP with `Get-FileHash -Algorithm SHA256`, extract it, and open `KokoroListeningStudio.exe` inside the extracted folder. The preview is unsigned and uses the Microsoft Visual C++ v14 Redistributable x64. It uses local FFmpeg on PATH for MP3 export. [Windows portable preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview) · [Windows runtime requirements](BUILD_DESKTOP.md#visual-c-runtime-on-the-target-machine)

To remove the portable app, close it and delete its extracted folder. Audio saved to other locations and the shared model cache are stored separately. [Data locations and network activity](docs/PRIVACY.md)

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

- [Run CI locally](docs/DEVELOPMENT.md#run-ci-locally) with `python scripts/ci.py check`, `interfaces`, or `build` on Python 3.11.
- [Development and testing](docs/DEVELOPMENT.md) covers the architecture, test commands, and macOS arm64 milestone.
- [Build on Windows](BUILD_DESKTOP.md) covers the portable package and installer.
- [Build the macOS candidate](BUILD_MACOS.md) covers verification and packaging on Apple silicon.
- The [technical audit](docs/AUDIT.md) records findings and outstanding acceptance work.
- [CHECKPOINT.md](CHECKPOINT.md) records the current status. [AGENTS.md](AGENTS.md) guides contributors and AI assistants.
- The [release guide](docs/RELEASING.md) describes preparing public releases.
