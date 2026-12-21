# Checkpoint
Completed · Added four independent speaker pitch controls in the 0.2.1 Desktop candidate and a compatibility reader for 0.2.0 projects.
Results · Ruff and all 46 Windows source tests passed. The disconnected Windows 11 VM passed setup, legacy pitch migration, four-speaker synthesis, offline WAV regeneration, MP3 export, playback, and uninstall. [Windows acceptance](docs/WINDOWS_ACCEPTANCE.md#021-windows-x64-qa-setup)
Next · Run the macOS arm64 candidate workflow and inspect the `.app` evidence. Track SignPath separately. [macOS build guide](BUILD_MACOS.md)
Goal · Verify four independent pitch values, legacy project opens, and local audio generation in the Windows setup and a macOS arm64 runner. Read AGENTS.md, docs/DEVELOPMENT.md, BUILD_DESKTOP.md, and BUILD_MACOS.md.
History · Consult [docs/HISTORY.md](docs/HISTORY.md) for technical decisions, acceptance evidence and the [0.1.6 preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview).
