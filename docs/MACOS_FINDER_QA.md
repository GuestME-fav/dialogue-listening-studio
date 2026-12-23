# Test the macOS preview from Finder

Use an Apple silicon Mac running macOS 15 and a test script with no personal data. The 0.2.4 preview uses an ad hoc signature. The maintainer needs the result of the first Finder attempt, including any system alert. [Public preview and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) · [Apple's guide to opening downloaded apps safely](https://support.apple.com/en-us/102445)

For the newer 0.2.4 voice library and unsaved draft candidate, ask the maintainer for the DMG with SHA-256 `e8b6bc886651e39d83093c54bedb24c934890627dfe5e9dc71f8dd745fb843d1`. When recording the result, include the DMG's SHA-256 so the maintainer can identify the build you opened. [Candidate records](RELEASING.md#024-package-identities)

## First open and offline playback

1. In **About This Mac**, find the macOS version and chip model. Download the candidate under test in your browser. For the public build, use the [0.2.4 Apple silicon DMG](https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.4-macos-preview/DialogueListeningStudio-0.2.4-macos-arm64.dmg).
2. Double-click the file in **Downloads**. Drag the app to **Applications** and open the copied app from Finder. Use an empty destination or a separate test folder if you already have another copy. Record whether the studio opened or which macOS alert appeared. If an alert blocks the test, report the message so the maintainer can compare it with the package checks.
3. If the studio opens, create a test project using Heart for Alex and George for Morgan. Select **Generate audio** and play the preview. On first use the app downloads the model and these voices. Save a WAV to a test folder.
4. After the first generation completes, disconnect Wi-Fi and Ethernet. Reopen the saved project, generate it again and check playback. If FFmpeg is already installed, also try **Save MP3**. Reconnect after the test. [User guide](USER_GUIDE.md)

```text
Alex: The library opens at nine.
Morgan: I will meet you near the front door.
```

Share only the macOS version and chip, whether the DMG mounted, what happened when you first opened the app, and the outcomes of generation, offline replay and export. For a system warning, the text of the warning is enough. Leave personal paths, project data and device identifiers out of the report.

## Maintainer verification

A maintainer with native Python 3.11 can compare the browser download and the copied app against the published artifact. Keep the original browser download. The check reads its quarantine status, verifies every copied bundle entry and checks the code signature. The Finder result is the tester's observation. [macOS build and artifact verification](../BUILD_MACOS.md#verify-the-dmg-and-a-finder-copy)
