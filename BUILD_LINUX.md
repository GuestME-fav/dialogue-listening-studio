# Build the Linux desktop

The Linux x86_64 build creates an AppImage for compatible glibc-based desktop systems and a Debian package for apt-based systems. Build on Ubuntu 22.04 x86_64 with Python 3.11. The packaged speech runtime requires AVX2, FMA and F16C. The executable is designed for glibc 2.35 or newer. [Runtime CPU requirements](https://github.com/nyosegawa/speech.cpp/blob/v0.20.0/docs/install.md)

Install `ca-certificates`, `curl`, `desktop-file-utils`, `dpkg`, `libgl1`, `libxcb-cursor0` and Python venv support using the distribution package manager. Then run the same entry point as GitHub Actions.

```sh
python3.11 scripts/ci.py verify
python3.11 scripts/ci.py build --build-root .build/linux-x64 --release-root release/linux-x64
```

The recipe stages dependencies in a dedicated virtual environment and checks the pinned AppImage tooling. It writes both packages, package digests, dependency versions and the source commit to the release directory. Model downloads stay in a separate cache. [Component notices](docs/LINUX_NOTICES.md)

## Install and run

On Debian 13 x86_64, open the `.deb` in your desktop's package installer. The terminal equivalent installs the required desktop and FFmpeg packages as well.

```sh
sudo apt install ./dialogue-listening-studio_0.2.5_amd64.deb
```

Open **Dialogue Listening Studio** from the applications menu. For the AppImage, enable **Allow executing file as program** in its file properties and open it. A terminal can run either of these launch modes.

```sh
chmod +x DialogueListeningStudio-0.2.5-linux-x86_64.AppImage
./DialogueListeningStudio-0.2.5-linux-x86_64.AppImage
./DialogueListeningStudio-0.2.5-linux-x86_64.AppImage --appimage-extract-and-run
```

The last command works on hosts where an AppImage FUSE mount is unavailable. Install system FFmpeg with `libmp3lame` to export MP3 from the AppImage. [AppImage FUSE guidance](https://docs.appimage.org/user-guide/troubleshooting/fuse.html)

Open **Voices** and choose **Download voice files**. The shared download is about 1.34 GB. Once downloaded, the app generates WAV and MP3 offline. [User guide](docs/USER_GUIDE.md) · [Privacy](docs/PRIVACY.md)

## Verify the packages

Use a directory with the approved speech.cpp archive named `runtime.zip` and model named `model.gguf`. The app checks both digests before synthesis. With Docker installed, the local acceptance script runs the verified artifacts in a Debian 13 container with the network disabled during generation. It uses a virtual desktop and audio sink, then exercises project handling, playback, stop, WAV and MP3 export for both formats.

```sh
bash packaging/linux/accept.sh release/linux-x64 /path/to/voice-assets .build/linux-qa
```
