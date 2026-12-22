# Checkpoint
Completed · Added local Kokoro voice management, visible download status, and a generation-only stop control. Both voice libraries now appear on one page, and Studio chooses a voice mode separately from the character's name.
Results · Local CI validated six workflows and passed 56 offline and 16 interface tests. Eight Kokoro and two expressive integration tests passed. Real pinned voice downloads confirmed explicit and automatic retrieval, offline reuse, and removal from the DLS cache.
Next · Verify the exact Windows Setup, confirm the matching commit completes on the Apple silicon runner, and keep native acceptance with the handoff. Record the first Finder open and resume Windows signing when requested.
Goal · Verify local processing, accessible task completion, dependency licenses, and Windows and Apple silicon release artifacts. Read AGENTS.md, docs/DEVELOPMENT.md, BUILD_DESKTOP.md, BUILD_MACOS.md, docs/WINDOWS_NOTICES.md, and docs/RELEASING.md.
History · Consult [docs/HISTORY.md](docs/HISTORY.md) for technical decisions, acceptance evidence and the [0.1.6 preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview).
