# Release guide

Each handoff groups accepted changes into a version. Keep trial builds in separate directories with their SHA-256 records. A completed handoff contains the installer, its matching source, verification results, and applicable notices.

## Windows first

- Rebuild from a clean source tree on Windows x64. Keep test results, the dependency record, and SHA-256 alongside the build.
- Follow [BUILD_DESKTOP.md](../BUILD_DESKTOP.md) under a standard Windows account. Test first-use downloads, offline use, WAV and MP3 export, overwrite behavior, closing during a task, uninstalling, and reinstalling.
- The project owner decides how to distribute and sign the Windows installer.
- See [Windows candidates and local acceptance results](WINDOWS_ACCEPTANCE.md).

The handoff at `release/handoff-0.1.5/KokoroListeningStudio-0.1.5-Windows-x64.zip` has SHA-256 `8dbdbbf9555c73616882b1a4a03f27f78e32cf03b794e45c43fd2f7d3ac535c3`. The repository records additional acceptance evidence and source references collected after handoff. [First use with an empty cache](WINDOWS_ACCEPTANCE.md#first-use-with-an-empty-cache) · [Qt Multimedia and eSpeak source references](WINDOWS_NOTICES.md#version-specific-source-references)

## Open-source publication on GitHub

The application is named Dialogue Listening Studio. The public repository is `GuestME-fav/kokoro-listening-studio`. The README credits Kokoro-82M as the model. [Windows portable preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview)

- The project code uses the [MIT License](../LICENSE). Publish the [privacy policy](PRIVACY.md), [dependency references](PUBLIC_DEPENDENCIES.md), and [signing policy](SIGNING_WINDOWS.md) alongside the user guide.
- Run `python scripts/ci.py source-release --release-root release/source` to build a source ZIP from the explicit allowlist. Verify the accompanying SHA-256 and the internal `SOURCE-MANIFEST.sha256`. Keep `.tools`, `release`, caches, QA artifacts, and user files outside the public repository.
- Use the [Windows 0.1.3 inventory](WINDOWS_COMPONENTS.md) as a baseline and the [Windows x64 notices](WINDOWS_NOTICES.md) to check the current build. Inspect `ThirdPartyNotices` beside the installed EXE, verify SHA-256, and resolve outstanding corresponding-source items. Preserve model and voice notices for the chosen distribution method.
- Distribution candidates use [source-built eSpeak](../BUILD_DESKTOP.md#build-espeak-ng-from-source-for-distribution). Keep the input inventory and build-time SHA-256. Run the [signed ZIP verifier](SIGNING_WINDOWS.md#verify-the-signed-portable-zip) before testing the exact signed release. Publish its inventory, SHA-256, and source references with the accepted release.
- Use the directory containing `pyproject.toml` as the repository root. Check the file list and sizes before importing source or attaching an installer.
- Check the portable inventory and version report for local filesystem URLs. PyInstaller excludes local `direct_url.json` entries. The version report lists package versions. Keep the pinned wheel hashes and source provenance separately.
- Document how to report issues, run tests, and identify a supported configuration. Local CI is the main build path. The `Windows portable QA` workflow produces test artifacts.

### Repository and release file sizes

- **Source in Git.** Review the source ZIP allowlist and inspect `git status --short --untracked-files=all` and `git diff --cached --stat`. Keep installers, archives, backups, virtual environments, caches, model weights, and user data outside Git. GitHub blocks ordinary Git files larger than 100 MiB. The source tree fits without Git LFS. [GitHub file size limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- **User downloads.** The 0.1.6 QA build with reproducible eSpeak has a portable ZIP of approximately 139.5 MiB. Package upstream sources separately for people who want to inspect or rebuild dependencies. Publish the tested, signed artifact on GitHub Releases with its SHA-256 and matching source tag. Each release asset must be under 2 GiB. [Windows 0.1.6 acceptance](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-with-a-reproducible-espeak-build) · [GitHub Releases limits](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases#storage-and-bandwidth-quotas)

### Tools and costs

Synthesis runs on the local CPU. The Kokoro model and voices are public downloads and require no account, token, or paid inference service. Run builds and tests locally with `scripts/ci.py`. [Kokoro-82M model](https://huggingface.co/hexgrad/Kokoro-82M)

PyInstaller builds the default Windows portable package, which is the target for [free open-source signing](SIGNING_WINDOWS.md). Inno Setup is optional for installer testing. Check the applicable compiler version's commercial terms before using it for distribution. macOS QA builds use ad hoc signing. Apple handles Developer ID signing and notarization through its distribution program. [Inno Setup terms](https://jrsoftware.org/inno-setup/order) · [Apple Developer Program](https://developer.apple.com/programs/)

## macOS arm64

Build an arm64 candidate on Apple silicon or a macOS runner using the [macOS build instructions](../BUILD_MACOS.md). Verify CPU inference first. Before promoting the ZIP to a release, confirm the platform's native dependency sources and notices, test playback and export with the packaged app, and establish the minimum macOS version and signature status. [macOS binary release review](../BUILD_MACOS.md#binary-release-review)
