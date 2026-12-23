# Release guide

Each handoff groups accepted changes into a version. Keep trial builds in separate directories with their SHA-256 records. A completed handoff contains the installer, its matching source, verification results, and applicable notices.

## Windows first

- Rebuild from a clean source tree on Windows x64. Keep test results, the dependency record, and SHA-256 alongside the build.
- Follow [BUILD_DESKTOP.md](../BUILD_DESKTOP.md) under a standard Windows account. Test first-use downloads, offline use, WAV and MP3 export, overwrite behavior, closing during a task, uninstalling, and reinstalling.
- The project owner decides how to distribute and sign the Windows installer.
- See [Windows candidates and local acceptance results](WINDOWS_ACCEPTANCE.md).

The 0.2.5 Windows preview uses Qwen3-TTS. Release evidence ties its Setup to commit `46cf129d633f1a6233cb2b0a19f80ca62e9f54fe`, the portable inventory, and an offline clean-install test. [Windows 0.2.5 acceptance](WINDOWS_ACCEPTANCE.md#025-expressive-desktop-preview)

The handoff at `release/handoff-0.1.5/KokoroListeningStudio-0.1.5-Windows-x64.zip` has SHA-256 `8dbdbbf9555c73616882b1a4a03f27f78e32cf03b794e45c43fd2f7d3ac535c3`. The repository records additional acceptance evidence and source references collected after handoff. [First use with an empty cache](WINDOWS_ACCEPTANCE.md#first-use-with-an-empty-cache) · [Qt Multimedia and eSpeak source references](WINDOWS_NOTICES.md#version-specific-source-references)

## Open-source publication on GitHub

The application is named Dialogue Listening Studio. The public repository is `GuestME-fav/dialogue-listening-studio`. The 0.2.5 desktop previews use Qwen3-TTS on Windows x64 and Apple silicon. [Release assets](https://github.com/GuestME-fav/dialogue-listening-studio/releases)

- The project code uses the [MIT License](../LICENSE). Publish the [privacy policy](PRIVACY.md), [dependency references](PUBLIC_DEPENDENCIES.md), and [signing policy](SIGNING_WINDOWS.md) alongside the user guide.
- Run `python scripts/ci.py source-release --release-root release/source` to build a source ZIP from the explicit allowlist. Verify the accompanying SHA-256 and the internal `SOURCE-MANIFEST.sha256`. Keep `.tools`, `release`, caches, QA artifacts, and user files outside the public repository.
- Use the [Windows 0.1.3 inventory](WINDOWS_COMPONENTS.md) as a baseline and the [Windows x64 notices](WINDOWS_NOTICES.md) to check the current build. Inspect `ThirdPartyNotices` beside the installed EXE, verify SHA-256, and resolve outstanding corresponding-source items. Preserve model and voice notices for the chosen distribution method.
- Distribution candidates use [source-built eSpeak](../BUILD_DESKTOP.md#build-espeak-ng-from-source-for-distribution). Keep the input inventory and build-time SHA-256. Run the [signed ZIP verifier](SIGNING_WINDOWS.md#verify-the-signed-portable-zip) before testing the exact signed release. Publish its inventory, SHA-256, and source references with the accepted release.
- Use the directory containing `pyproject.toml` as the repository root. Check the file list and sizes before importing source or attaching an installer.
- Check the portable inventory and version report for local filesystem URLs. PyInstaller excludes local `direct_url.json` entries. The version report lists package versions. Keep the pinned wheel hashes and source provenance separately.
- Document how to report issues, run tests, and identify a supported configuration. Local CI is the main build path. The `Windows portable QA` workflow produces test artifacts.
- Keep optional expressive-model downloads and listening samples outside both distribution packages and the source ZIP. Record native acceptance for each platform before advertising it for expressive speech. [Optional model and runtime sources](PUBLIC_DEPENDENCIES.md#optional-expressive-preview)

### Repository and release file sizes

- **Source in Git.** Review the source ZIP allowlist and inspect `git status --short --untracked-files=all` and `git diff --cached --stat`. Keep installers, archives, backups, virtual environments, caches, model weights, and user data outside Git. GitHub blocks ordinary Git files larger than 100 MiB. The source tree fits without Git LFS. [GitHub file size limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- **User downloads.** The 0.1.6 QA build with reproducible eSpeak has a portable ZIP of approximately 139.5 MiB. Package upstream sources separately for people who want to inspect or rebuild dependencies. Publish the tested, signed artifact on GitHub Releases with its SHA-256 and matching source tag. Each release asset must be under 2 GiB. [Windows 0.1.6 acceptance](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-with-a-reproducible-espeak-build) · [GitHub Releases limits](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases#storage-and-bandwidth-quotas)

The accepted 0.2.4 baseline is 138.02 MiB for the Windows Setup, 139.29 MiB for the Windows portable ZIP, 134.38 MiB for the Apple silicon DMG, and 122.45 MiB for the Apple silicon app ZIP. Measure each new installer and inventory its installed files. Both speech models stay outside the base installer. The packaged spaCy English language model supports phonemization and is part of the runtime. Record on-demand asset sizes separately.

Before removing files from a distribution, compare both inventories, retain corresponding-source and license notices, and run the exact installed package through offline generation, project reopening, playback and WAV/MP3 export. Report the actual installer reduction after building it. The spaCy wheel ships C and Cython build inputs that account for 80.58 MiB of the installed Windows baseline and about 10.03 MiB inside the portable ZIP. The packaging recipe filters those inputs and retains the compiled extensions and NLP assets. [spaCy source](https://github.com/explosion/spaCy) · [Windows build guide](../BUILD_DESKTOP.md) · [macOS build guide](../BUILD_MACOS.md)

The optimized Apple silicon bundle removes 88 spaCy build inputs and their 88 symlinks. Its DMG is 134.03 MiB and its app ZIP is 122.14 MiB. Both baselines also contain 28.50 MiB of Babel locale data. Verify the transitive users and the locale behavior before reducing that dataset. [Apple silicon build and acceptance](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51245854456)

The public GitHub repository is `GuestME-fav/dialogue-listening-studio`. The Python distribution `kokoro-listening-studio` and import package `kokoro_studio` identify source installs. Packaged app identifiers and local settings and storage paths provide upgrade compatibility across releases. When changing a download link, verify the release asset name and digest against the handoff. [Public repository](https://github.com/GuestME-fav/dialogue-listening-studio)

### Tools and costs

Synthesis runs on the local CPU. The Kokoro model and voices are public downloads and require no account, token, or paid inference service. Run builds and tests locally with `scripts/ci.py`. [Kokoro-82M model](https://huggingface.co/hexgrad/Kokoro-82M)

PyInstaller builds the default Windows portable package, which is the target for [free open-source signing](SIGNING_WINDOWS.md). Use the verified [NSIS recipe](../BUILD_DESKTOP.md#build-the-per-user-windows-setup) to prepare the Windows Setup. macOS QA builds use ad hoc signing. Apple handles Developer ID signing and notarization through its distribution program. [Apple Developer Program](https://developer.apple.com/programs/)

### 0.2.4 package identities

| Package | Recorded acceptance and release status |
| --- | --- |
| Windows 0.2.4 original local Setup | Unsigned NSIS build with its own verified portable payload. Its Setup SHA-256 starts with `ab975e10`. Install, offline use, uninstall and reinstall passed. [Setup acceptance](WINDOWS_ACCEPTANCE.md#024-windows-x64-setup-payload-verification) |
| Windows 0.2.4 historical signing input | The hosted ZIP with SHA-256 starting `28285316` reproduced the intermittent project-list freeze. Use the accepted source to build a fresh hosted input when the owner resumes signing. Verify the signed result and test a Setup built with that signed app. [Signing input and verification](SIGNING_WINDOWS.md#build-the-unsigned-signing-input) · [Project-list QA](WINDOWS_ACCEPTANCE.md#024-project-list-accessibility-qa) |
| Windows 0.2.4 project-list QA | The portable ZIP starts with SHA-256 `766ff150` and the unsigned Setup starts with `26d4a1a3`. These local artifacts record the project-list fix and its native verification. [Project-list QA](WINDOWS_ACCEPTANCE.md#024-project-list-accessibility-qa) |
| Windows 0.2.4 character panel candidate | The portable ZIP starts with SHA-256 `63b89bbd` and the unsigned Setup starts with `de9a216e`. These local artifacts contain the right-side character controls and matching Windows inventory. [Character panel acceptance](WINDOWS_ACCEPTANCE.md#024-character-panel-candidate) |
| Windows 0.2.4 voice library and unsaved draft candidate | The portable ZIP starts with SHA-256 `1260d6b3` and the unsigned Setup starts with `414745b5`. The local handoff source matches all 199 files in Apple silicon QA commit `17c3c260` after normalizing text line endings. [Windows acceptance](WINDOWS_ACCEPTANCE.md#024-voice-library-and-unsaved-draft-candidate) · [Matching Apple silicon run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51140733199) |
| Windows 0.2.4 package size candidate | The 128.22 MiB unsigned Setup starts with SHA-256 `528409cd` and the portable ZIP starts with `2ceab9a3`. The Setup payload matches the offline-tested portable bundle. The local handoff includes `windows-size-publication-review.json` with verified hashes, source comparison, dependency evidence, and signing status. [Windows size and acceptance](WINDOWS_ACCEPTANCE.md#024-windows-package-size-candidate) |
| macOS 0.2.4 public preview | The DMG wraps the accepted arm64 ZIP. The Apple silicon runner verified the copied app and matching inventory. First open from Finder on a user's Mac is pending. [Public package and reports](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) |
| macOS 0.2.4 voice library and unsaved draft candidate | The local arm64 ZIP starts with SHA-256 `27ee7387` and the DMG starts with `e8b6bc88`. The runner verified all 4,217 bundle entries after copying from the DMG. The app uses ad hoc signing. First open in Finder on a user's Mac is pending. [Native run, attempt 2](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51140733199/attempts/2) |
| macOS 0.2.4 optimized candidate | The 134.03 MiB DMG starts with SHA-256 `bdafd7d3` and the 122.14 MiB app ZIP starts with `d08c790f`. The runner verified all 4,041 bundle entries after copying the ad hoc signed app from the disk image. First open from Finder is pending. [Apple silicon run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51245854456) |

Use the full SHA-256 from each handoff when identifying packages for a future publication. Keep earlier preview tags and their assets available.

## macOS arm64

Build an arm64 candidate on Apple silicon or a macOS runner using the [macOS build instructions](../BUILD_MACOS.md). Verify CPU inference first. Before promoting the ZIP to a release, confirm the platform's native dependency sources and notices, test playback and export with the packaged app, and establish the minimum macOS version and signature status. [macOS binary release review](../BUILD_MACOS.md#binary-release-review)

For the Apple silicon preview, tie the release tag and source archive to the commit that produced the ZIP. Run the [preview verifier](../BUILD_MACOS.md#use-a-macos-runner-from-windows) against the completed job's SHA-256, inventory, and acceptance report. Upload the exact app ZIP, matching source, checksum manifest, Qt notices, and results to a prerelease. Keep the verified ZIP when adding a DMG and validate the published downloads against the runner's native copy report. Record the first Finder attempt, the macOS version and the preview's signature status. [DMG and installed copy verification](../BUILD_MACOS.md#verify-the-dmg-and-a-finder-copy) · [Finder checklist](MACOS_FINDER_QA.md) · [Published macOS preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview)

For a fresh runner build, keep `macos-build-source.txt` and `SHA256SUMS-HANDOFF.txt` with the downloaded artifact. Confirm the commit and run attempt on GitHub and check all of the handoff hashes before attaching the binaries. The job builds the app from the same extracted source ZIP that it uploads.

For commit `17c3c260`, the local `.build/local-ci/macos-17c3c260-handoff.txt` points to the saved artifact. The handoff audit records all 12 SHA-256 values, including `e8b6bc886651e39d83093c54bedb24c934890627dfe5e9dc71f8dd745fb843d1` for the DMG and `be28160f7bdf850d8d6cf9610245085aece971a24d1992ec49a6cca729c6b89c` for the source ZIP. Use the Qt notices under `.build/local-ci/macos-17c3c260-provenance/` for this candidate.

For commit `46d723e`, the local `.build/ma-46d723e/` holds the verified Actions artifact. The DMG SHA-256 is `bdafd7d3b3a4c01ff8ed80ce1095d624cc3f8c19ddabb111072810aaee0f84a7` and the source ZIP SHA-256 is `4f9b698559c3066d0d7e00aa26ab5fdf7637a217b46b0915022b068fce9040fd`. Use the release inventory and matching Qt notices under `.build/mp-46d723e/`. [Finder checklist](MACOS_FINDER_QA.md)
