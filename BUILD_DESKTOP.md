# Build and verify Windows x64

Start from a checkout or extracted source archive containing `pyproject.toml`. Use Windows x64 and Python 3.11 x64. You need internet access to install dependencies and disk space for the build environment and portable package. Use a short checkout path if native libraries exceed Windows path limits.

```powershell
py -3.11 scripts/ci.py build
```

Use `python` in place of `py -3.11` if Python 3.11 x64 is already on PATH. This is also the entry point for the **Windows portable QA** workflow. It calls the [PowerShell recipe](packaging/build_windows.ps1), installs ONNX Runtime CPU and the dependencies constrained by `requirements-lock-windows.txt`, runs offline and Qt/FFmpeg tests, and creates the portable package with PyInstaller. `validated-environment.txt` records the installed dependencies.

Local CI puts the venv and temporary build files under `%TEMP%\kokoro-ci-<checkout-id>\windows\` to keep paths short. Use `--build-root` to select another writable directory. `--portable-only` makes the default mode explicit. To reproduce the historical QA installer with an authorized compiler, pass `--inno-setup-compiler "C:\path\ISCC.exe"` and put the result in a separate directory with `--release-root release\windows-x64-qa`.

If you have the English spaCy model wheel locally, pass `--model-wheel <wheel-path>`. CI verifies the filename and SHA-256 from `requirements-model-en.txt` before installation. Use `PIP_NO_INDEX=1` and `PIP_FIND_LINKS` with a directory that contains wheels for the remaining dependencies.

| Default output | Purpose |
| --- | --- |
| `dist\KokoroListeningStudio\` under the build root | Portable app with the EXE and libraries. Copy the entire folder to test it on another machine. |
| `dist\KokoroListeningStudio\ThirdPartyNotices\` | Reviewed licenses and attributions. The installer copies this folder beside the EXE. |
| `release\windows-x64\KokoroListeningStudio-Setup.exe` | Inno Setup installer. A successful installer build replaces the file with the same name. |
| `release\windows-x64\SHA256.txt` and `release\windows-x64\validated-environment.txt` | Checksum and dependency record for the new installer. |

When invoking `packaging/build_windows.ps1` directly with a compiler, the internal installer build defaults to `release\` if no output directory is specified. The manually triggered **Windows portable QA** workflow produces a test artifact. [Run CI locally](docs/DEVELOPMENT.md#run-ci-locally)

See [Windows x64 acceptance](docs/WINDOWS_ACCEPTANCE.md) for the exact installers tested and outstanding clean-machine checks.

## Build the per-user Windows setup

Download the NSIS 3.13 portable compiler and verify SHA-256 `ba63dffc4410ee89193e1cb5a41989991bd77c61068da17e3156d136b7b0b3d8` before extracting it. Build the portable directory first. Pass the compiler, the directory containing the portable EXE, and a fresh output directory to the setup script. It emits `DialogueListeningStudio-Windows-x64-Setup.exe` and its SHA-256. [NSIS 3.13 portable compiler](https://sourceforge.net/projects/nsis/files/NSIS%203/3.13/nsis-3.13.zip/download) · [NSIS and zlib license terms](https://nsis.sourceforge.io/License)

```powershell
py -3.11 scripts/build_windows_setup.py $makensis $portableDirectory release/windows-setup
```

Setup installs for the current Windows user, creates a Start Menu shortcut and checks the system Visual C++ runtime. Each preview version has a separate app directory. Uninstall removes the packaged files and shortcut. Saved projects, exported audio, and model caches are stored separately. Windows recognizes `/S` for unattended testing.

Use 7-Zip to verify the built Setup against the portable ZIP and the pinned NSIS archive. The check validates the two package hashes, each app file, the three embedded NSIS resources, and the Windows product name and version. Keep its report, the NSIS `COPYING` notice, and the upstream source reference with the installer. Run installation and uninstall acceptance in a Windows QA account. [7-Zip archive support](https://www.7-zip.org/) · [NSIS 3.13 source](https://sourceforge.net/projects/nsis/files/NSIS%203/3.13/nsis-3.13-src.tar.bz2/download)

```powershell
py -3.11 scripts/verify_windows_setup.py $setup $setupSha256 $portableZip $portableSha256 $nsisZip $sevenZip $newReport
```

## Bundled license notices

The build copies reviewed licenses and records to `ThirdPartyNotices`. For Qt 6.12.1 it checks SHA-256 for the exact DLL and binding set listed in `Qt/PROVENANCE.json`. The portable app uses Qt's Windows Media Foundation backend for WAV playback. MP3 export needs FFmpeg with `libmp3lame` on PATH. The recipe checks that the Windows backend is present and excludes the unused media libraries. When updating Windows wheels, verify their binaries, sources, and notices again. [Windows notices](docs/WINDOWS_NOTICES.md)

The recipe uses a NumPy 2.4.6 Windows x64 wheel with a pinned SHA-256. It changes the Visual C++ library references in two NumPy files to the system DLL name and removes the private DLL. OpenBLAS and the licenses are preserved. `ThirdPartyNotices/NumPy/BUILD-INFO.json` records the verified files. [NumPy provenance](packaging/windows-notices/NumPy/SOURCES.md)

### Build eSpeak NG from source for distribution

Obtain the eSpeak NG 1.52.0 source archive and reviewed toolchain. The accepted build used CMake 3.31.8, Ninja 1.13.2, and MSYS2 UCRT64 GCC/G++ 16.2.0-7. Replace the sample paths with the tool locations on your machine and use a fresh output directory. The script verifies the source tarball and builds offline. [eSpeak NG 1.52.0 archive](https://codeload.github.com/espeak-ng/espeak-ng/tar.gz/refs/tags/1.52.0) · [Statically linked library sources](packaging/windows-notices/eSpeak-NG/MinGW/SOURCES.md)

```powershell
py -3.11 scripts/build_espeak_windows.py .\espeak-ng-1.52.0.tar.gz .\.build\espeak-qa --cmake C:\tools\cmake\bin\cmake.exe --ninja C:\tools\ninja.exe --gcc C:\msys64\ucrt64\bin\gcc.exe --gxx C:\msys64\ucrt64\bin\g++.exe
py -3.11 scripts/ci.py build --portable-only --espeak-payload .\.build\espeak-qa\payload
```

PyInstaller takes the DLL and phoneme data from the payload after verifying SHA-256. The build preserves source order for rule groups with the same name so dictionary output does not depend on memory addresses. The portable package includes provenance at `ThirdPartyNotices/eSpeak-NG/BUILD-INFO.json`. Keep the build log and source inputs with the distribution records.

If the build used `--build-root .\.build\windows-signing`, run the following command to produce the signing ZIP, inventory, and SHA-256. Regenerate the inventory from the exact ZIP that SignPath returns because signing changes the EXE's SHA-256. [Signing configuration](docs/SIGNING_WINDOWS.md)

```powershell
py -3.11 scripts/ci.py windows-signing-input .\.build\windows-signing\dist\KokoroListeningStudio --release-root .\release\signing-input
```

```powershell
$sha = (Get-FileHash .\KokoroListeningStudio-portable.zip -Algorithm SHA256).Hash
py -3.11 scripts/inventory_windows.py .\KokoroListeningStudio-portable.zip $sha .\KokoroListeningStudio-inventory.json
```

## Visual C++ Runtime on the target machine

Native libraries require the Microsoft Visual C++ v14 Redistributable x64. The Windows recipe reads the shared DLL list from `packaging/windows-system-crt.txt`. PyInstaller excludes those DLLs from the portable package, and Setup checks for each file in the 64-bit system directory. If the runtime is missing, Setup stops and offers to open Microsoft's download page. Windows may require administrator approval to install the shared runtime. Dialogue Listening Studio installs for the current user. [Microsoft Visual C++ v14 Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)

For unattended installation, use `/VERYSILENT /SP- /NORESTART /LOG="C:\path\kokoro-install.log"`. If the runtime is missing, Setup exits with code 1 and logs each missing DLL name and Microsoft's download link. Install the x64 runtime before retrying. [Inno Setup command-line parameters](https://jrsoftware.org/inno-setup/documentation/topic_setupcmdline.htm)

## Packaged build acceptance

- Install under a standard Windows account on a clean machine. Open the app from the Start menu and check that the desktop interface opens.
- Verify each installed file in `ThirdPartyNotices` against the portable package from the same build. After uninstalling, confirm that the notices and application folders have been removed.
- Generate an unlabeled passage with one speaker and dialogues with two, three, and four speakers. Listen for US and UK pronunciation, turn order, pauses, and uncommon words. Compare first use online with a later offline run using a populated cache.
- Play, pause, stop, seek, and regenerate. Try invalid input, a failed voice download, and closing during an active task. Verify the message and that the interface recovers.
- Save WAV and MP3 to a Unicode path. When a file exists, decline the overwrite once and verify its hash. Then confirm replacement and check the new contents. Cancel a save dialog, play the result in an external player, and check the exported files after exit.
- After saving, generate a new exercise and then try empty input. Verify that the latest successful preview plays and survives the input error. Verify both exported file checksums after exit.
- To test an in-place upgrade, install the previous version with a test account and export WAV and MP3. Record their SHA-256 hashes. Close the app and run the new installer under the same account, using the same installation directory. Check the installed app version, launch from Start, generate offline using the existing cache, and verify the exported file hashes.
- Since 0.1.5, upgrade cleanup uses a list of file paths and SHA-256 hashes. The list includes leftovers from 0.1.3 and 0.1.5 copies of canonical CRT DLLs. The build excludes files reinstated in the new package from cleanup. When upgrading the registered installation path, Setup handles matching files after installing. Modified files and links are preserved.
- Exit normally and verify temporary audio cleanup. Uninstall and reinstall. If a check fails, record the Windows version and relevant entries from `%LOCALAPPDATA%\KokoroListeningStudio\logs\`.

The bundle includes the Python runtime and native libraries used by the cross-platform source. In the current Windows editor, use **Voices** → **Download voice files** to obtain the shared Qwen3-TTS model and speech.cpp runtime. Both stay outside the installed program directory. Review the [release size checks](docs/RELEASING.md#repository-and-release-file-sizes) and [signing policy](docs/SIGNING_WINDOWS.md) before publishing a binary.

### Verify the portable bundle offline

Use the exact extracted release ZIP, a cache containing the pinned model, vocabulary, Heart and George voices, and a local FFmpeg installation on `PATH`. Choose a new evidence folder. The verification command uses a separate project database and performs local synthesis, playback and seek, WAV and MP3 export, project reopening and project deletion. It checks that deletion reclaims database space and preserves both exports. Keep `bundle-acceptance.json` with the SHA-256 of the tested ZIP.

For the current Windows expressive editor, set `DLS_EXPRESSIVE_RUNTIME_ZIP` and `DLS_EXPRESSIVE_MODEL` to the approved local ZIP and GGUF before running the same command. This exercises the expressive-only window offline with its four starter profiles. The Kokoro cache described above is for the standard-voice verification path.

```powershell
$env:HF_HUB_CACHE = $verifiedModelCache
$arguments = @('--verify-bundle', ('"{0}"' -f $newEvidenceDirectory))
$check = Start-Process -FilePath $portableExe -ArgumentList $arguments -Wait -PassThru
if ($check.ExitCode -ne 0) { throw "Bundle verification exited with $($check.ExitCode)." }
```

### Collect evidence for the 0.1.5 installer on clean Windows

Use the original 0.1.5 installer to record first-use behavior. In the clean Windows VM that was tested, PyTorch required `VCRUNTIME140_THREADS.dll` from the Visual C++ v14 Redistributable x64. Record the Windows and redistributable versions when retrying after installing the runtime. [Clean Windows VM results](docs/WINDOWS_ACCEPTANCE.md#on-a-clean-windows-vm)

Use a standard Windows account on the test system. Copy the 0.1.5 installer and [evidence script](scripts/windows_acceptance.ps1) to the same folder. Run the commands in one Windows PowerShell session. If the default policy blocks the script, review it and start a separate session with `powershell.exe -NoProfile -ExecutionPolicy Bypass`. The option applies to that session only.

1. Verify SHA-256 and create an empty test cache before installing. Use a fresh evidence directory for each run.

   ```powershell
   $evidence = Join-Path $env:TEMP ('KLS-QA-015-' + [guid]::NewGuid().ToString('N'))
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -InstallerPath .\KokoroListeningStudio-Setup.exe
   $env:HF_HUB_CACHE = Join-Path $evidence 'hub'
   $env:HF_HUB_DISABLE_IMPLICIT_TOKEN = '1'
   Remove-Item Env:\HF_HUB_OFFLINE -ErrorAction SilentlyContinue
   ```

2. Install for the current user and verify the Start menu shortcut. Launch the installed EXE from the same PowerShell session so it uses the test cache. For the default installation, run `& "$env:LOCALAPPDATA\Programs\KokoroListeningStudio\KokoroListeningStudio.exe"`. Generate a dialogue with Heart and Bella. Save both exports in a Unicode directory outside the installation. Close the app and record the online checkpoint.

   ```powershell
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -WavPath 'C:\Listening – QA\Sample.wav' -Mp3Path 'C:\Listening – QA\Sample.mp3'
   ```

   Replace the sample paths with the files you saved. The online checkpoint records hashes for the revision reference, configuration, model, two voices, and both exports.

3. Disconnect the VM's network adapter. Launch the same EXE from that PowerShell session and generate audio with both voices. Keep both online exports for comparison. Close the app and run the offline comparison. Uninstall the app for the current user and run the final comparison.

   ```powershell
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -After Offline
   # Uninstall the application before running the next command.
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -After Uninstalled
   ```

Keep `preflight.json`, `online.json`, `offline.json`, and `uninstalled.json` in the evidence directory. The script fails if a file is missing or a hash changes. Record playback results, the network disconnection time, and the state of the shortcut, installation folder, and uninstall entry separately. Review the JSON reports before sharing because they contain local paths.
