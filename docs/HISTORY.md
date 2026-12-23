# Technical history

## Desktop data folder and engine documentation

- New profiles use the `DialogueListeningStudio` data directory. The path resolver preserves profiles under the earlier name and recognizes a Windows compatibility junction to the renamed data directory. The user and privacy guides identify Qwen3-TTS as the desktop preview engine and document Kokoro under the legacy interfaces.

## 0.2.5 Linux x86_64 preview

- Built the AppImage and Debian package from commit `ee980787e73150c78bbea58def7d5cebb38df94b` on Ubuntu 22.04. A Debian 13 container installed the Debian package and ran both package formats with the network disabled. Verified project reopening, playback, safe cancellation, WAV and MP3 exports and the artifact digests. The Debian X11 package dependencies are declared explicitly. [Linux build guide](../BUILD_LINUX.md) · [Native acceptance](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51325097494)

## 0.2.5 desktop preview

- Published the Windows x64 Setup and Apple silicon DMG from source commit `46cf129d633f1a6233cb2b0a19f80ca62e9f54fe`. The exact Windows setup passed clean installation and offline acceptance. The macOS bundle passed offline synthesis and export on macOS 15.8.3. [Published preview and checksums](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.5-preview)

- Grouped the Windows and Apple silicon desktop installers under one preview version. Both platforms use the same four expressive profiles, local pace adjustment and verified in-app voice setup. The Apple silicon build exercises the native speech.cpp worker and the exact packaged app before creating its DMG. [Release guide](RELEASING.md)

## 2026-12-23 · Expressive voice setup and steadier dialogue on Windows

- Windows opens with the four expressive voices and provides a shared download in the Voices page. Existing projects keep their prior WAV and can generate again with their saved expressive choices or the starter profiles. The macOS and legacy entry points retain their existing engine configuration.
- The downloader checks each public file's size and SHA-256 and keeps complete verified files across retries. A Windows test downloaded both files into an empty cache, verified all 1,350,711,507 bytes, and removed the temporary copies. Truststore uses the Windows certificate store for these requests. [Truststore documentation](https://truststore.readthedocs.io/en/latest/)
- The new timing pass preserves pitch and explicit pauses while reducing extreme differences between turns. In a private 12-turn listening comparison, the longest turn changed from 18.48 to 14.78 seconds. Total duration changed from 97.80 to 93.82 seconds. The supplied dialogue and generated listening samples live outside the repository and release artifacts.
- Local CI validated six workflows and passed 64 offline, 18 interface, and two real-model tests. The packaged Windows editor generated expressive speech offline, reopened the project, played and exported audio, and stopped generation safely. The unsigned Setup passed archive integrity and embedded EXE verification. Its SHA-256 is `dcceb2efcb51ee872dfdbd0337a2ea149e0c8edd1f627d6b7e210c5a4b525c3b`. The exact Setup has yet to complete a clean install.
- The local source ZIP audit examined 206 entries against the 26 private sample lines. It found none of the supplied sample text or audio. The verified Windows payload also excludes the private listening artifacts.

## 2026-12-23 · Editable starter profiles

- The Windows editor initializes four expressive character profiles when it opens and when a new project starts. The profiles set voice, personality, emotion, and intensity per character. The editor applies the saved choices when reopening a project.
- Settings and the local user guide explain how to obtain the shared Qwen3-TTS model and speech.cpp runtime once and select both local files. The base Windows package keeps those optional assets separate. [Expressive setup and profiles](USER_GUIDE.md#direct-a-characters-voice-on-windows-x64)
- Local CI validated six workflows and passed 58 offline and 17 interface tests. Two additional real-model tests verified local expressive synthesis, project reopening, playback, and export.
- The starter-profile Windows Setup passed archive integrity and packaged offline acceptance. Its SHA-256 is `60e84d91c1831a2428affc0035980dcfe79104aac18d57dfce4f3aec8a5ee302`.

## 2026-12-23 · Conversational character presets

- Expressive instructions lead with a concrete description of the selected emotion. A happy character gets a bright lift on key words. Personality guides phrasing and intensity guides emphasis. Strong expression uses conversational volume. [Character presets](USER_GUIDE.md#direct-a-characters-voice-on-windows-x64)
- Windows QA compared the same 12-turn hotel dialogue before and after the preset change. Both renders used Vivian with Warm, Happy and Moderate settings and Ryan with Lively, Calm and Moderate settings. The seventh turn's estimated median pitch rose from 214.3 to 285.7 Hz. Complete audio duration changed from 94.12 to 97.80 seconds. A separate four-turn scene used Aiden and Serena, with Serena's Reserved, Happy and Subtle settings. All three WAVs decoded locally. Pitch measurements describe delivery changes. Naturalness still needs listening review.
- A matched sentence with the Happy preset produced a higher median pitch in two of four voice and personality combinations and a lower median in the other two. The presets guide the model and the result varies with the voice and text.
- Local CI validated six workflows and passed 58 offline and 17 interface tests. Two real-model tests passed, including a saved project with a built-in happy preset and no emotion cue in that character's line. They verified playback, project reopening, and both export formats.
- The unsigned Windows Setup passed a 7-Zip integrity check and embedded EXE comparison. Its SHA-256 is `097163dc23a60fd6154ddf9e7fbfab13dab3a577adb180803a16749cad8ed87c`. The frozen EXE contained the revised preset and passed the offline desktop acceptance check. The Setup was prepared for local testing and has yet to run through a clean install.

## 2026-12-23 · Faster expressive dialogue generation on Windows

- Keep one verified speech.cpp worker for each dialogue. It loads Qwen3-TTS on the first spoken fragment and receives the voice, seed, and delivery instructions for each request. DLS decodes the worker's PCM output in memory and terminates the process when generation ends or is stopped. [Speech engine boundaries](DEVELOPMENT.md#speech-engine-boundaries)
- On a Windows machine with an Intel Core i7-1185G7, the same six-turn script and pinned model took 70.09 seconds with the previous CLI path and 54.06 seconds with the worker. Both generated 19.81 seconds of audio. The benchmark includes asset verification, model loading, and synthesis.
- Local CI validated six workflows and passed 58 offline and 17 interface tests. Two additional offline tests used the real Qwen3-TTS model to verify delivery changes and exercise the desktop project, playback, and WAV and MP3 export. The worker's stop test verifies that cancellation ends the child process. Native Apple silicon verification of the new worker path is pending.
- The local unsigned Windows Setup is 134,449,956 bytes with SHA-256 `d5a2f0f5f7d0971cf1ace150545f12299f800769f8279ff90309fd25884b21b9`. The 7-Zip integrity check passed and its embedded EXE matched the frozen app used for offline desktop acceptance. The adapter extracted from that EXE produced audio with two directed Qwen3-TTS voices using the bundle's Windows DLL search path. Clean installation of this particular Setup remains pending.

## 2026-12-23 · Optimized Apple silicon package

- Commit `46d723e` passed native macOS 15.8.3 checks, including 12 GUI tests and eight Kokoro integration tests in each network mode. The packaged app passed offline synthesis, project reopening, playback and seeking, safe generation stop, voice management, and WAV and MP3 export. The runner mounted the disk image, copied the app, and verified its signature and all 4,041 bundle entries. [Apple silicon run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51245854456)
- Removed 88 spaCy compilation inputs and their 88 bundle symlinks. The DMG fell from 134.38 to 134.03 MiB and the app ZIP from 122.45 to 122.14 MiB. The local handoff matches all 12 artifact hashes and 201 committed source files. Its matching license companion verifies 37 Qt SDK code sections, 45 license attributions, 63 wheel code sections, and 364 eSpeak data files. First launch from Finder on a Mac remains pending. [Package identities](RELEASING.md#024-package-identities) · [Finder checklist](MACOS_FINDER_QA.md)

## 2026-12-23 · Apple silicon retry and Windows release inventory

- GitHub allocated an Apple silicon runner on attempt 2 of run 51241042574. Python exited with code 139 in the Qt GUI fixture's `QApplication.shutdown()` call during teardown. The build stopped before PyInstaller. On Cocoa, the fixture and packaged acceptance now close their windows and use the process lifetime for application teardown. Native GUI and packaged acceptance remain required. [Native job](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51241042574/job/158285719689) · [Qt for Python testing lifecycle](https://doc.qt.io/qtforpython-6/considerations.html#testing-support)
- Added a release inventory for the unsigned Windows candidate after recomputing 11 handoff hashes and 3,961 portable entry hashes. It ties clean install and offline acceptance to the exact Setup and documents the 201-file source comparison with the Apple silicon QA commit. Eight documentation and workflow-routing files differ in content. The runtime and packaging recipes match after normalizing line endings. [Windows acceptance](WINDOWS_ACCEPTANCE.md#024-windows-package-size-candidate)
- Ran eight Kokoro integration tests on Windows against local commit `46d723e` with the pinned cached model and US and UK voices, a separate eSpeak cache, and isolated test voice databases. The Python socket audit recorded zero address lookups or connection attempts during the test run. The disconnected VM result remains the packaged installer evidence. [Data handling](PRIVACY.md)
- Streamed all 140,916,346 bytes of the public Apple silicon DMG without GitHub authentication and verified SHA-256 `b143879aed54960b57f9da8e590c4d206fec94d56f3b508dc242c8dd7039296b`. The newer local DMG has the same filename and a different verified SHA-256. The Finder checklist records both identities and the fields needed to tie a first-open result to the correct package. [Finder checklist](MACOS_FINDER_QA.md)

## 2026-12-23 · Windows clean installation and Apple silicon QA

- The optimized Setup passed clean installation, duplicate refusal, offline audio acceptance, uninstall and reinstall in a disconnected Windows 11 clone. Setup correctly required the Microsoft Visual C++ runtime. The installed payload matched all 3,961 files, and the database and WAV fixtures retained their hashes through removal. [Windows clean installation](WINDOWS_ACCEPTANCE.md#024-windows-package-size-candidate)
- Local CI validated six workflows and passed 57 offline and 17 interface tests on commit `dbc2f264`. The source ZIP audit matched 201 files to that commit, including the Windows notice with an uppercase extension. A push to `qa/macos-arm64` triggered one native packaging job. GitHub reported a capacity constraint and ended the run without allocating a hosted runner. The job executed no build steps and returned no artifacts. [Apple silicon packaging run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51241042574)

## 2026-12-23 · Repository rename, speech rendering, and package size

- The owner renamed the repository to `GuestME-fav/dialogue-listening-studio`. GitHub returned the same public repository ID and `main` branch, with both existing preview downloads at the new address. The project retains its Python package, installed app identifiers, and project storage paths for compatibility. [Repository](https://github.com/GuestME-fav/dialogue-listening-studio)
- Desktop now passes a draft and local asset settings through `runtime/rendering.py`. The core still owns dialogue assembly and the backend adapters own speech and asset handling. Local CI validated six workflows and passed 57 offline and 17 interface tests. Two tests ran with the real Qwen3-TTS model, including a four-character project, playback, and WAV and MP3 export. [Speech engine boundaries](DEVELOPMENT.md#speech-engine-boundaries)
- Filtering 133 spaCy compilation inputs reduced the Windows Setup from 138.02 MiB to 128.22 MiB and the installed footprint by 80.58 MiB. The exact installer matched 3,961 portable entries and three NSIS resources. All 155 dependency native binaries and all 101 third-party notice files matched the baseline. The packaged app passed offline Kokoro, generation stop, voice management, and export checks. The size change has yet to run through native Apple silicon packaging. [Windows size and acceptance](WINDOWS_ACCEPTANCE.md#024-windows-package-size-candidate)

## 2026-12-23 · Windows and Apple silicon 0.2.4 verification

- Apple silicon run 51140733199 passed on attempt 2 from commit `17c3c260`. macOS 15.8.3 generated speech offline, applied four independent pitch settings, stopped generation, removed a voice download, and verified the grouped voice list. It also checked saved project reopening and deletion, WAV playback and seeking, and decodable MP3 export. It opened all five local Help documents. The mounted DMG copy matched 4,217 bundle entries and passed signature verification. [Native run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51140733199/attempts/2)
- Local verification matched all 12 handoff checksums and 198 macOS source files to the build commit. The Windows source archive also carries a Mesa license with an uppercase `.TXT` extension. The 198 shared files match after normalizing line endings in nine text files. The source packager now includes uppercase and lowercase text extensions on case-sensitive filesystems, with a regression test for the Mesa notice.
- Verified 37 Qt SDK code sections, 63 wheel code sections, 45 corresponding license records, and 364 eSpeak data files for the new Apple silicon app ZIP. The local handoff includes the matching Qt notices and the exact artifact verification reports. Record the downloaded DMG's first Finder open against its SHA-256 before promoting this candidate. [Package records](RELEASING.md#024-package-identities) · [Finder checklist](MACOS_FINDER_QA.md)

## 2026-12-23 · Unsaved projects and Apple silicon cache preparation

- The desktop prompt now offers Save project, Don't save, and Cancel before closing or replacing an edited draft. Saving proceeds to the requested action only after the transaction succeeds. Switching through the navigation keeps the open draft in memory. [Project guide](USER_GUIDE.md#manage-projects-and-space)
- The Apple silicon runner exposed a cold-cache test gap after the voice library change. Its isolated offline test expected the Heart voice in the shared Hub cache, while the preceding online test saved it in a separate temporary DLS database. The build now verifies and seeds the two voice fixtures in the build cache before testing. The exported app continues to download voices on demand.
- The Windows publication review ties the unsigned Setup and portable ZIP to commit `17c3c260` and the 199-file source archive. It records the offline acceptance, 4,094 portable files, 155 matching native dependency files, and 101 notice files. A read-only GitHub comparison verified the names, sizes, and SHA-256 digests of all 20 previously reviewed preview assets. Local evidence is in `.build/local-ci/windows-draft-choice-publication-review.json`. [Windows preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.0-preview) · [macOS preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview)

## 2026-12-23 · Kokoro voice downloads and generation stop

- Added a Voices page for the 11 Kokoro voices. It reports local availability, progress, and removal. DLS stores verified voice files in its own SQLite cache. A removed entry prevents automatic reuse of a legacy shared copy while offline. Shared files and saved projects stay intact. A revision check rejects stale writes when another window removes a download during a transfer. [Privacy and storage](PRIVACY.md)
- Added a generation-only stop control. It stops a cancellable download at a transfer checkpoint, cancels the expressive child process, and cleans partial WAV files. Native Kokoro work checks for cancellation before continuing to the next step. Once the completed result starts saving, the project transaction finishes. The earlier WAV and editable script stay available after a stop. [User guide](USER_GUIDE.md#create-and-listen-to-a-project)
- Grouped standard and expressive voices on the same page. The Characters panel now shows a voice mode for the project and one voice field for the current character. Changing modes retains the name in the script and both saved sets of voice assignments. The expressive library shows the shared file requirements and a direct route to their settings. [Voice downloads](USER_GUIDE.md#manage-kokoro-voice-downloads)
- Local CI validated six workflows and passed 56 offline and 16 interface tests. Eight Kokoro integration tests and two real expressive tests passed. A Windows check retrieved only Nicole and Lewis from the pinned Hub revision. It verified cancellation before the second transfer, automatic transfer notices, removing Lewis, and continued offline synthesis with Nicole.

## 2026-12-23 · Character panel and release source handoff

- Reorganized Studio around the script, the generation and listening actions, and a right-side Characters panel. The panel keeps each character's saved voice, pitch and delivery, closes with Escape, and reserves width within the Studio layout as it slides. Local CI validated six workflows and passed 53 offline tests and 14 interface tests. Ten Windows Qt tests ran at high scaling, and two integration tests used the local expressive assets. [Character panel acceptance](WINDOWS_ACCEPTANCE.md#024-character-panel-candidate)
- The unsigned Setup matched all 4,094 portable files. The 155 reviewed third-party native files retained their SHA-256 values. The local replacement preserved all three saved projects. Windows UI Automation opened the expressive demo, closed the panel, verified the script gained width, and reopened the panel without covering the script.
- The next Apple silicon candidate workflow prepares the project source ZIP before building. It verifies the archive and the digest of every extracted source file, then packages the app from that extracted tree. The runner records the checked-out commit and attempt with the source, package checksums, and acceptance reports. Windows validated the archive extraction and rejected the native build as expected. The current source awaits an Apple silicon run. [Mac build guide](../BUILD_MACOS.md#use-a-macos-runner-from-windows)

## 2026-12-23 · First-time usability rules and local Windows refresh

- Added frontend and backend rules for a first session, with bilingual action labels, accessible controls, recovery from failed work and preservation of completed exports. The repository instructions require testing through the normal user workflow. [Development guide](DEVELOPMENT.md#design-for-first-time-users)
- Desktop Settings can restrict Kokoro to downloaded assets, including when the computer is connected. A real CPU synthesis probe denied Python network access. An empty cache left the project list unchanged, the downloaded Heart and George voices rendered with no connection attempts, and a later missing voice preserved the saved draft and playable WAV. Both exports decoded. Local CI validated six workflows and passed 53 offline tests and 12 interface tests. Seven integration tests passed with real Kokoro and eSpeak.
- Built an unsigned Windows 0.2.4 Setup, SHA-256 `63fe643fae258c1c69a3a7348c8d2a774dae3783b42f3334978ce1a46bda35b6`. It matched the 4,094 portable files and three NSIS resources. Removed local versions 0.2.0, 0.2.1, and the previous 0.2.4 with their official uninstallers. The registered replacement matched all 4,094 files and passed native offline acceptance. A checked SQLite snapshot preserves the original two projects, whose rows and audio were verified after adding a separate sample. The installed app opened **Expressive voice demo** with four character directions, checked local assets and a recorded preview. Local evidence is in `.build/local-ci/windows-refresh-*`.

## 2026-12-23 · Single Apple silicon build for ZIP and DMG

- Added `scripts/ci.py build --macos-dmg` and the corresponding Apple silicon candidate workflow step. The ZIP from that build must pass its native checks before the DMG is created. The command rechecks the finished image against the same ZIP and produces both checksum manifests and the package verification report. The combined build uses an empty output directory to preserve earlier handoffs. [Build guide](../BUILD_MACOS.md#build-on-macos)
- On Windows, the combined sequence verified the exact public 0.2.4 ZIP and DMG using the existing Apple silicon build and copy records. It replayed the native image creation step with the archived DMG and reproduced the public checksum manifest byte for byte. Local CI validated six workflows and passed 53 offline tests and 12 interface tests. The current source awaits a native combined build and first-open evidence. [Public preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) · [Finder checklist](MACOS_FINDER_QA.md)

## 2026-12-22 · macOS DMG and Finder acceptance handoff

- The cross-platform release verifier now checks the public DMG digest together with the accepted app ZIP, inventory and native copy report. The five public package and evidence digests matched the local archive. The verifier accepted the exact 4,208-file Apple silicon ZIP and its DMG. On a native Mac the same command can verify an existing Finder copy and record the tester's first-open result. [Finder checklist](MACOS_FINDER_QA.md) · [Published preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview)
- All 196 Mach-O files inspected in the published ZIP have arm64 slices. Eleven PySide6 and Shiboken bindings report a macOS 26 deployment target in both the app and the original wheels, whose filenames specify macOS 14. The exact ZIP passed the macOS 15.8.3 runner's native acceptance. First-open evidence remains pending. [macOS component notices](MACOS_NOTICES.md#deployment-metadata-in-the-024-preview)
- The next macOS source handoff contains the current project-list fix, offline Help and optional expressive QA. The matching new app and DMG require a native Apple silicon build. Local CI validated six workflows and passed 51 offline and 12 interface tests.

## 2026-12-22 · Windows project-list freeze and exact-package QA

- Reproduced the freeze on the hosted unsigned 0.2.4 ZIP in round eight under external UI Automation. SQLite had committed eight deletions and the window stopped responding. An earlier coordinate-based confirmation had left all 12 projects in SQLite. The reproducible run invoked the confirmation button through its accessibility action.
- Desktop now preserves unchanged project rows and updates or removes the affected items. A Qt regression test covers item identity, ordering and selection. The new portable ZIP passed 36 native Windows deletion cycles and 215 concurrent accessibility lookups across three app sessions. One session used real Kokoro synthesis from the offline cache before deletion. The isolated databases passed integrity checks and ended empty.
- The rebuilt unsigned NSIS Setup matched the new portable ZIP and the three reviewed installer resources. Its unelevated guest install passed offline playback and exports, and uninstall preserved the fixture data. The hosted ZIP with the reproducible freeze is preserved as QA evidence. A later signing request needs a new hosted build from the accepted source. [Windows QA](WINDOWS_ACCEPTANCE.md#024-project-list-accessibility-qa) · [Signing policy](SIGNING_WINDOWS.md#build-the-unsigned-signing-input)

## 2026-12-22 · Offline Desktop Help in installed packages

- The Help panel reads its five documents from the checkout, installed Python wheel or standalone app. Missing documents show an English or Vietnamese message. The viewer leaves reference links in the text and works without a browser launch.
- A fresh wheel matched all five canonical documents in a regular installation and displayed them in Qt after a separate target-directory install. A new unsigned Windows portable build opened the same five documents, generated and reopened a four-character Kokoro project, played and sought the preview, and exported WAV and MP3 using the pinned offline cache. FFmpeg independently decoded both files. The ZIP SHA-256 is `6456e4c00a444e1096cb0a2caab3e4debb67285636c6e57ecf0a2ebd1a193598`. All 155 third-party native files matched the reviewed local 0.2.4 build. The dedicated `windows-x64-0.2.4-offline-help-6456e4c` local handoff holds the ZIP, matching source and verification records.
- Local CI validated six workflows and passed 43 offline and 11 interface tests. The handoff guide records the local Setup, hosted signing input and public macOS package identities. [0.2.4 package identities](RELEASING.md#024-package-identities)

## 2026-12-22 · Native expressive QA and publication checks

- Compared the GitHub API digests of all 20 public Windows and Mac release assets to the preserved local packages and supporting files. Both README buttons target the verified downloads. The Mac ZIP matches the accepted arm64 build, and the DMG report covers all 4,208 copied app files. Windows 0.2.4 is installed locally, and the hosted signing input remains available in the local handoff. The public Windows preview is 0.2.0. The evidence is in `.build/local-ci/public-release-recheck.json`. [Windows preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.0-preview) · [Apple silicon preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview)
- Verified the speech.cpp 0.20.0 Apple silicon archive against the upstream SHA-256. Its standalone arm64 Mach-O has a macOS 15 target and links to Apple system libraries. Added an explicit QA gate and a manual Apple silicon workflow for the real model and four-character editor round trip. The same command passed on Windows with the real model in 45.43 seconds. The new workflow and Mac expressive adapter await a native run. [Apple silicon QA](../BUILD_MACOS.md#test-the-expressive-preview-on-apple-silicon)

## 2026-12-22 · Desktop expressive speech preview

- The Windows Desktop source can use pinned, independently downloaded speech.cpp and Qwen3-TTS assets. Settings select their local locations. Each of four character rows stores a voice, personality, emotion and intensity. Inline cues affect the following words within the turn, and shared pause tags still produce silence. Both the legacy Kokoro and optional expressive paths use the same PCM writer, pitch, volume balancing and export features. [User guide](USER_GUIDE.md#direct-a-characters-voice-on-windows-x64)
- A Windows CPU source test rendered a synthetic, six-turn dialogue with all four voices into 17.51 seconds of audio in 65.50 seconds. It exercised cue insertion and SQLite reopening, then exported WAV and MP3 through the Desktop worker and decoded both with FFmpeg. The test denied Python socket connections, and the native runtime used the checked local model with update checks disabled. Synchronous disposal of the Qt player released the WAV before session cleanup. The local report and listening samples are in `release/expressive-voice-qa/`. Apple silicon validation and listener review are pending.
- Installed the already reviewed, unsigned Windows 0.2.4 Setup on the host. The Start Menu and uninstall entry matched the version. The installed app used cached Kokoro assets and an isolated test database for playback, seek, export, reopen and delete. The host installation report is `release/windows-x64-0.2.4-setup-qa/local-installation-acceptance.json`. [Windows acceptance](WINDOWS_ACCEPTANCE.md#024-windows-x64-setup-payload-verification)

## 2026-12-22 · macOS DMG and dialogue audio controls

- Built a Finder DMG from the published 0.2.4 app ZIP on Apple silicon. Mounting and copying from the image preserved all 4,208 bundle files and symlinks and passed code signature verification. The public DMG SHA-256 is `b143879aed54960b57f9da8e590c4d206fec94d56f3b508dc242c8dd7039296b`. The original ZIP and its evidence remain available. The README now links to the DMG. [Disk image acceptance](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51061155531) · [Preview release](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview)
- Added optional per-speaker volume balancing and inline pause cues to local synthesis. The generation service uses the existing Kokoro runtime, saved pitch settings, and pinned asset cache. CI validated five workflows and passed 37 offline and nine interface tests. A two-voice Kokoro test measured active-speech RMS levels of 0.1233 and 0.1313 before leveling and 0.1200 for both afterward. It verified the exact half-second silence and independent WAV and MP3 decoding. The local report is `.build/local-ci/dialogue-audio-acceptance.json`. [Expressive speech evaluation](DEVELOPMENT.md#evaluate-expressive-speech)
- Ran Qwen3-TTS 1.7B CustomVoice Q4_K through speech.cpp 0.20.0 on a Windows CPU with four threads and a pinned local model file. Different acting notes produced distinct outputs for one named voice, phrase and seed. Repeating the calm version reproduced the exact WAV. A separate scene kept two character profiles for four turns, with a half-second pause and line-level anger and sadness. Listening samples, measured timing and output hashes are in `release/expressive-voice-qa/`. The prototype runs outside the packaged app. [Evaluation details](DEVELOPMENT.md#evaluate-expressive-speech)

## 2026-12-22 · macOS preview verification

- The source probe used four speakers with pitches of −2, +3, 0 and +5 semitones. Offline synthesis, playback, seeking, reopening, deletion and independent decoding of both exports passed locally. The native arm64 workflow for commit `57babcc6ae0844ae861cd987b31f41147c0af988` is queued with repository Actions disabled. [Native build](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51053067882)
- Added a local verifier for the exact preview ZIP, its arm64 executable, complete file inventory and native acceptance results. It compared all 4,208 entries in the prior native ZIP. Synthetic acceptance tests passed and incomplete or mismatched evidence was rejected. CI validated four workflows and passed 32 offline and nine interface tests. [Preview verification](../BUILD_MACOS.md#use-a-macos-runner-from-windows)
- A Windows source test made real HTTP requests to the optional Gradio interface on `127.0.0.1`. The app generated speech from cached Heart and George voices, returned the same WAV for preview and download, and provided a decodable MP3. Python socket instrumentation recorded 24 connections and 15 address resolutions, all on loopback. The probe covered Python socket calls from the server and Python client within the test process. Evidence is in `.build/local-ci/gradio-loopback-real-kokoro.json`.
- Prepared `release/DialogueListeningStudio-0.2.4-macOS-arm64-Build-Handoff.zip` with the 185 tracked source files from the same QA commit, the native build entry point, the independent ZIP verifier, and checksums. The Windows smoke checks verified integrity, Bash syntax and the host guard. The project owner enabled GitHub Actions while the native runner remained queued.
- A branch push started the working Apple silicon build from commit `280072396a509d38e16e47d05ccdd8b08e29bf0c`. The macOS 15.8.3 runner passed 32 offline tests, four interface tests, six integration tests and their offline rerun. The exact downloaded ZIP passed the four-speaker acceptance check and matched all 4,208 files. The bundle audit matched 63 wheel and 37 Qt SDK code sections. The 45 Qt attribution records include their license text groups. The only preserved wheel origin points to the pinned public spaCy model URL. [Build and acceptance](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51057720724) · [Repository checks](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51057720870)
- Published the ad hoc signed preview at tag `v0.2.4-macos-preview` and verified SHA-256 values for all 10 GitHub assets before publication. The public link returned the app ZIP. The README-only commit `ac837d4795723400ceb03355c675c3aee30458fe` adds the download button and the macOS setup instructions. Its main-branch checkout passed 26 offline tests and nine interface tests before the push. [Preview release](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.4-macos-preview) · [README](https://github.com/GuestME-fav/dialogue-listening-studio#try-the-macos-preview)

## 2026-12-21 · Windows 0.2.4 Setup QA

- Built the per-user NSIS Setup from the accepted portable ZIP and supplied Windows product version information. The static verifier matched the 4,086 app files and three NSIS resources, and rejected the earlier unversioned trial installer.
- The extracted application passed an offline synthesis and export run. The disconnected Windows 11 guest verified the exact installer, reopened and deleted a project under accessibility automation, and preserved the project database and exports through uninstall, reinstall and final uninstall. The handoff contains the Setup source snapshot, NSIS license and upstream source, checksums, CI and guest reports. [Setup QA](WINDOWS_ACCEPTANCE.md#024-windows-x64-setup-payload-verification)
- A fresh-cache installation downloaded four pinned assets. The WAV regenerated after disconnecting the guest matched the first export byte for byte. A separate decoder accepted four exports, and uninstall preserved the fixture data. The guest shut down with about 121 MiB free on the host drive.

## 2026-12-21 · Windows packaged offline verification

- Enabled the existing bundle verification mode on Windows and added a project deletion check for reclaimed SQLite space and unchanged exports. The first exact EXE test found that the Windows PyInstaller recipe still excluded the verifier module. The corrected build includes it and writes verifier diagnostics under the isolated evidence directory.
- The corrected local ZIP passed three exact-EXE offline runs and an empty-cache failure check. Local tests and packaged audio results are recorded alongside the matching source and inventory. The earlier intermittent Windows VM freeze remains open. [Windows local bundle verification](WINDOWS_ACCEPTANCE.md#024-windows-x64-local-bundle-verification)

## 2026-12-21 · GitHub test jobs on local Windows

- Added `scripts/ci.py verify` to run workflow validation, the offline checks, and the Qt/FFmpeg and Gradio tests. GitHub calls the same jobs. The latest actionlint release available during the review was 1.7.12. Its SHA-256-pinned archive validated four workflows, and local CI passed 32 offline and nine interface tests. `AGENTS.md` records the test requirement before committing or pushing. [Local CI](DEVELOPMENT.md#run-ci-locally) · [GitHub Actions syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

## 2026-12-21 · Windows 0.2.4 hosted signing input

- The initial hosted run selected public CPython 3.11.9 and collected additional Windows CRT DLLs. The signing workflow now verifies the CPython 3.11.18 standalone archive, limits binary lookup on `PATH` to the reviewed Python distribution and Windows directories, and excludes Windows API-set, UCRT and Visual C++ runtime DLLs from the ZIP. All 155 retained third-party native files matched the reviewed local candidate. The source archive also includes the workflow and the checked eSpeak compiler inputs. [Reviewed Windows run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/50819461127) · [Windows provenance](WINDOWS_NOTICES.md#024-hosted-signing-input-provenance)
- The VM reproduced byte-identical WAV output after disconnecting the network. The first delete made the window unresponsive during an accessibility lookup after SQLite had removed the project. An isolated offline retry completed deletion, refreshed the list, and closed the app. Both observations are preserved with the exact ZIP. [Windows acceptance](WINDOWS_ACCEPTANCE.md#024-windows-x64-signing-qa)

## 2026-12-21 · macOS 0.2.4 exact-bundle acceptance

- The extracted release ZIP generated a US and UK dialogue with cached assets, advanced and sought the native player, exported WAV and MP3 to Unicode paths, and reopened the same WAV from a saved local project. An external FFmpeg decoded the MP3. The verifier wrote the evidence alongside the exact bundle SHA-256. [Apple silicon run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/50814269915)
- Matched the arm64 code sections of 37 packaged Qt frameworks and plugins to the official Qt 6.12.0 macOS SDK. The SDK SPDX traversal mapped every matched file and resolved all references. It produced 45 third-party attribution records with source and license texts, kept in the companion notices. [macOS component notices](MACOS_NOTICES.md)

## 2026-12-21 · macOS 0.2.3 native dependency review

- Switched the arm64 bundle to AVFoundation for WAV preview and a separate FFmpeg installation for MP3 export. Removed the bundled FFmpeg components, Qt Virtual Keyboard, and the optional Hugging Face Xet extension. Included Qt license texts and the eSpeak source recipe and license record.
- The first macOS build left links to libraries removed by the packaging recipe. The filter now removes these links and validates the complete bundle before checking its signature. The eSpeak probe also exposed the 160-byte POSIX path limit and the distinction between language codes and voice identifiers. The build records the larger path buffer, and the probe uses the same phonemizer interface as the app.
- The successful runner used the bundled eSpeak dylib and data to phonemize `en-us` and `en-gb`. The downloaded ZIP matched the 4,208-entry runner inventory. All 63 checked arm64 code sections matched the five verified Qt for Python, Shiboken, ONNX Runtime, and NumPy wheels. The ZIP is 128,325,198 bytes, compared with 164,481,921 bytes for 0.2.1. [macOS run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/50812338264)

## 2026-12-21 · Windows 0.2.2 build metadata and cold-start verification

- The 0.2.0 and 0.2.1 portable bundles contained a local wheel origin record. The PyInstaller recipe now excludes disk-based `direct_url.json` records, retains HTTPS records, and reports versions without filesystem URLs. The Windows release input check rejects local origins. The older release files were preserved.
- A fresh installation of the 0.2.2 setup downloaded only the four required test assets in its empty cache. The same VM verified cached synthesis with the network disconnected, identical WAV output, project deletion, uninstall and preserved exports. All 156 third-party native files matched the 0.2.0 public inventory. [Windows acceptance](WINDOWS_ACCEPTANCE.md#022-windows-x64-release-candidate)

## 2026-12-21 · 0.2.1 per-speaker pitch and Apple silicon candidate

- Moved pitch into each speaker row. Reopening a 0.2.0 project expands the saved shared value across its speaker rows. On the exact Windows setup, a disconnected VM loaded a 0.2.0 project, saved four different values, and regenerated the same WAV after reopening. The setup was also installed and verified on the local Windows host. [Windows acceptance](WINDOWS_ACCEPTANCE.md#021-windows-x64-qa-setup)
- The native macOS runner reproduced a bus error after the Qt suite finished under both offscreen and Cocoa. The GUI tests now delete closed windows and shut down their shared QApplication before interpreter teardown. Cocoa tests then exited cleanly, Kokoro synthesis passed with network access enabled and again in Hugging Face offline mode, and the ad hoc signed arm64 bundle started on the runner. The downloaded ZIP matched SHA-256 `6c16c34708032a361c9f3ab9ffa56cca0bd8284c22197bd3b0c6d8798d541481`. [Successful macOS run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/50747866437)

## 2026-12-21 · Published 0.2.0 installer first use and offline project lifecycle

- The exact public setup fetched the pinned model, phoneme table, and Heart and Bella voices from an empty cache. Hugging Face logged token-free HTTPS downloads. With the VM disconnected, opening its saved project and regenerating both voices produced the same WAV SHA-256 as first use.
- Switching to Projects invalidated the test's accessibility element. Reacquiring the element completed the deletion check on the same installed app and QA profile. The database reclaimed 372,736 bytes. Four exports retained their hashes after deletion and uninstall and decoded with independent FFmpeg. The VM shut down with its network disconnected and both original snapshot UUIDs matched. [Windows acceptance](WINDOWS_ACCEPTANCE.md#020-windows-x64-preview-setup)

## 2026-12-21 · 0.2.0 local workspace and Windows setup

- Added local project storage with current-revision checks for writes and deletion. The database retains the script, voice and pitch settings, and latest successful WAV. Exported files stay separate, and deleting a project reclaims its database pages.
- Added semitone pitch adjustment using the local audio pipeline, a classic desktop layout with original pixel icons, English and Vietnamese interface settings, and in-app help with bundled documentation.
- Built the per-user setup with NSIS 3.13. The exact installer passed disconnected Windows VM acceptance, retained user data after uninstall, and launched after local installation. Local CI and the optional interface and synthesis test suites passed 41 tests. [Windows acceptance](WINDOWS_ACCEPTANCE.md#020-windows-x64-preview-setup)

## 2026-12-21 · English Windows first download and offline reuse

- Retested the exact English portable ZIP from an empty cache after isolating the earlier failure to guest DNS and starting the QA guest with approved host network access. The app downloaded and verified the model, phoneme table, Heart and Bella. Hugging Face logs recorded HTTPS HEAD and GET for the pinned assets and their CDN, without authentication.
- Disconnected the VM network and restarted the app with the same cache. The online and offline WAV checksums matched. Both WAVs and the MP3 decoded with independent FFmpeg. The VM was shut down with its network disconnected, and the two original snapshot UUIDs matched. The signed-artifact acceptance remains pending. [Windows acceptance](WINDOWS_ACCEPTANCE.md#english-windows-016-portable-candidate)

## 2026-12-21 · Signed Windows ZIP verification

- Added the Windows release verifier for the exact unsigned build input and signed output. It checks file lists and hashes and verifies embedded Authenticode status, the approved certificate thumbprint, timestamp certificate, product and version.
- The verifier read a valid timestamped Microsoft test file and rejected mismatched certificate and product settings, missing or changed notices, and an unsigned EXE. An actual SignPath-signed project ZIP remains pending. The HTTPS preflight for the model still failed from the build host. [Code signing policy](SIGNING_WINDOWS.md#verify-the-signed-portable-zip)

## 2026-12-21 · English Windows portable acceptance and eSpeak provenance

- An early English build picked up a payload from an older eSpeak source recipe because both recipes used the same upstream archive. Local CI now checks the source change record as well as the pinned archive and payload hashes. Both reproducible build outputs passed and the earlier payload was rejected.
- Rebuilt the portable package from the verified English source archive and the reproducible eSpeak payload. All 37 tests passed. A disconnected Windows 11 VM verified the exact ZIP, generated two-voice speech, tested playback and an empty-input recovery, and saved WAV and MP3 under a Unicode path. Both exports matched the public preview's hashes for the same input. The new build's first download awaits working guest DNS. [Windows acceptance](WINDOWS_ACCEPTANCE.md#english-windows-016-portable-candidate)
- Added portable setup and removal instructions and gathered the project links for the SignPath Foundation application. The application and signed-artifact verification are pending. [Code signing policy](SIGNING_WINDOWS.md#signpath-foundation-application)

## 2026-12-20 · English interface and documentation

- Translated Desktop and Web labels, examples, errors, voice display names, developer guidance and historical test records into English. Updated tests that check messages and kept Unicode path coverage. Voice IDs and model asset references stayed the same.
- Ruff and all 37 tests passed on Windows, comprising 23 offline, four Qt, four Gradio and six Kokoro/eSpeak tests. The synthesis tests used the verified local model cache. Misaki emitted its existing resource API deprecation warnings.

## 2026-12-20 · Public GitHub repository

- The owner made `GuestME-fav/dialogue-listening-studio` public. An unauthenticated GitHub API check confirmed access to the repository and the commit on `main`. The Windows x64 preview included the tested portable package, source, component inventory and SHA-256 checksums.
- Published `v0.1.6-preview` as a pre-release. Its tag resolves to `3fac8113d14a09de01c6af7a75d5ef9d67247135`. Two GitHub API checks verified all seven attachment hashes. [Release](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.1.6-preview)

## 2026-12-19 · First-download acceptance for the 0.1.6 portable build

- A Windows 11 VM with a fresh cache verified the signing-input ZIP hash and checked redirects from the pinned model URL to the official CDN. The four downloads matched their hashes and the app exported WAV and MP3. Restarting after disconnecting NAT produced a WAV with the same SHA-256. [0.1.6 acceptance](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-with-a-reproducible-espeak-build)

## 2026-12-19 · Reproducible eSpeak and Windows signing input

- Two eSpeak builds with the same source and toolchain produced byte-order differences in nine dictionaries. The DLL and English dictionaries matched. The compiler comparison now preserves source order for equally named rules. Two independent builds after the change matched across all 365 payload files.
- Added the `windows-signing-input` job to check licenses and eSpeak provenance before packaging. The SignPath configuration passed the official schema check and matched EXE metadata. The ZIP test verified the reproduced eSpeak files in the exact payload. [0.1.6 acceptance](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-with-a-reproducible-espeak-build)

## 2026-12-19 · Windows 0.1.6 inventory for public release

- Built Windows with the project MIT license alongside the EXE, PyInstaller and num2words notices, 85 replaceable Python source files for num2words and phonemizer-fork verified against release archives, and HF Xet excluded from the Windows build.
- Verified and collected 13 source archives for the Python libraries, PyInstaller, Qt, PySide, eSpeak NG and statically linked toolchain libraries. In a disconnected VM, the app synthesized speech with numbers and exported WAV/MP3. Setup installed 4,086 verified files and uninstall preserved both exports. [Windows acceptance](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-with-bundled-licenses-and-library-source)

## 2026-12-19 · Dialogue Listening Studio and Kokoro ONNX

- Adopted the Dialogue Listening Studio display name on Web, Desktop and the installer. Created the DLS monogram, Gradio favicon and native icons. Retained the application identifier, default install directory and cache paths for existing installations.
- Adopted CPU ONNX Runtime with a pinned revision and hashes for the model, phoneme table and 11 voices. Phonemization uses Misaki and eSpeak. Local CI verifies licensing and source records for three native Windows files and checks for exclusion of PyTorch and oneMKL.
- Built the 0.1.6 portable and QA installer from the source ZIP. A disconnected VM checked the ZIP, loaded ONNX modules, playback, WAV/MP3 export and cache preservation. Setup displayed the DLS name and logo, installed 4,028 verified files and preserved exports on removal. [DLS 0.1.6 acceptance](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-with-kokoro-onnx)
- Uploaded the source ZIP's 162 files to the confirmed GitHub repository. GitHub returned the expected tree hash before fast-forwarding `main`. The repository was private at the time and no Actions runs were triggered by that update.

## 2026-12-19 · Qt 6.12.1 build and Kokoro ONNX trial

- Locked Qt 6.12.1, verified hashes for 43 native files and added 46 attribution records. Added the system-CRT NumPy wheel build, preserving executable code and OpenBLAS. Tested with the source ZIP's actual license files. The disconnected VM tested the new portable and confirmed WAV playback after an empty-input error. [Qt 6.12.1 acceptance](WINDOWS_ACCEPTANCE.md#016-qa-build-with-qt-6121-and-system-crt)
- The Windows PyTorch build configuration reported Intel oneMKL. Tested CPU Kokoro ONNX with Misaki and eSpeak after removing PyTorch and its dependent spaCy plugin from an isolated venv. All 11 voices synthesized, two voices exported WAV/MP3 and rate 0.7 produced longer audio than 1.2 for the same input. [Inference records](WINDOWS_NOTICES.md#numpy-and-windows-inference)

## 2026-12-19 · Source-built eSpeak for 0.1.6 portable

- Local CI accepted the custom eSpeak payload, checked all files before and after bundling and derived the cache location from the build record. In a disconnected VM, Desktop loaded the DLL with the expected hash, synthesized, played and exported WAV/MP3. Collected MinGW static-library licenses and added ZIP inventory tooling. [eSpeak acceptance](WINDOWS_ACCEPTANCE.md#016-portable-candidate-with-source-built-espeak)
- All 43 Qt 6.12.0 native files matched wheels and 34 also matched the SDK. Three Qt 6.12.1 wheels provided SBOMs. An isolated environment passed four GUI tests with Qt 6.12.1. Replacing all 43 files in a portable copy allowed verifying loaded DLLs, playback and export in a disconnected VM.
- A source ZIP smoke test found Gradio calling `ffprobe` on PCM WAV when only `ffmpeg` was installed. The UI now sends the WAV file directly to the player. Desktop source installation uses the two required Qt packages in place of the full PySide6 metapackage.

## 2026-12-19 · MIT source and Windows signing candidate

- Pinned Kokoro assets and limited runtime downloads to public HTTPS model files. Disabled telemetry, Gradio sharing and external fonts. PCM writing uses `wave`. The portable build uses Media Foundation and separate local FFmpeg for MP3. The Windows build excludes libsndfile, Mesa and both previously bundled FFmpeg forms.
- Matched the eSpeak loader Python source to a licensed upstream MIT commit. Built a source ZIP and hash list. Verified the four required assets from an empty cache, Gradio on loopback from extracted source and portable synthesis in a disconnected VM. Documented no-fee Authenticode options. [0.1.6 acceptance](WINDOWS_ACCEPTANCE.md#016-portable-candidate-for-public-release-preparation)

## 2026-12-19 · Internal Windows upgrade acceptance

- Upgraded the handed-off 0.1.5 installation to the clean-install candidate in a disconnected VM. Setup removed 12 old CRT DLLs and 477 installed files matched the portable. WAV/MP3 cancellation, overwrite rejection and confirmation, and empty-text handling passed. After delayed uninstall cleanup, seven original and two new export hashes still matched. Reviewed 418 native files and 18 archived source packages. [Upgrade acceptance](WINDOWS_ACCEPTANCE.md#in-place-upgrade-and-desktop-error-handling)

## 2026-12-19 · QA installer acceptance after audio workflow fixes

- Local CI built in an isolated directory with verified dependencies. A clean Windows clone with VC Runtime 14.52 passed per-user install, first download from empty cache, generation and regeneration cleanup of two prior temporary files. The disconnected guest reopened and exported WAV and MP3 to Unicode paths. Seven data hashes matched after offline use and uninstall. QA records cover the NAT and OneDrive dialog issues. The clone was stopped and original snapshots were verified. [Acceptance report](WINDOWS_ACCEPTANCE.md#audio-generation-and-export-candidate-from-2026-12-19)

## 2026-12-17 · Windows source synthesis and export fixes

- Reproduced unnecessary Kokoro download calls on cache hits and Desktop retaining replaced temporary WAV/MP3 until exit. Runtime favored matched configuration and weights from one snapshot and loaded cached voices. Desktop switches playback sources before cleaning old files and preserves the previous preview after failed generation.
- Ran `python scripts/ci.py check` and `python scripts/ci.py interfaces` with an existing venv and a separate temp directory. Passed 22 offline, seven Qt/FFmpeg/Gradio and five Kokoro/eSpeak tests with a separate cache in Hub offline mode. The regression test rejected download calls on the process's first generation with cached assets. PyTorch and Misaki warnings remained.
- Qt offscreen synthesis with Heart and George produced two Unicode-named files decoding to 124,200 samples at 24 kHz. Their hashes matched after generating again and exiting. Scope covered Windows source with a populated cache. First online use, listening on hardware, a new EXE and macOS were separate tests. The existing installer and handoff hashes matched. [Build acceptance guide](../BUILD_DESKTOP.md)

## 2026-12-17 · Native source review of the MSVC NumPy candidate

- Matched 418 files to wheels, traced 40 Qt binaries to the Windows x64 6.12.0 SDK and identified Mesa 11.2.2 with LLVM 3.6.2. Staged licenses, SBOM-derived attributions and sources. The portable copy contained 74 notices and retained hashes for 9,107 app files. Recorded gaps in wrapper licensing and build provenance. [Native source review](WINDOWS_NOTICES.md#native-source-review-of-the-msvc-numpy-candidate)

## 2026-12-17 · Runtime floor and first use of the MSVC NumPy candidate

- Inspected PE files from ten Microsoft-signed Redistributables. Setup rejected a 14.36 VM that lacked `VCRUNTIME140_THREADS.dll`. The 14.38.33135 VM downloaded the model and two voices from an empty cache, exported WAV/MP3 and synthesized after network disconnection. The release guidance kept 14.52 or later because of linker versions. Initial DNS failure was traced to the test clone's NAT. [Runtime floor evidence](WINDOWS_ACCEPTANCE.md#visual-c-runtime-floor-and-first-model-download)

## 2026-12-17 · QA installer with MSVC NumPy and system CRT

- An isolated build used the hash-pinned `1klssystemcrt` wheel. PyInstaller preserved two native modules and OpenBLAS from the wheel. Setup included 37 notices. Clean Windows tests verified the missing-runtime flow, CRT loaded from `System32`, offline Kokoro, WAV/MP3 export, upgrade cleanup of 13 legacy DLLs and uninstall preserving data. The default build still used the PyPI wheel. [Installer evidence](WINDOWS_ACCEPTANCE.md#qa-installer-using-msvc-numpy-and-the-system-crt)

## 2026-12-17 · MSVC NumPy wheel using system CRT

- Used delvewheel to redirect two PyPI wheel imports to `msvcp140.dll` while preserving executable section hashes, OpenBLAS and licenses. The x64 venv loaded the intended system DLL and passed 642 FFT and linear algebra tests plus Kokoro tests. Saved the tagged wheel for a later PyInstaller build. [Wheel evidence](WINDOWS_NOTICES.md#testing-an-msvc-numpy-wheel-with-system-crt)

## 2026-12-17 · NumPy source build on Windows x64

- MinGW-w64 built NumPy 2.4.6 with OpenBLAS ILP64 matching the PyPI wheel and without the renamed Visual C++ DLL. Numerical comparisons and offline Kokoro passed. Upstream FFT and linear algebra tests hit access violations, so the wheel remained experimental and the standard build used the existing wheel. [Wheel results and licenses](WINDOWS_NOTICES.md#testing-a-numpy-246-wheel-built-with-mingw-w64)

## 2026-12-17 · Standard Visual C++ CRT moved to system runtime

- Shared a DLL list between PyInstaller and Setup prerequisites. Clean Windows exited with code 1 when the runtime was missing. A clone with 14.52.37025.0 installed per user and loaded all seven standard DLLs from `System32` during offline synthesis. The renamed NumPy DLL matched the original wheel. Upgrade removed 12 matching old CRT copies. [Candidate acceptance](WINDOWS_ACCEPTANCE.md#qa-installer-using-the-system-crt)

## 2026-12-16 · Windows x64 bundled notices

- Staged verified licenses beside the EXE in the portable build and installer. Checked all 19 notice hashes after regular-user install, opened Desktop and verified notice removal on uninstall. Recorded NumPy's renamed Visual C++ DLL for the system CRT trial. [Candidate acceptance](WINDOWS_ACCEPTANCE.md#qa-installer-with-license-notices)

## 2026-12-16 · Windows x64 candidate notice review

- Compared binaries against publisher wheels, the package directory and install log and saved a 208-entry ZIP. Matched libsndfile to the pinned submodule, saved PySide/Shiboken licenses and listed missing notices. The candidate had 13 CRT DLLs. The test installer, handoff and workflows stayed at their existing revisions. [Notice records](WINDOWS_NOTICES.md#windows-x64-candidate-with-a-runtime-check)

## 2026-12-16 · Visual C++ Runtime prerequisite

- Added a system x64 DLL check at Setup startup. Clean Windows confirmed exit code 1 with a Microsoft link when runtime was missing and per-user install code 0 once present. Cached offline synthesis, playback, export and uninstall passed. The 0.1.5 handoff, workflows and base snapshot were preserved. [QA installer acceptance](WINDOWS_ACCEPTANCE.md#qa-installer-with-the-x64-runtime-check)

## 2026-12-16 · 0.1.5 acceptance on clean Windows

- Reproduced `WinError 126` during synthesis and traced `shm.dll` through `torch_cpu.dll` to missing `VCRUNTIME140_THREADS.dll` via PE imports. Adding Microsoft's x64 v14 runtime inside the VM enabled model and voice download, WAV/MP3 export, playback and seek, synthesis with a disconnected NIC, and uninstall with all seven hashes preserved. Saved an ISO-free snapshot to boot from disk. [Clean Windows report](WINDOWS_ACCEPTANCE.md#on-a-clean-windows-vm)

## 2026-12-16 · Clean Windows VM ready

- Installed VirtualBox Base Package 7.2.24 after UAC approval and verified the `VBoxSup` driver. The VM booted Windows 11 Enterprise Evaluation x64 build 26300.9457. After a guest restart, Guest Additions worked and the 0.1.5 installer hash was verified through the read-only share. Saved `clean-windows-before-kokoro` with the VM off and Kokoro absent. [VM configuration and evidence](WINDOWS_ACCEPTANCE.md#pre-release-acceptance)

## 2026-12-16 · Qt FFmpeg Windows build recipe

- Matched the Qt 6.12.0 tag to the FFmpeg 9.0.1 build script, verified the source archive and matched all 17 flags with the DLL in the 0.1.5 evidence. Recorded remaining inputs for reproducibility. [FFmpeg configuration evidence](WINDOWS_NOTICES.md#qt-ffmpeg-configuration-on-windows-x64)

## 2026-12-16 · Clean Windows evidence preparation

- Added a PowerShell script to verify the 0.1.5 installer and seven cache, revision and export hashes through online, offline and post-uninstall stages. Tested it on copies of actual data and reproduced errors from missing or modified files. Downloaded and verified the core VirtualBox installer's signature. Driver installation required Windows administrator approval in that session. [Evidence collection procedure](../BUILD_DESKTOP.md#collect-evidence-for-the-015-installer-on-clean-windows)

## 2026-12-16 · 0.1.5 Git import and file size review

- A temporary Git inventory counted 52 source files totaling about 210 KB. Added ignore rules for archives, installers and caches. Documented uploading a verified 249.6 MiB ZIP to GitHub Releases once authorized. The configuration and two Kokoro voices downloaded without tokens and matched the tested cache hashes. [Release file sizes](RELEASING.md#repository-and-release-file-sizes)

## 2026-12-16 · Windows 0.1.5 source references

- Verified Qt Multimedia 6.12.0 source SHA-256 and FFmpeg 9.0.1 attribution. Matched the eSpeak DLL and all 364 data files in the publisher's GitHub assets and Windows x64 wheel 0.2.4. Recorded outstanding steps to establish binary source correspondence. The installer and handoff ZIP hashes matched their records. [Verification evidence](WINDOWS_NOTICES.md#version-specific-source-references)

## 2026-12-16 · Windows 0.1.5 first use

- Used the exact handoff installer with a fresh test cache. Downloaded Kokoro, Heart and Bella from the UI, saved WAV/MP3 to Unicode paths, then ran with `HF_HUB_OFFLINE=1`. The cache and exports retained their hashes after uninstall. [First-use acceptance](WINDOWS_ACCEPTANCE.md#first-use-with-an-empty-cache)

## 2026-12-16 · 0.1.5 in-place upgrade and handoff

- Reproduced 366 obsolete 0.1.3 files after installing 0.1.4 over it. The 0.1.5 installer matched legacy paths and hashes before removing files. Simulated installer tests covered junctions and modified and unlisted files. [Windows results](WINDOWS_ACCEPTANCE.md#015-installer)
- Passed fresh install and upgrade tests and verified WAV, MP3 and cache hashes after uninstall. Five Qt FFmpeg DLLs, the eSpeak NG DLL and 364 phoneme data files matched PyPI wheels. [Notices](WINDOWS_NOTICES.md)

## 2026-12-16 · Smaller Windows 0.1.4 installer

- Removed Qt PDF, Qt Virtual Keyboard and identified test modules. The installer shrank by about 3.78 MB. All 9,118 installed files matched the portable build. Unicode speaker names, offline Kokoro, playback and seek, WAV/MP3 export, MP3 decoding, exit and uninstall passed on the installed app. [Acceptance](WINDOWS_ACCEPTANCE.md#014-installer)
- Matched FFmpeg CLI to Gyan's ZIP by SHA-256. Collected draft notices and a matching source package for macOS work. [Draft notices](WINDOWS_NOTICES.md)

## 2026-12-16 · Windows 0.1.3 component inventory

- Matched 9,484 installed files to the portable package by SHA-256. Saved the JSON report for the exact installer checksum with binary metadata and verifiable versions.
- The MP3 encoder reported GPL v3 or later and the Qt FFmpeg DLLs reported LGPL 2.1 or later. Flagged Qt PDF, Qt Virtual Keyboard and test modules for package reduction. [Component inventory](WINDOWS_COMPONENTS.md)

## 2026-12-16 · Windows 0.1.3 overwrite confirmation

- Reproduced 0.1.2 overwriting a WAV during a native dialog check. In 0.1.3 the app confirms replacement of existing Windows files. Export preserves a concurrently created target when replacement has not been authorized.
- Built locally with existing Python and Inno Setup. All 33 tests passed. The hash-verified installer passed **No**, **Yes**, save-to-new-path, exit and uninstall tests for WAV and MP3. [Acceptance report](WINDOWS_ACCEPTANCE.md)
- Prepared the 0.1.3 source ZIP including `scripts/ci.py`, checked workflows and ran checks after extraction. Added architecture, memory, storage and tool checks before macOS dependency setup. [macOS build guide](../BUILD_MACOS.md)
- Verified in-place Windows upgrade from 0.1.2. Both builds synthesized offline with the same cache. WAV, MP3 and cache hashes matched after upgrade and uninstall. [Upgrade results](WINDOWS_ACCEPTANCE.md#in-place-upgrade-from-012)

## 2026-12-16 · Local CI

- Added `scripts/ci.py` with `check`, `interfaces` and `build` jobs shared with GitHub workflows. On Windows it uses a short checkout-specific directory under `%TEMP%` to avoid dependency path-length issues.
- Windows passed Ruff, 21 offline tests and six Qt/FFmpeg/Gradio tests. JUnit is at `.build/local-ci/interface-tests.xml`. The 0.1.2 installer built in `release/windows-x64/` with SHA-256 `fc07132caac2d124721f841cb472841804c83f9c60d5760178decd93e58c8a3f`. The portable build initialized an audio session offscreen.
- Checked workflow configuration, build path handling and macOS Bash syntax. Building the `.app` still required an Apple Silicon Mac or macOS arm64 runner. [Run CI locally](DEVELOPMENT.md#run-ci-locally)

## 2026-12-16 · Windows 0.1.2 synthesis reliability

- Wrote WAV incrementally by dialogue turn to a temporary file and published after all turns passed. Removed the partial file on later failure and preserved the previous WAV.
- Distinguished model download failures from voice download failures. The Vietnamese message identified the missing voice and explained retrying with a cached voice. Original details remained in the log.
- Peak Python allocations for a simulated 60-turn, roughly 20-minute dialogue fell from 221.1 MiB to 4.2 MiB under `tracemalloc` with identical WAV checksums. Kokoro synthesized about 71 seconds of audio from the same 213-word script.
- The 0.1.2 installer handled missing Bella, preserved the prior WAV, allowed an offline retry, replaced the destination with the expected audio and uninstalled on the physical host. [Acceptance report](WINDOWS_ACCEPTANCE.md)
- Prepared the 0.1.2 source, configuration, tests and project docs for private GitHub import and the macOS arm64 workflow. [macOS build guide](../BUILD_MACOS.md)

## 2026-12-16 · Windows 0.1.1 seeking fix and macOS preparation

- Reproduced End moving the slider without updating playback. Synchronized the slider and playhead in both directions while blocking signal feedback from player updates. Added a Qt keyboard regression with a real WAV.
- Built Windows x64 0.1.1. The installed app synthesized one, three and four speakers offline and passed playback after seeking, pause and stop at the start. [Acceptance report](WINDOWS_ACCEPTANCE.md)
- Reviewed Windows host resources and installed VM components. The host lacked a usable hypervisor at the time, so acceptance used physical Windows.
- Used the shared PyInstaller configuration to define a macOS arm64 bundle and added the build recipe, dependency constraints and manual workflow. Checked shell syntax, configuration branches and wheel metadata. [macOS build guide](../BUILD_MACOS.md)

## 2026-12-16 · Windows x64 0.1.0 installer

- Built the current source using portable Inno Setup 6.7.4 and a fresh Python venv. `-ReleaseRoot` routed builds to a separate acceptance directory.
- Verified regular-user install and uninstall, first synthesis from empty cache, offline reuse and 24 kHz WAV/MP3 exports through Windows dialogs to Unicode paths. Reinstallation, offline synthesis and final removal also passed. [Acceptance report](WINDOWS_ACCEPTANCE.md)
- The next milestone was a clean Windows test before Apple Silicon verification.

## 2026-12-16 · 0.1.0 source structure

- The extracted snapshot included two interfaces, a Windows installer and build output. The legacy installer hash matched its accompanying record. The bundled `.venv` referenced Python on a different machine. [Initial audit](AUDIT.md)
- Organized the code into one Python package with Desktop as the main entry and Gradio using the shared synthesis service. Platform handling, model loading and FFmpeg processes live in runtime.
- Desktop now stages exports before publishing to the destination. It attempts to clean failed sessions and logs cases where files are held open.
- The original suite passed 14 offline tests. After restructuring, Windows passed 20 offline, five Qt/FFmpeg and Gradio, and two real Kokoro/eSpeak tests. The integrations passed again with `HF_HUB_OFFLINE=1`. A short-path venv resolved Transformers failures caused by long paths.
- Built the wheel and a PyInstaller Windows x64 portable app. UI Automation verified a five-second WAV from the default dialogue in Hub offline mode with Heart and Bella preloaded. The test host lacked Inno Setup at this stage. The next milestone was a clean-Windows installer.
- Checked PowerShell and workflow YAML syntax, read-only permissions and documentation links locally. A simulated Actions job summary passed. The extracted snapshot did not have a GitHub Actions session to run workflows on a runner.
