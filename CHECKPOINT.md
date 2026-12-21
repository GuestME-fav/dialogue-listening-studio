# Checkpoint
Completed · Added independent pitch for all four speakers and compatibility for 0.2.0 projects. Verified and installed the 0.2.1 Windows setup and built the Apple silicon candidate on a hosted macOS VM.
Results · Windows passed 46 source tests and exact-setup acceptance with the VM disconnected. macOS 15.8.3 arm64 passed 41 tests, repeated all six integration tests offline, and started the packaged `.app`. [Windows acceptance](docs/WINDOWS_ACCEPTANCE.md#021-windows-x64-qa-setup) · [macOS build](https://github.com/GuestME-fav/kokoro-listening-studio/actions/runs/50747866437)
Next · Verify playback on physical Apple silicon and signed distribution separately. [Mac acceptance](BUILD_MACOS.md#acceptance-on-a-mac) · [Windows signing](docs/SIGNING_WINDOWS.md)
Goal · Completed the 0.2.1 pitch, Windows installer, and hosted arm64 verification. Required reading is AGENTS.md, docs/DEVELOPMENT.md, BUILD_DESKTOP.md, and BUILD_MACOS.md.
History · Consult [docs/HISTORY.md](docs/HISTORY.md) for technical decisions, acceptance evidence and the [0.1.6 preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview).
