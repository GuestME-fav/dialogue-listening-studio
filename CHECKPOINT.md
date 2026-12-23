# Checkpoint
Completed · Verified the Windows and Apple silicon 0.2.4 baseline, aligned documentation with the renamed GitHub repository, and separated desktop speech rendering from Qt controls. Built a smaller Windows candidate.
Results · Local CI passed 57 offline and 17 interface tests. Two real Qwen3-TTS tests passed. Windows Setup fell from 138.02 to 128.22 MiB and matched 3,961 portable files. The previous Apple silicon candidate passed native verification for 4,217 bundle entries.
Next · Build and measure the optimized Apple silicon package, repeat native offline and provenance checks, and record its first Finder launch. Resume Windows signing when requested.
Goal · Reduce installer size and keep speech engine adapters maintainable without changing local data or runtime behavior. Compare exact artifacts, verify offline generation and exports, and keep third-party notices. Read AGENTS.md, docs/DEVELOPMENT.md, docs/RELEASING.md, BUILD_DESKTOP.md, and BUILD_MACOS.md.
History · Consult [docs/HISTORY.md](docs/HISTORY.md) for technical decisions, acceptance evidence and the [0.1.6 preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.1.6-preview).
