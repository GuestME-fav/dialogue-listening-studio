# Test the macOS preview from Finder

Use an Apple silicon Mac running macOS 15 and a test script with no personal data. The 0.2.4 preview uses an ad hoc signature. The maintainer needs the result of the first Finder attempt, including any system alert. [Public preview and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) · [Apple's guide to opening downloaded apps safely](https://support.apple.com/en-us/102445)

## Choose and identify the DMG

These builds share the filename `DialogueListeningStudio-0.2.4-macos-arm64.dmg`. Match the downloaded file's SHA-256 to the build you are testing. [Candidate records](RELEASING.md#024-package-identities)

| Build | DMG SHA-256 |
| --- | --- |
| [Public preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/download/v0.2.4-macos-preview/DialogueListeningStudio-0.2.4-macos-arm64.dmg) | `b143879aed54960b57f9da8e590c4d206fec94d56f3b508dc242c8dd7039296b` |
| Local voice library and unsaved draft candidate provided by the maintainer | `e8b6bc886651e39d83093c54bedb24c934890627dfe5e9dc71f8dd745fb843d1` |
| Optimized Apple silicon candidate from run `51245854456` | `bdafd7d3b3a4c01ff8ed80ce1095d624cc3f8c19ddabb111072810aaee0f84a7` |

For a browser download saved under the original name, run this in Terminal to print its SHA-256.

```sh
shasum -a 256 "$HOME/Downloads/DialogueListeningStudio-0.2.4-macos-arm64.dmg"
```

## First open and offline playback

1. In **About This Mac**, find the macOS version and chip model. Download the chosen DMG in your browser and record its SHA-256.
2. Double-click the file in **Downloads**. Drag the app to **Applications** and open the copied app from Finder. Use an empty destination or a separate test folder if you already have another copy. Record whether the studio opened or which macOS alert appeared. If an alert blocks the test, report the message so the maintainer can compare it with the package checks.
3. If the studio opens, create a test project using Heart for Alex and George for Morgan. Select **Generate audio** and play the preview. On first use the app downloads the model and these voices. Save a WAV to a test folder.
4. After the first generation completes, disconnect Wi-Fi and Ethernet. Reopen the saved project, generate it again and check playback. If FFmpeg is already installed, also try **Save MP3**. Reconnect after the test. [User guide](USER_GUIDE.md)

```text
Alex: The library opens at nine.
Morgan: I will meet you near the front door.
```

Send the result using these fields. Use only the warning text if macOS blocked the app. Leave out personal paths, project data, and device identifiers.

```text
DMG SHA-256 =
macOS version and Apple chip =
DMG mounted =
First Finder open or warning text =
Offline regeneration and playback =
WAV and MP3 export results =
```

## Maintainer verification

A maintainer with native Python 3.11 can compare the browser download and the copied app against the published artifact. Keep the original browser download. The check reads its quarantine status, verifies every copied bundle entry and checks the code signature. The Finder result is the tester's observation. [macOS build and artifact verification](../BUILD_MACOS.md#verify-the-dmg-and-a-finder-copy)
