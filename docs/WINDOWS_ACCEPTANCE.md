# Windows x64 acceptance testing

## 0.2.5 expressive desktop preview

The unsigned Setup EXE for commit `46cf129d633f1a6233cb2b0a19f80ca62e9f54fe` is 134,459,770 bytes. Its SHA-256 is `e727396bbbfcf1a55143d1fdfbd5ec18e3c2069b4092e34c6ef45721a5d124d8`. The separate Setup verifier matched 3,962 portable files and three NSIS resources.

On a disconnected Windows 11 build 26300 virtual machine, the installer ran under a standard user and created the Start menu shortcut. The installed app used its four Qwen3-TTS voices offline, reopened a saved project, played and exported audio, and stopped generation safely. An independent decoder verified the WAV and MP3 exports. A duplicate installation was refused. Uninstall and reinstall succeeded, with the earlier project database and an exported WAV unchanged. The release assets include the installer and acceptance report.

## 0.2.4 Windows package size candidate

| Artifact | Baseline | Optimized |
| --- | ---: | ---: |
| Setup EXE | 138.02 MiB | 128.22 MiB |
| Portable ZIP | 139.29 MiB | 129.23 MiB |
| Installed files | 397.23 MiB | 316.65 MiB |

The size candidate removes 133 spaCy C and Cython compilation inputs. The installer with SHA-256 `528409cd00bf9e0814144af7a4de29342c38b11dbf6d9264b053b3c166fb6cdf` matched all 3,961 portable files, including 155 unchanged dependency native binaries and 101 unchanged third-party notice files. The setup verifier also matched three NSIS resources. The portable ZIP SHA-256 is `2ceab9a3ae8a82e596417209c7f5fbd00cd1b6256503cf0e583fb1bedc55f594`.

The verified payload passed offline Kokoro synthesis, generation stop, voice management, playback and seeking, saved project reopening and deletion, and independent WAV and MP3 decoding. The source checkout passed separate real-model Qwen3-TTS tests. The exact Setup is unsigned. The optimized candidate has its own local handoff with checksums and the matching source ZIP. [Release size checks](RELEASING.md#repository-and-release-file-sizes)

On a disconnected Windows 11 build 26300 clone, Setup returned code 1 before the Visual C++ prerequisite was installed. After installing Microsoft-signed Visual C++ Redistributable x64 14.52.37025.0 in the clone, the same Setup installed without elevation and all 3,961 inventoried files matched. It registered the Start menu shortcut and refused a duplicate installation. The installed copy passed the full offline bundle acceptance and independent FFmpeg decoding of both exports. The test then uninstalled, reinstalled and uninstalled again. Each removal cleared the program files, uninstall entry and shortcut. The test project database and a separate WAV fixture kept their hashes. The original snapshot inventory matched before and after. Evidence is in `.build/local-ci/windows-size-clean-vm-acceptance.json` and the local handoff.

## 0.2.4 voice library and unsaved draft candidate

The unsigned Windows Setup SHA-256 is `414745b5d7a5a0b7e994cd930807c1dbb4e8300fed7e56c96442fd63dfefb6e6`. The portable ZIP SHA-256 is `1260d6b3ef7db6f6a33a7115391570398ef311717561f5c3d6f706602f6bd7ab`. All 4,094 installed payload files matched the portable inventory. Its 155 third-party native files match the reviewed hosted 0.2.4 input.

Local CI validated the six workflows and passed 56 offline and 17 interface tests. Thirteen native Windows Qt tests exercised draft preservation during navigation, the three decision buttons, the two voice libraries, and generation stop. The installed EXE passed playback, safe cancellation, voice removal, and independent decoding of WAV and MP3 in an isolated offline session. The installation preserved the three existing saved projects. The matching source archive and acceptance reports are stored alongside the verified Setup.

The source ZIP has SHA-256 `3d2e954e0086313b01f4ec8bfba3c47c37ce25d0cd86dbfeeddf6edcd2a644f569`. All 199 files passed the ZIP's internal manifest and matched commit `17c3c2603a1cac588a5ee6796e076c7cefc7a50c`. With Git's Windows checkout conversion disabled, 190 files matched byte for byte and nine differed only in text line endings. Both Windows payloads matched the saved checksum list. The local comparison is in `.build/local-ci/windows-macos-source-parity-17c3c26.json`. [Apple silicon QA run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/51140733199)

## 0.2.4 character panel candidate

The right-side Characters panel moves with the workspace layout. It groups voice, pitch, and expressive direction for the selected character. The script keeps its full width when the panel is closed. Native Windows tests exercised keyboard opening and closing, intermediate animation frames, rapid reversal, resizing with the panel in motion, page changes, and preservation of the edited draft in English and Vietnamese. Screenshots and interface test reports are under `.build/local-ci/`.

The unsigned Setup has SHA-256 `de9a216e5da3a994ed9a1deabdfb36ee6113383de47c817cd9d7c3495ea1bc5f`. The corresponding portable ZIP has SHA-256 `63b89bbd27615de724b14133ef3bf8363a27b74e6096d845fa917c257ef5f3b1`. Its 155 third-party native files match the reviewed hosted 0.2.4 input. The portable inventory also verifies the project license, the matching eSpeak build record, and 101 notice files. The archive excludes model weights, audio samples, SQLite projects, the FFmpeg executable, and local package-installation URLs.

Local CI validated six workflows and passed 53 offline tests and 14 interface tests. Ten Qt tests also ran with the Windows platform backend at high display scaling. Two integration tests used the approved local expressive model to compare delivery and generate, reopen, play, and export a four-character project.

The Windows user's installed copy matched all 4,094 portable files. The owner's three existing projects remained identical after the old Setup was removed and the new one installed. Windows UI Automation verified the four-character demo opened, the script stayed clear of the panel, and its width returned when the panel closed.

## 0.2.4 Windows x64 Setup payload verification

- Local CI built the per-user NSIS 3.13 Setup using the reviewed 0.2.4 portable bundle. The Setup SHA-256 is `ab975e1016545bf023378788756d1bdd31ea049902fcc8ac5c9d41063d602723`. Windows reports Dialogue Listening Studio 0.2.4 and Authenticode `NotSigned` for the Setup.
- All 4,086 extracted app files matched the portable ZIP inventory. The three installer resources matched the official NSIS compiler archive. The verifier rejected an incorrect SHA-256 and an earlier Setup with missing version metadata. [NSIS provenance](WINDOWS_NOTICES.md#024-nsis-setup-provenance)
- The EXE extracted from the exact Setup passed offline synthesis, playback, seek, project reopening and deletion. Independent FFmpeg decoded the WAV and MP3, and both hashes matched the portable QA outputs.
- A standard account in the disconnected Windows 11 guest installed the exact Setup, verified all 4,086 installed app files, and checked the versioned Start menu shortcut and uninstall registration. The installed app passed offline playback and WAV/MP3 export. Setup refused a duplicate installation. The accessibility check reopened and regenerated a project, queried the project list during deletion, and observed the database shrink from 253,952 to 16,384 bytes. The earlier freeze did not recur in this run.
- Uninstall removed the app folder, shortcut and registration. Reinstall restored them, and the final uninstall removed them again. The saved fixture database and both exported files retained their hashes after each operation. The local handoff and guest reports are in `release/windows-x64-0.2.4-setup-qa/`.
- A separate first-run test installed the same Setup with an empty cache. The application log recorded unauthenticated download requests for the pinned ONNX model, configuration, Heart and Bella voices. The probe verified all four file hashes. After disconnecting the guest network, restarting and regenerating produced the same WAV SHA-256 with no additional logged requests. An independent decoder accepted four exports, and uninstall preserved the fixture data. The handoff includes `vm-acceptance/setup-cold-first-use.json`. The VM shut down after the tests when free space on its host drive fell to about 121 MiB.
- The exact Setup installed 0.2.4 alongside earlier versions on the local Windows host. The Start Menu shortcut, per-user uninstall entry and installed app passed verification. The packaged probe used the cached model and an isolated project database. It generated and reopened audio, played and sought to 3.4 seconds, exported WAV and MP3, and deleted the test project while preserving the exports. The handoff includes `local-installation-acceptance.json`.

## 0.2.4 Windows x64 local bundle verification

- Local CI built the unsigned ZIP from the matching source archive. The portable SHA-256 is `04462eb9e7d41dadd174a1270043cdd7cf26c63570344de87bfe7c0b62b321fe`. All 4,086 extracted files matched the inventory and all 155 third-party native files matched the reviewed hosted build.
- The extracted EXE completed three tests with the pinned Heart and George assets in the local cache. Each test used the native Windows WAV backend with the Qt offscreen display platform. It played and sought the audio, reopened the project, and exported WAV and MP3. Each delete reduced the SQLite file from 339,968 to 16,384 bytes while preserving both exports. Independent FFmpeg decoding passed for all six files. Each WAV had SHA-256 `653126324b25e4db6a0f0701fd90f14c44648406ee162bf5b11a1fbb93865c10`.
- The EXE rejected an existing evidence folder and preserved its contents. With an empty cache in offline mode, generation failed and reported the missing asset in the isolated QA log. The package, matching source and evidence are in `release/windows-x64-0.2.4-bundle-qa/`.
- A separate source diagnostic ran 92 Windows delete cycles with the native media backend and 234 external Windows UI Automation lookups. The intermittent freeze from the earlier VM run did not recur in this diagnostic. The earlier VM freeze remains unverified on the rebuilt ZIP.

## 0.2.4 Windows x64 signing QA

- The unsigned hosted ZIP has SHA-256 `28285316cb3ade132a4fbcaeff59653a18235ef196786eb46300d0b14913a149`. A standard Windows 11 guest verified all 4,086 extracted files. All 155 third-party native files matched the reviewed 0.2.2 candidate. [Hosted Windows run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/50819461127) · [Component provenance](WINDOWS_NOTICES.md#024-hosted-signing-input-provenance)
- From an empty cache, first use fetched the four pinned model and voice files. The guest played the WAV, reopened the project, and generated the same dialogue after disconnecting its network adapter. Independent FFmpeg decoded the MP3 and all three WAV exports. The first generated, reopened, and regenerated WAVs shared SHA-256 `82e641d4225954ddb815a595a644591cd364ac158fe317a4efbb1fa7e8c27117`.
- During the first deletion, SQLite reclaimed the space and the application window stopped responding while the automation queried the project list. An isolated offline retry waited for the database update before querying the list. The database shrank from 389,120 to 16,384 bytes, the list refreshed, and the application closed normally. Further investigation is required before closing the intermittent Windows UI issue. The original run and follow-up records are in `release/windows-x64-0.2.4-signing-qa/`.

## 0.2.4 project-list accessibility QA

A clean linked Windows 11 x64 guest on build 26300 used Visual C++ Runtime 14.52.37025.0 and had no network adapter. The probe verified the portable ZIP SHA-256 and every file against its inventory. It opened and played a stored WAV, alternated active and paused playback during deletion, and queried the project row through Windows UI Automation while the app updated. Synthetic project data, settings paths and exports were isolated from the installed app.

- The historical hosted ZIP `28285316cb3ade132a4fbcaeff59653a18235ef196786eb46300d0b14913a149` reproduced the freeze in round eight. After confirmation through UI Automation, the database shrank from 7,077,888 to 2,367,488 bytes. A separate SQLite read verified that eight deletes had committed and four projects remained. The window stopped responding before it displayed the completion status.
- The Desktop update keeps existing project rows available to accessibility clients. The project list removes only deleted items, updates changed rows in place, and moves an existing row when its sort position changes. Local tests cover row identity and selection across navigation, updates and deletion.
- The rebuilt portable ZIP `766ff150a677a238a062ae14b2d582329be443ce58b1842a56f17fedbb400079` passed 36 delete rounds across three clean app sessions and 215 external accessibility queries. One session synthesized its first project with the pinned Kokoro cache before playback and deletion. Every session closed normally with zero projects left in its test database. The preserved WAV retained its hash.
- The portable EXE passed offline WAV and MP3 export, independent decoding, and the bundled Help check. All 155 third-party native file hashes matched the reviewed Windows 0.2.4 package. The new NSIS Setup payload matched all 4,094 portable files and three reviewed NSIS resources.
- The unsigned Setup SHA-256 is `26d4a1a3e9d2dcae5edee60ff7ea33722af8f85deb2d67be0757c4b21cf81d46`. An unelevated install verified all 4,094 files, the Start Menu shortcut, and the uninstall entry. The installed EXE opened all five Help documents and passed cached Kokoro synthesis, playback, project reopening and deletion, and decodable WAV and MP3 export. Uninstall preserved the fixture project database and separate export. Local reports are in `release/windows-x64-0.2.4-project-list-qa/evidence/`.

## 0.2.2 Windows x64 release candidate

- Source ZIP SHA-256 `525bf15efec9f7620c3860bb0e3f0a4beb89b24f1f3a005c4ea33e174e34ac76`. Its 172-file manifest validated. The Windows build passed Ruff, the offline suite, and Qt. The complete source verification passed 46 tests across offline, Qt, Kokoro integration, and optional Gradio groups.
- Setup SHA-256 `8e57afb2eb352f4d2d3bbf1861d1d5ab1fdca853e38d0d36787e50844e7862f5`. The installer matched all 4,090 files in the portable inventory. The recipe removed the NumPy local origin record. All 156 third-party native files matched the 0.2.0 public preview. [Native provenance](WINDOWS_NOTICES.md#022-candidate-provenance)
- The empty cache received the pinned vocabulary, model and two selected voices. Application logs showed unauthenticated HTTPS HEAD and GET requests for the assets and Hugging Face's CDN. After disconnecting the guest, reopening and regenerating the project produced the same WAV SHA-256 `82e641d4225954ddb815a595a644591cd364ac158fe317a4efbb1fa7e8c27117`.
- The same VM installation verified playback, four decodable exports, project deletion, and uninstall with the network disconnected. Project storage fell from 389,120 to 16,384 bytes. The test reacquired the accessibility tree after deleting the project. Uninstall preserved the database and exports. Local evidence is in `release/windows-x64-0.2.2-qa/windows-cold-project-acceptance.json`.

## 0.2.1 Windows x64 QA setup

- Windows ran 31 offline tests, 5 Qt tests, 6 Kokoro and eSpeak integration tests, and 4 optional Gradio tests. Ruff lint and format checks passed. The exact source ZIP used for the build had SHA-256 `e32e5b601b7db250e2991ffe1ff6e40858930c79abab60083901c78871e09627`.
- The NSIS setup SHA-256 was `528e2ca02c5fcc98a24ab07d240da2c4e1471a09ea06c14646f00f059b584558`. A disconnected Windows 11 x64 VM installed and verified all 4,091 inventoried files and the Start Menu shortcut. The VM used a verified Kokoro cache and a separate local FFmpeg encoder.
- A project saved by 0.2.0 with shared pitch `2` opened with `2` on all four speaker rows. The UI saved and restored `-6, -2, 3, 6`. The first and third speakers used the same Kokoro voice. A second generation after closing and reopening the app produced the same 14.53-second WAV byte for byte.
- WAV and MP3 exported to Vietnamese paths and decoded successfully. Playback advanced, paused, sought to two seconds, and stopped at the start. Uninstall preserved the project database and the exports. The exact setup also installed on the local Windows host, where all 4,091 files and the versioned Start Menu entry were verified.

## 0.2.0 Windows x64 preview setup

Local CI built the Windows preview from source archive SHA-256 `383a5676bf373edb63fce525f185ac3b5c38c5967788de0e07d8454b816c0885`. The portable inventory listed 4,091 files and 157 native binaries. All upstream native binary hashes matched the previous English 0.1.6 candidate. NSIS 3.13 packaged the same build using zlib. [Setup recipe](../BUILD_DESKTOP.md#build-the-per-user-windows-setup)

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Windows setup EXE | 144,983,594 | `3a33177ba7cbee682b01b0862e3b1c2780bd49187580f5495a386905394800c8` |
| Portable ZIP | 146,315,440 | `db4c591580553f77f065a2f7e8d21885a1d99aee8bb2d7cd02ecd4c64cd030da` |

- Ruff, 26 offline tests, five Qt tests, four Gradio tests and six Kokoro/eSpeak integration tests passed. Tests covered pitch frequency and duration, local storage, stale revisions, freeing space, and reopening, switching languages and deleting projects through Desktop.
- A Windows 11 VM with the network disconnected installed the exact setup for the current user. All 4,091 installed file hashes matched the portable inventory. The app generated a five-second dialogue using cached Kokoro assets, passed playback and seeking, and exported WAV and MP3 to Unicode paths. Independent FFmpeg decoded both files.
- The Projects page displayed the saved exercise. The Settings and Help pages opened. After silent uninstall, the shortcut and application were removed and the project database and both audio export SHA-256 values matched. The same installer was installed on the local Windows host, where all 4,091 files and the 0.2.0 main window were verified.
- **First use of the exact published setup.** A separate Windows 11 VM run started with an empty cache. The installed EXE downloaded and verified the pinned ONNX model, phoneme table and the Heart and Bella voices. Hugging Face logs recorded token-free HTTPS HEAD and GET requests for those assets and their CDN.
- **Offline project lifecycle.** With the guest network disconnected, reopening the project restored the saved WAV. Regenerating the same dialogue offline and exporting it again produced the same SHA-256 `82e641d4225954ddb815a595a644591cd364ac158fe317a4efbb1fa7e8c27117`. A page switch invalidated the automation element during the deletion check. The check continued on the running app with a fresh element. Deleting the only QA project reduced its database from 389,120 to 16,384 bytes and preserved all four exported files. They decoded with independent FFmpeg and their hashes stayed the same after uninstall.
- **Real voice pitch.** A two-speaker Kokoro CPU sample with pitch set to −3, 0 and +3 semitones produced three distinct 156,000-sample WAV files with the same duration.
- The preview is unsigned. Repeat the checks for the approved signed artifacts. [Code signing policy](SIGNING_WINDOWS.md)

## English Windows 0.1.6 portable candidate

On 2026-12-21, local CI built the unsigned candidate from the source archive with SHA-256 `85084b61338b21dcfa0b44cd3c7b47f4905a12396d9d400c75c0eca3d38e40c8`. The ZIP contains 4,086 files, including 157 native binaries and 101 license and notice files. The inventory matched all third-party native binaries and the complete eSpeak payload of the public preview.

| Artifact | Size in bytes | SHA-256 |
| --- | ---: | --- |
| English portable ZIP | 146,281,910 | `22c39555290015b741bba9608485117b94c330fcee99482e892917f6cdabbdbe` |
| EXE inside the ZIP | 19,632,556 | `7e02cb2b3ec3e5b817ba2d3e1bdf9606f086daad5948e113022f4815633d9b0c` |

- Ruff, 23 offline tests, eight Qt and Gradio tests, and six Kokoro/eSpeak integration tests passed. The new provenance check accepted both reproducible eSpeak build outputs and rejected the earlier source recipe.
- A disconnected Windows 11 Enterprise Evaluation VM verified the ZIP and EXE. Desktop loaded the reviewed eSpeak DLL, Qt 6.12.1, system Visual C++ runtime and CPU ONNX Runtime. It generated a 7.8-second two-speaker dialogue with numbers from the verified model cache.
- Playback, pause, seek, stop, and WAV/MP3 export to a Unicode path passed. Empty input displayed an English warning and preserved the preview. The test verified 91 source and license files and preserved five legacy cache files. Both exports decoded with independent FFmpeg after Desktop closed and matched the public preview's output for the same input by SHA-256.
- **First download on this exact ZIP.** A separate Windows VM run started with zero cache files. The app downloaded the ONNX model, phoneme table and the Heart and Bella voices, and verified all four SHA-256 values. Hugging Face download logs recorded token-free HTTPS HEAD and GET requests to `huggingface.co` and `us.aws.cdn.hf.co` for these assets. The earlier DNS timeout cleared when the QA guest was started with host network access approved for this test. [Data flow](PRIVACY.md)
- **Offline restart.** With the guest network disconnected, the same dialogue generated from the downloaded cache. The online and offline WAVs both had SHA-256 `82e641d4225954ddb815a595a644591cd364ac158fe317a4efbb1fa7e8c27117`. Both WAV files and the MP3 decoded with independent FFmpeg. The local QA report is `release/english-windows-qa/windows-cold-start.json`. Repeat acceptance on the SignPath-signed package. [Code signing policy](SIGNING_WINDOWS.md)

## Dialogue Listening Studio 0.1.6 with a reproducible eSpeak build

Local CI built the signing-input portable ZIP from the source ZIP with SHA-256 `2c3488978e5e3f15103104a0b3351519dedc3a5f20d764ceb97f28301f4bac0d`. The inventory recorded 4,086 files, including 157 native binaries.

| Artifact | Size in bytes | SHA-256 |
| --- | ---: | --- |
| Signing-input portable ZIP | 146,284,027 | `b792de083f72ccacf2f0787b705fcbc6e86b3c9c39dde17fe88abea2d9fff292` |
| EXE inside the ZIP | 19,633,176 | `ba47908891dc431c7d3b7dc00d8610b320fc261ab2bd86e9acbfbf2e6abc745b` |
| QA installer | 101,002,130 | `99af89452a643a5342dd16ec37f3cb88a3bbabf62e47ec6c60da2288fcdd5e62` |

- Two builds from pinned eSpeak sources produced identical SHA-256 checksums for the DLL and all 364 data files. The corresponding 365 ZIP entries matched both builds. Five test sentences produced the same IPA transcriptions as the previous build for both the US and UK English eSpeak voices.
- The signing configuration passed validation against the official SignPath XML schema. Its EXE path matched the ZIP, and EXE metadata reported Dialogue Listening Studio 0.1.6. [Signing configuration](SIGNING_WINDOWS.md)
- In a disconnected Windows 11 VM, the portable build loaded the new eSpeak DLL, synthesized a two-voice dialogue containing numbers, played it and exported WAV and MP3. Both exports matched the previous candidate by SHA-256 for the same input and decoded with a separate FFmpeg installation.
- The QA installer installed the 4,086 inventoried files, created a shortcut and launched the application. Uninstall preserved the WAV and MP3 exports. The portable EXE and QA installer were unsigned.
- **First use of the verified portable build.** The VM checked the ZIP and EXE hashes, started with zero cache files and synthesized a test dialogue. The four downloads matched the expected SHA-256 values for the ONNX model, phoneme table and two selected voices. Hugging Face logs recorded token-free HTTPS `HEAD` and `GET` requests to `huggingface.co` and `us.aws.cdn.hf.co`. The HTTPS redirect from the pinned model URL was checked. [Official download hosts](https://huggingface.co/docs/hub/en/models-downloading#downloading-behind-a-proxy-or-firewall)
- **Restart after disconnecting NAT.** The app synthesized the same dialogue from cache. The WAV hashes matched before and after disconnection. The download library log recorded no further request URLs. [Privacy](PRIVACY.md)

## Dialogue Listening Studio 0.1.6 with bundled licenses and library source

Local CI used a source ZIP with SHA-256 `dc1669c98e2213a7971a5ac974880d73543822cb6a3785b0172847d109c16b8e`. The portable build contained 4,086 files, including 157 native binaries and 101 files in `ThirdPartyNotices`. All 62 num2words and 23 phonemizer Python files in `_internal` matched their upstream source distributions byte for byte. The Windows package used the configured HTTPS download route with Xet excluded.

| QA artifact | Size in bytes | SHA-256 |
| --- | ---: | --- |
| Windows x64 portable ZIP | 147,979,241 | `c488aaab31b6e50dd3ccf45ab8a038eb5217d877257ac14fbd7514cdde44139d` |
| EXE inside the ZIP | 19,633,176 | `c99afb0ae4684249b8a6ae1ac257f4c361c942f92bcbc561fae2b001fddc1025` |
| QA installer | 101,004,033 | `d10a083f55442a40b9e5fac07dd58598c2a1c05bb05bfa1d63d4a344bced13b4` |

- Local CI passed 23 offline and four GUI tests. The disconnected VM verified 85 library source files and four license files in the exact ZIP. It synthesized two voices with cardinal and ordinal numbers, played, paused, sought and exported WAV/MP3 to a Vietnamese path. Empty input preserved the preview. Five files in the existing cache retained their SHA-256 hashes.
- The installer showed the DLS logo, created a Start Menu shortcut and installed all 4,086 files with hashes matching the portable ZIP. The installed app opened successfully. After uninstall, both exports retained their SHA-256 hashes and decoded using an independent FFmpeg.
- The candidate was an unsigned QA build. The release records included the matching ZIP inventory, checksums and 13 verified upstream source archives. [Windows signing](SIGNING_WINDOWS.md)

## Dialogue Listening Studio 0.1.6 with Kokoro ONNX

Local CI built the portable package from a source ZIP with SHA-256 `5f4b757037fd4ff2504262040e1a26ff7e19e4d24aae6ce20a9244fe3d7cef18`. The inventory listed 4,028 files, including 99 notice files and 158 native binaries. The build excluded PyTorch, oneMKL and Intel OpenMP DLLs. The EXE and installer shared the Dialogue Listening Studio product name and seven DLS icon sizes from 16 to 256 px.

| QA artifact | Size in bytes | SHA-256 |
| --- | ---: | --- |
| Windows x64 portable ZIP | 155,453,465 | `a1a905ee9cb30e8c557e2dbfa4678742f5ec261ee91ed31b5127478a9dd345df` |
| EXE inside the ZIP | 19,949,625 | `a6a6683055f00b1db2ae6ea06969cf371e605ec30595817a35a7e08ebb1b5787` |
| QA installer | 103,870,323 | `f8f555a2764c6b08deeb98c8faec92f50bed363a0e01e2f953de5f5805a10721` |

- **Source tests.** Passed 23 offline, eight GUI and Gradio, and six Kokoro/eSpeak integration tests. Real inference covered all 11 voices, different speeds and long input. The empty-cache test requested the model, phoneme table and two selected voices. Gradio ran on loopback from the source ZIP, displayed the logo and favicon, and created WAV and MP3 from the local cache.
- **Portable build in a disconnected VM.** Loaded Qt 6.12.1, source-built eSpeak, system CRT and two native ONNX Runtime modules. Tested two-voice synthesis, playback, pause, seek, stop and both export formats in a Vietnamese path. Empty input preserved the preview. Both exports retained their hashes after exit and decoded using separate FFmpeg. Five existing Kokoro cache files retained their hashes.
- **Installer in the same VM.** Verified the DLS name and logo in the wizard, ran a per-user install and checked SHA-256 for all 4,028 files against the portable inventory. Verified the Start Menu shortcut, launch and uninstall. Both exports retained their hashes.
- **Release status.** The QA EXE and installer were unsigned. Repeat acceptance testing on the signed artifacts. The VM reports and screenshots are in `.tools/public-release-0.1.6/`. [Windows component records](WINDOWS_NOTICES.md) · [Signing policy](SIGNING_WINDOWS.md)

## 0.1.6 QA build with Qt 6.12.1 and system CRT

- Local CI used the source ZIP, an offline eSpeak 1.52.0 build and the NumPy 2.4.6 wheel adapted to system CRT. The portable ZIP contained 9,173 files and had SHA-256 `c313e707bac36b0adc287d8503c9fbabf78283582d5f5eb3b46df114771f50e2`. The original EXE hash was `a07fd60dab16200075d48036aba926dcdc6aafa27007c162ef40741ed1c265fb`.
- The disconnected VM verified the ZIP before extraction. The process loaded Qt 6.12.1, source-built eSpeak and `System32\msvcp140.dll` 14.52.37025.0. Two-voice synthesis, playback, pause, seek and WAV/MP3 export to a Vietnamese path passed. Empty input showed an error and preserved the preview. Qt and NumPy records in the 95-file `ThirdPartyNotices` directory were verified by SHA-256.
- The candidate used PyTorch CPU with oneMKL for internal QA. Evidence and inventory are in `.tools/public-release-0.1.6/`. [Windows inference dependencies](WINDOWS_NOTICES.md#numpy-and-windows-inference)

## 0.1.6 portable candidate with source-built eSpeak

- Local CI replaced the DLL and 364 data files with an offline eSpeak NG 1.52.0 build. The EXE hash was `230ac684a00d097dc40cb8d2cf03dfed550a8588f044c4ab49b7535f7daab3a0`. In a disconnected VM the app loaded the DLL with SHA-256 `80d979a3b47a3a5f6cd84ff3e650583069c2c7e937baa13348651c7481742619`.
- Two cached voices synthesized successfully. Playback used Windows Media Foundation and passed play, pause, seek to two seconds and stop at the start. WAV and MP3 exports to a Vietnamese path retained their SHA-256 hashes after exit. MP3 export used separate FFmpeg. Six Kokoro/eSpeak tests passed with this DLL.
- Qt 6.12.1 passed four GUI tests in a separate environment. A second disconnected VM test replaced 43 Qt/PySide/Shiboken DLLs and bindings in a portable copy with matching paths from three Qt for Python 6.12.1 x64 wheels. The EXE loaded `Qt6Core.dll` version `6.12.1.0` with hash `2ddd0de52a60683fb8ae000e81755334a2892eb75e3b7a720a5cf721e6539835`. Media Foundation played WAV, and both exports decoded and retained their hashes after exit. The inventoried ZIP used Qt 6.12.0. [License records](WINDOWS_NOTICES.md#scope-of-the-016-portable-candidate)

## 0.1.6 portable candidate for public release preparation

- Local CI built an unsigned QA candidate with `ProductName` Kokoro Listening Studio, `ProductVersion` 0.1.6 and EXE SHA-256 `3d46dd30eddc2b1b4550a867eecb21291d160cf23b3e160d73f842a4cea7e30c`. It included 29 notice files. A separate venv used verified dependencies. The payload excluded Mesa, FFmpeg CLI, Qt FFmpeg DLLs and plugins, and libsndfile.
- The EXE ran with a verified cache in a disconnected Windows x64 VM clone. It used `windowsmediaplugin.dll` and `MFPlat.DLL` for WAV playback, paused, sought to two seconds and stopped at the start. It exported WAV and MP3 to a Vietnamese path using separate FFmpeg on PATH. Both files retained their hashes after exit. The automated test measured player state and decoding with a virtual audio device.
- An empty-cache source run downloaded the configuration, weights and two selected voices. Gradio from the extracted source ZIP created WAV and MP3 on `127.0.0.1`. The test process's socket probe recorded only loopback traffic. QA evidence and artifacts are in `.tools/public-release-0.1.6/`. [Source release scope](PUBLIC_DEPENDENCIES.md) · [Signing](SIGNING_WINDOWS.md)

## Audio generation and export candidate from 2026-12-19

- Local CI created the unsigned 0.1.5 installer at `.tools/vm/stability-qa-20261219/candidate/KokoroListeningStudio-Setup.exe`. Size 260,691,891 bytes. SHA-256 `47d0a2f3de2319c756cd7d56e2d0b0574236d9412fef64134ba45a062913139c`. The separate build reused verified dependencies, standard NumPy and PyTorch CPU. Network restrictions required reusing the installed spaCy package and checking the recorded wheel hash. Ruff, 22 offline, four Qt/FFmpeg and five Kokoro/eSpeak tests passed. The portable contained 56 notice files.
- The per-user installation used a clone from `clean-windows-disk-boot` with Windows 11 Enterprise Evaluation x64 build 26300. Visual C++ Redistributable x64 `14.52.37025.0` was installed in the clone. The test verified the installer hash, registered version and Start Menu shortcut target.
- After NAT was restored, the empty Hub and Xet caches populated with the configuration, 327,212,226-byte weights, Heart and Bella at revision `f3ff3571791e39611d31c381e3a41a3af07b4987`. Launch through synthesis took 191.3 seconds. Play, pause, seek two seconds and stop passed. Regeneration cleaned the previous temporary WAV and MP3 and preserved both exported file hashes.
- With NAT disconnected and `HF_HUB_OFFLINE` unset, synthesis from cache took 16.7 seconds in the successful run. A OneDrive dialog obscured the first export attempt. After dismissal and relaunch, Unicode-path exports passed. All four WAV and MP3 files decoded to 119,400 mono samples at 24 kHz with bundled FFmpeg.
- Uninstall removed the app, registration and shortcut. Seven hashes for the cache and original exports matched after the offline run and uninstall. The clone was stopped. Original snapshots and 14 hashes for the installer, handoff, build settings and source indexes matched their records. Evidence is in `.tools/vm/stability-qa-20261219/evidence/`.

### In-place upgrade and Desktop error handling

- The disconnected clone used runtime `14.52.37025.0`. The handoff 0.1.5 install launched from Start Menu, generated audio from the verified Heart and Bella cache and exported WAV/MP3 to a Vietnamese path. The 2026-12-19 candidate upgraded the same per-user installation and removed all 12 listed old CRT DLLs. Version, shortcut and new EXE hash matched. The test checked 477 installed files including 56 `ThirdPartyNotices` files.
- With the NIC disconnected and `HF_HUB_OFFLINE` unset, the upgraded app generated audio. For WAV and MP3, cancelling Save and declining overwrite preserved the target. Accepting overwrite produced the same hash as the session audio. Empty input displayed a Vietnamese error and preserved the preview, including playback controls. All exports decoded to 119,400 mono samples at 24 kHz.
- The installer directory was still present immediately after the uninstaller exited with code 0. The log recorded a cleanup retry. A later check confirmed its removal along with the uninstall registration and shortcut. Seven hashes for the cache and original exports matched before upgrade, after upgrade, after use and after removal. The new exports also survived uninstall. The clone was stopped, original snapshots and 15 retained artifact hashes matched.
- Ruff, 22 offline and seven Qt/FFmpeg/Gradio tests passed again. Evidence is in `.tools/vm/stability-upgrade-20261219/evidence/`. This was automated VM acceptance testing. Listening tests on physical hardware and distribution conditions required separate verification. [Native component review](WINDOWS_NOTICES.md#comparison-with-the-2026-12-19-windows-candidate)

## 0.1.5 installer

- The unsigned `release/windows-x64-0.1.5/KokoroListeningStudio-Setup.exe` was 261,236,558 bytes. SHA-256 `edabedf803acf46718e61280673e1304533b73bac5e5c77ba885a0964472e5d6`. Ruff and 33 tests passed, including 22 offline, seven UI and four cached Kokoro/eSpeak tests.
- The 0.1.3 → 0.1.4 → 0.1.5 per-user upgrade test found 366 obsolete files after installing 0.1.4. The 0.1.5 installer removed all 366 and logged the count. Two exports in a Vietnamese path and four cache files retained their hashes across installs, runs and removal. Both 0.1.3 and 0.1.5 generated 24 kHz WAV with `HF_HUB_OFFLINE=1`.
- A fresh 0.1.5 install passed launch, offline synthesis and uninstall tests. A separate simulated-package test preserved modified files, unlisted files, data behind a junction and matching-hash files at a new destination without an existing upgrade registration.
- These initial tests ran under a regular user in a separate directory on the existing Windows host. Clean Windows testing followed.

### First use with an empty cache

- The test verified the handoff installer hash and used a separate per-user profile and Hugging Face cache. The app downloaded Kokoro-82M weights of about 327 MB and the Heart and Bella voices at revision `f3ff3571791e39611d31c381e3a41a3af07b4987`. First launch, download, synthesis and export to Vietnamese paths took 80.4 seconds. WAV was 24 kHz.
- After restarting with `HF_HUB_OFFLINE=1`, both voices worked from cache. Model, configuration, voice and output SHA-256 hashes matched after the run and removal. The uninstaller removed the directory, registration and shortcut. The setting restricted Hub access within the app process. [Hugging Face documentation](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables#hfhuboffline)
- The first-use profile ran on the existing Windows host. The next test disconnected the guest network.

### On a clean Windows VM

**0.1.5 result.** Per-user install and launch succeeded on Windows 11 Enterprise Evaluation x64 build `26300.9457`. With an empty cache, PyTorch stopped with `WinError 126` naming `shm.dll`. The PE imports of the verified installed DLLs showed `shm.dll` loading `torch_cpu.dll`, which imported `VCRUNTIME140_THREADS.dll`. Both the installer and clean guest lacked that DLL. Synthesis on this image required a compatible Visual C++ Runtime.

- The exact same installation was retested with Microsoft Redistributable x64 `14.52.37025.0` installed inside the VM. The Microsoft signature was valid and the Redistributable SHA-256 was `7aca0477c32519e54d888102ecf02495c8c05f83d61858a73bf75958ddc29835`. The retest started with an empty cache. [Microsoft Visual C++ Redistributable x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- The app fetched revision `f3ff3571791e39611d31c381e3a41a3af07b4987` with Heart and Bella, then generated about five seconds of audio. Both exported files decoded to 119,400 mono samples at 24 kHz. The native dialog saved to a Vietnamese path. Playback state advanced, held during pause, sought to two seconds and returned to zero on stop.
- The VM's NAT cable was disconnected and guest `Ethernet` reported `Disconnected`. The app took 17.7 seconds to launch and synthesize both voices from cache with `HF_HUB_OFFLINE` unset. Uninstall removed the app, registration and shortcut. All seven checksums for revision reference, configuration, model, voices and exports matched after offline use and uninstall.
- Evidence is in `.tools/vm/clean-015-evidence/`, including the initial failure, JSON report and both exports. The handoff installer and ZIP retained their hashes. [Retest with the x64 runtime prerequisite](#qa-installer-with-the-x64-runtime-check)

### QA installer with the x64 runtime check

Local CI built the unsigned 0.1.5 test installer on 2026-12-16 at `.tools/vm/runtime-candidate/KokoroListeningStudio-Setup.exe`. Its hash was `192426cc5f2b8f4e397e3cc45e8866f630f7e6299e2965a086c043284ab4f6c0`. Guest tests used a linked clone of `clean-windows-disk-boot`, running Windows 11 Enterprise Evaluation x64 build `26300.9457`.

- **Runtime missing.** As a regular user, `/VERYSILENT /SP- /NORESTART /LOG=…` exited with code 1. The log identified `C:\Windows\System32\VCRUNTIME140_THREADS.dll` and the x64 download link. No application directory, Start Menu shortcut or HKCU uninstall entry was created. Interactive Setup displayed instructions. Confirming the link opened the Microsoft URL, then Setup exited with code 1. [Microsoft Visual C++ v14 Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- **Runtime installed.** After installing the x64 Redistributable and confirming DLL version `14.52.37025.0`, silent Setup returned 0. The app registered per user and launched from Start Menu.
- **Run and removal.** The disconnected guest used the verified Heart and Bella cache. Synthesis, playback, pause, seek and stop passed. WAV and MP3 in a Vietnamese path decoded to 4.975 seconds of mono audio at 24 kHz. Uninstall removed the app, shortcut and registration and preserved all seven cache and export hashes. The empty-cache test used the 0.1.5 installer above.

Logs, screenshots and JSON results are in `.tools/vm/runtime-qa-driver/`. The 0.1.5 handoff hashes and the three workflows' contents were verified again against the handoff source package.

### QA installer with license notices

- Local CI built `.tools/vm/notices-candidate/KokoroListeningStudio-Setup.exe` with SHA-256 `4547773a9cafc7d332320233fe4dcc25cc98a0d067aeca0a8f3d99d94512ab87`. It was 261,276,912 bytes, 37,904 bytes larger than the runtime-check candidate, and remained at version 0.1.5. [Bundled notices](WINDOWS_NOTICES.md#notices-in-the-windows-build)
- On a Windows 11 x64 clone with runtime 14.52.37025.0, silent per-user install returned 0. All 19 installed `ThirdPartyNotices` files matched the portable SHA-256 values. The shortcut targeted the correct EXE and Desktop opened.
- Silent uninstall returned 0 and removed the application, notices, shortcut and HKCU uninstall entry. The report and two logs are in `.tools/vm/notices-qa-evidence/`. The clone was stopped and both original snapshot UUIDs matched.

### QA installer using the system CRT

- Local CI created `.tools/vm/system-crt-candidate/KokoroListeningStudio-Setup.exe`, 260,690,147 bytes with SHA-256 `4f3279bb03e4f308d8b7270dc0e2ff31375d5de2c09245310a8454f4c391c57e`. The portable retained 19 notice files and the NumPy wheel's renamed DLL. Standard CRT DLLs came from the operating system. [CRT records](WINDOWS_NOTICES.md#system-crt-candidate)
- On a clean linked clone, silent Setup returned 1 after 19.1 seconds. The log listed all seven missing DLLs and the Microsoft download link. The app directory, shortcut and HKCU uninstall entry were absent. [Microsoft Visual C++ v14 x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- A second clone with Microsoft Visual C++ v14 x64 `14.52.37025.0` passed a regular user's silent install and verified all 19 notice hashes. Offline synthesis loaded all seven standard CRT DLLs from `System32` and the renamed DLL from `numpy.libs`. Playback controls passed. Both exports decoded to 4.975 seconds of mono audio at 24 kHz.
- Uninstall returned 0, cleaned the application, shortcut and HKCU entry and preserved seven cache and export hashes. Installation, loaded module, log and audio evidence is in `.tools/vm/system-crt-evidence/`.
- An in-place upgrade from the exact 0.1.5 handoff removed the 12 matching old CRT copies and preserved the renamed NumPy DLL's hash. Uninstall after upgrade cleaned the app directory, shortcut and registration. Both clones were stopped and both original snapshot UUIDs matched.

### QA installer using MSVC NumPy and the system CRT

- Local CI on 2026-12-17 produced the portable package and `.tools/vm/numpy-system-crt-candidate/KokoroListeningStudio-Setup.exe`. The 0.1.5 installer was 260,571,665 bytes with SHA-256 `48933cbb5f79647e758530fa7d68cb81910deba0704a1f5f5754390cf08d286e`. Ruff, 22 offline and four Qt/FFmpeg tests passed. A separate build reused verified dependencies after the sandbox blocked PyTorch downloads. The pinned NumPy test wheel was the recorded dependency change.
- All 177 portable PE files were checked for regular and delay-load imports. The scan found no bundled standard CRT copies, renamed CRT DLLs or alias references. Two modified NumPy `.pyd` files and OpenBLAS matched the test wheel by SHA-256. The 37 bundled documents included 17 unchanged NumPy licenses and a wheel source and modification note. [Wheel records](WINDOWS_NOTICES.md#testing-an-msvc-numpy-wheel-with-system-crt)
- On the clean disconnected clone, regular-user silent Setup returned 1 in 12.6 seconds. The log listed seven missing DLLs and the Microsoft link. No app, shortcut or HKCU uninstall entry was created. The clone received Redistributable `14.52.37025.0` and confirmed both symbols NumPy required in `System32\msvcp140.dll`. [Microsoft Visual C++ v14 x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- Setup then returned 0. All 37 installed notices matched the portable build. Both the portable and installed apps used cached Heart and Bella with the NIC disconnected and `HF_HUB_OFFLINE` unset. The installed app launched from Start Menu. Both loaded seven system CRT DLLs and the bundled OpenBLAS, with no renamed NumPy CRT DLL loaded.
- Another window obscured the initial automated Save dialog. After foregrounding and maximizing the app, playback, pause, seek to two seconds, stop and WAV/MP3 export to a Vietnamese path passed. Both files decoded to 119,400 mono samples at 24 kHz, or 4.975 seconds. Uninstall returned 0 and removed the app, shortcut and registration. All seven data hashes matched.
- Upgrading the exact 0.1.5 handoff removed the 12 known CRT copies and one old NumPy DLL by matching paths and hashes. Two NumPy modules and OpenBLAS matched the candidate after upgrade. Uninstall cleaned the app, shortcut and registration and preserved the seven data hashes.
- The unsigned candidate's records are in `.tools/numpy-system-crt-qa/`, including build scripts, PE scan, dependency versions, logs and both exports. The clone was stopped and snapshot lists matched. These results used a preloaded cache and Redistributable `14.52.37025.0`. The default build and prior handoff artifacts were kept.

#### Visual C++ Runtime floor and first model download

- The exact installer with SHA-256 `48933cbb5f79647e758530fa7d68cb81910deba0704a1f5f5754390cf08d286e` was retested. Of 177 PE files, 161 imported CRT libraries. The scan identified 312 distinct symbols by DLL. `torch_cpu.dll` imported 11 symbols from `VCRUNTIME140_THREADS.dll`.
- Ten Microsoft-signed x64 Redistributable packages were extracted for a static PE check. Version `14.36.32532.0` lacked `VCRUNTIME140_THREADS.dll`. `14.38.33135.0` was the oldest tested sample with all seven DLLs and all required symbols. Tested samples from `14.40.33816.0` to `14.52.37025.0` also had them. [Microsoft archive downloads](https://learn.microsoft.com/en-us/cpp/windows/troubleshoot-vc-redistributable-installation-issues#download-old-versions-of-the-visual-c-redistributable-installer)
- Five native modules from `charset_normalizer`, `pydantic_core`, `regex` and PyYAML reported linker 14.52. Microsoft requires the Redistributable to be at least as recent as the newest toolset used. The release guidance used the latest Microsoft x64 v14 Redistributable from the 14.52 series or later. The lower observed symbol floor applies only to the tested packages. [Microsoft compatibility rules](https://learn.microsoft.com/en-us/cpp/porting/binary-compat-2015-2017) · [Microsoft x64 download](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- A VM clone with `14.36.32532.0` lacked the DLL in `System32`. Setup returned 1 before creating the application directory. Updating the clone to `14.38.33135.0` confirmed all 312 symbols via `LoadLibraryEx` and `GetProcAddress`. `14.44.35211.0` also passed on a separate clone. Microsoft introduced the C11 threads DLL in the Visual Studio 2022 17.8 series. [Microsoft C11 threads announcement](https://devblogs.microsoft.com/cppblog/c11-threads-in-visual-studio-2022-version-17-8-preview-2/)
- The first `14.44.35211.0` run hit a guest NAT DNS error. A separate clone with host DNS support reached Hugging Face via HTTPS with status 200. With `14.38.33135.0`, per-user Setup succeeded. Starting with an empty cache and no token, the app fetched 327,212,226-byte weights, configuration and Heart and Bella at `f3ff3571791e39611d31c381e3a41a3af07b4987`. Launch through first synthesis took 167.3 seconds. Playback controls and Vietnamese-path WAV/MP3 export passed, with both exports decoding to 119,400 mono samples at 24 kHz. [Tested Kokoro revision](https://huggingface.co/hexgrad/Kokoro-82M/tree/f3ff3571791e39611d31c381e3a41a3af07b4987)
- With NAT disconnected and `HF_HUB_OFFLINE` unset, Start Menu launch and cache reuse succeeded. Synthesis took 14 seconds. Seven cache and export hashes matched after offline use and uninstall. Reports and logs are in `.tools/numpy-system-crt-qa/runtime-floor-evidence/`. The clones were stopped. The installer, build configuration and original snapshots matched their records.

## 0.1.4 installer

- The unsigned `release/windows-x64-0.1.4/KokoroListeningStudio-Setup.exe` was 261,213,523 bytes, down 3,776,108 bytes (1.43%) from 0.1.3. The version and SHA-256 `4035d74475d134f870dd210b24e975ea6b4bc62f8a69f8a1714bc98f533dea16` were verified.
- The Windows PyInstaller recipe excluded Qt PDF, Qt Virtual Keyboard, pytest and related test modules and data. The portable inspection confirmed those exclusions and the presence of Kokoro, spaCy, PyTorch and PySide6 runtime modules. Ruff and 33 tests passed, including 22 offline, seven UI and four cached Kokoro/eSpeak tests.
- A per-user test install on the existing host had 9,118 files matching the portable build by SHA-256, 366 fewer files and 8,189,626 fewer extracted bytes. Eight sampled audio binaries retained their hashes. The report is in `release/windows-x64-0.1.4/package-comparison.json`.
- Vietnamese speaker names, offline Kokoro WAV at 24 kHz, playback after seeking to three seconds, pause and stop passed. The Unicode-path WAV and MP3 matched the session data and bundled FFmpeg decoded the MP3. Exit cleaned the temporary session and uninstall preserved both exports.
- Upgrading from 0.1.3 preserved WAV, MP3 and Kokoro cache hashes and used the cache for offline synthesis. The directory still contained 366 obsolete files.

## 0.1.3 installer

- The unsigned `release/windows-x64-0.1.3/KokoroListeningStudio-Setup.exe` was 264,989,631 bytes. SHA-256 `e852dc843c532bd43d33c0f951458ea3490319f4f44b1726e528225c8de9fd2d` matched `SHA256.txt`, and the installer version was verified.
- Retesting 0.1.2 reproduced overwriting a WAV when automation sent Save without confirmation. In 0.1.3, Desktop displayed its own Windows overwrite confirmation, defaulting to No. A file created during export was preserved and the app requested another name.
- With offline Kokoro and Vietnamese WAV/MP3 paths, existing hashes held while the confirmation was open and after choosing **No**. Choosing **Yes** produced the session audio hash. Saving to a new WAV path skipped the prompt. Exit cleaned temporary audio and uninstall removed the registration and Start Menu shortcut while preserving exports.
- Ruff and 33 tests passed, including 22 offline, seven Qt/FFmpeg/Gradio and four Kokoro/eSpeak tests in a short-path environment. Two of the latter used real synthesis and two simulated failures. The host had eight CPU threads, 15.7 GiB RAM with 7.6 GiB available and 103.3 GiB free on C. The build reused Python, Inno Setup and prepared caches.

### In-place upgrade from 0.1.2

- Both installer versions and hashes were verified. On the same host, a per-user 0.1.2 install exported a 24 kHz WAV and MP3 to a Vietnamese path. After exit, 0.1.3 installed into the same directory. The uninstall entry reported 0.1.3 and the shortcut targeted the installed EXE.
- Both versions synthesized 24 kHz Kokoro WAV with `HF_HUB_OFFLINE=1` and the same cache. The exports and four cache files (model, voice, configuration, revision reference) retained their hashes after upgrade, use and uninstall. Exit and uninstall cleaned the session, installation, registration and shortcut.

## 0.1.2 installer

- The unsigned `release/windows-x64-0.1.2/KokoroListeningStudio-Setup.exe` was 264,979,316 bytes. SHA-256 `8b54be0e41aff4b9e5f2aaffb868da575238b90c72d9d8824aae7376b9cbe9e5`. Dependency versions were recorded beside the installer.
- The per-user install registered the expected version and shortcut. In offline Hub mode, the app reported the missing Bella voice in Vietnamese and preserved the previous WAV byte for byte. Switching to cached voices allowed retry in the same process, creating about 75 seconds of audio at the default Desktop speed.
- A Unicode-path export replaced the target with matching WAV content. Exit cleaned temporary audio and uninstall removed the app, registration and shortcut. Native dialog automation left overwrite confirmation unverified, so the notes called for a manual check. Qt ordinarily prompts before replacing a file. [QFileDialog](https://doc.qt.io/qt-6/qfiledialog.html#Option-enum)
- All 31 tests passed, comprising 21 offline, three Qt, three Gradio and four Kokoro/eSpeak. A simulated 60-turn dialogue of roughly 20 minutes reduced peak Python allocations from 221.1 MiB to 4.2 MiB. Both simulated WAV hashes matched. The fake engine isolated WAV assembly and writing from model memory.

## 0.1.1 installer

- The unsigned `release/windows-x64-0.1.1/KokoroListeningStudio-Setup.exe` was 264,985,224 bytes. SHA-256 `7cf4f7ffecca997d4da1cd8bf9e63ca31b7a999b6302b141c1bde0692e7953ea`. Dependency versions were recorded beside it.
- Fixed keyboard seeking updating the slider without moving playback. Arrows seek one second and Page Up or Page Down seek five seconds. The regression test verified the actual player position.
- On physical Windows hardware, the package synthesized one-, three- and four-speaker dialogues offline, resumed from three seconds, paused, stopped at the start and exported 24 kHz WAV and MP3 to a Unicode path. Cancelling Save preserved existing output. Exit cleaned temp files. Uninstall removed the app, registration and shortcut and preserved both exports.
- Source tests verified replacement on overwrite and preservation after interrupted copying. The native 0.1.0 portable confirmation test passed. The 0.1.1 native confirmation needed a manual check because dialog automation could not verify it.
- Source verification passed 20 offline, three Qt, three Gradio and two Kokoro/eSpeak tests in a short-path venv.

## 0.1.0 installer

- The unsigned `release/windows-x64-0.1.0/KokoroListeningStudio-Setup.exe` was 264,989,190 bytes. SHA-256 `c3a811f65526ed9dd6c99ce1a18a807709f4fbec8f6c2349f5bbf33fbb13896e` and `validated-environment.txt` were stored alongside it. The original snapshot installer was verified separately.
- Built on 2026-12-16 with Python 3.11.18 x64, PyTorch 2.15.0+cpu, PyInstaller 6.22.3 and Inno Setup 6.7.4. The Inno Setup compiler came from the publisher, was signature-verified and ran in portable mode. [Inno Setup downloads](https://jrsoftware.org/inno-setup/downloads#innosetup6)
- The build used `-BuildRoot` with a short temporary path and `-ReleaseRoot release\windows-x64-0.1.0` for a separate acceptance directory. [Build commands](../BUILD_DESKTOP.md)

## Results on the Windows test host

The host ran Windows x64 build 26300. A regular user installed into a temporary directory with a separate shortcut group. The app used a fresh cache and system PATH.

| Step | Result |
| --- | --- |
| Build environment checks | `pip check`, Ruff lint and format, checkpoint validation, 20 offline tests and two Qt/FFmpeg tests passed. Two real offline Kokoro/eSpeak tests covered US and UK English. |
| Install and launch | The app registered version 0.1.0 per user. The Start Menu shortcut targeted the correct EXE and Desktop opened. |
| Model download and offline reuse | The empty-cache run downloaded weights and two default voices and synthesized around five seconds of two-speaker audio. The repeat with `HF_HUB_OFFLINE=1` passed. |
| Export | The Windows save dialog exported 24 kHz WAV and MP3 to a Vietnamese path. Bundled FFmpeg decoded the MP3. |
| Exit and uninstall | Exit cleaned temporary audio. The uninstaller removed the app, shortcut and uninstall entry. Both exports remained readable. |
| Reinstall | The same version reinstalled, recreated the shortcut, synthesized offline and uninstalled. |

## Pre-release acceptance

Repeat the [packaged build checklist](../BUILD_DESKTOP.md#packaged-build-acceptance) on clean x64 Windows. Listen on target hardware and check playback, pause, seek, overwrite confirmation and cancellation. Test one, three and four speakers and an actual network disconnect as well as Hub offline mode. Follow the [release guide](RELEASING.md) for signing and distribution.

The original host had an Intel i7-1185G7, 15.7 GiB RAM, firmware virtualization enabled and Windows Home Single Language. Windows Sandbox is available on editions including Pro, Enterprise and Education. Initial installer tests used the physical machine. [Microsoft Learn](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-overview)

The VM plan used VirtualBox Base Package and official 90-day Windows 11 Enterprise Evaluation x64. The host had eight CPU threads, about 8.6 GiB available RAM and about 130 GiB free on D. The guest plan used four vCPUs, 6 GiB RAM and an 80 GiB dynamic disk. [VirtualBox Base Package license](https://docs.oracle.com/en/virtualization/virtualbox/7.2/licensing/licensing-licensing-info.html) · [Windows 11 Enterprise Evaluation](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise)

For clean-VM testing, record Windows version and installer hash, run the download using guest networking, close the app and hash the cache and exports. Disconnect the NIC, restart and synthesize from cache. Uninstall, check the same hashes and inspect the app directory, registration and shortcut.

- VirtualBox Base Package 7.2.24 in `.tools/vm/` matched Oracle's SHA-256 `689ce8e01977ebbc083ff2b7ba330f827d96e4a2d571738ef7882edf2a454bb5` and had a valid Oracle America, Inc. signature. The owner approved UAC to install the core package. The `VBoxSup` driver worked and an empty EFI VM booted. [VirtualBox 7.2.24](https://download.virtualbox.org/virtualbox/7.2.24/) · [Oracle installation guide](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/installation.html)
- `KLS-Windows11-QA-015` used four vCPUs, 6 GiB RAM, TPM 2.0 and an 80 GiB dynamic VDI. Files reside in Git-ignored `.tools/vm/`. Use `$env:VBOX_USER_HOME = (Resolve-Path '.tools/vm/registry').Path` at the repo root in the VM management shell. NAT controls guest connection. The read-only `KokoroQAInput` share held the installer and scripts.
- The Windows 11 Enterprise Evaluation x64 ISO at index 1 included version `10.0.26300.9457`. It was 8,225,329,152 bytes with local SHA-256 `bc3f24086ebadc94489066b5ad78089e2cf5c3491e90e790bb81a2b199c10e38`. [Windows Evaluation x64](https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise)
- `EnterpriseEval` build `26300.9457` booted to Desktop. Guest Additions 7.2.24 worked after a reboot. The guest read the scripts and verified the installer hash before Kokoro installation. Snapshot `clean-windows-before-kokoro` included the ISO. `clean-windows-disk-boot` used an empty optical drive and booted from VDI, providing the clean test baseline.
- The [0.1.5 clean-Windows evidence procedure](../BUILD_DESKTOP.md#collect-evidence-for-the-015-installer-on-clean-windows) records four JSON reports. A tooling test reused the exact installer and copies of the verified cache and exports. It rejected an incorrect installer hash, detected a same-size modified WAV and a missing MP3, then verified all seven hashes after restoration.
