# Checkpoint
Completed · Built and tested the exact unsigned Windows 0.2.4 Setup on a standard Windows 11 guest. Saved the package, source, checksums and acceptance reports.
Results · Local CI validated four workflows and passed 32 offline and nine interface tests. The guest passed first-use downloads, offline WAV/MP3, project deletion under accessibility automation, and reinstall and uninstall with data preservation. [Windows Setup QA](docs/WINDOWS_ACCEPTANCE.md#024-windows-x64-setup-payload-verification)
Next · Build the reviewed source on macOS arm64. Verify the exact app ZIP with the four-speaker pitch, offline audio and project acceptance probe. Defer signing until the owner resumes it. [macOS release review](BUILD_MACOS.md#binary-release-review)
Goal · Verify distribution sources, licenses, local processing and release artifacts. Read AGENTS.md, docs/DEVELOPMENT.md, BUILD_DESKTOP.md, BUILD_MACOS.md, docs/WINDOWS_NOTICES.md, and docs/RELEASING.md.
History · Consult [docs/HISTORY.md](docs/HISTORY.md) for technical decisions, acceptance evidence and the [0.1.6 preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview).
