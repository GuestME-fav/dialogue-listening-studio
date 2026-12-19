# Technical audit

## Scope and baseline

The audit covered the two Python entry points, Kokoro/Misaki synthesis, the parser, audio export and cleanup, the four original test files, dependency manifests, PyInstaller, Inno Setup, and the Windows workflow. The original archive contained a virtual environment, backups, and build outputs. The bundled installer's SHA-256 matched its accompanying report. That comparison established file integrity against the report. Installer behavior required separate testing. The working copy lacked Git metadata.

| Severity | Original finding | Change or verification |
| --- | --- | --- |
| High | Direct desktop export with `shutil.copyfile` could damage the destination after a partial copy. Appending an extension after the save dialog could change the destination after overwrite confirmation. | Write a temporary file in the destination directory and replace the target atomically. Set the default extension in the dialog. |
| High | A locked file could prevent session cleanup, leaving the session marked open after the lock was released. Failure to clean up an old session could prevent a new one from starting. | Release the lock once, clean up old sessions where possible, and retry on the next launch. |
| High | Kokoro could skip out-of-vocabulary words when eSpeak fallback failed. The US and UK pipelines also loaded separate CPU models. | Initialize and verify the fallback, share the CPU model, and test pronunciation with real assets. |
| Medium | Desktop and Gradio used different rules for the same task. Desktop detected single-speaker labels by prefix, which differed from the parser. | Share the generation service and speaker-label rules. Retain Desktop support for unlabeled prose. |
| Medium | FFmpeg had no timeout. Desktop progress could keep running after a failure. | Set a conversion timeout and reset progress on failure. |
| Medium | Packaging ran only part of the tests. A copied `.venv` could not start. The freeze included Gradio and the build ignored it. | Install from project metadata, test by layer, apply Windows constraints during the build, and record the actual environment afterward. |
| Medium | Gradio tests demanded exactly 6.31.0 while the snapshot used 6.32.0. Default tests still depended on a model or network. | Test the Gradio event contract. Run offline tests by default and opt into Gradio, Qt, and real Kokoro test groups. |
| Medium | Startup logs depended on `LOCALAPPDATA` or the home directory. Packaging targeted Windows x64. | Separate paths and runtime helpers from the interface. Keep Windows as the first release target. |
| Low | The README prioritized Gradio and described an outdated packaging state. The source archive included builds, caches, and backups. | Orient the documentation around Desktop. Exclude build outputs, virtual environments, and backups from subsequent Git imports. |

## Verification required at release milestones

- On clean Windows x64, rebuild, install, launch, preview audio, export to a Unicode path, and uninstall. The original installer checksum verifies that historical file.
- Test multiple US and UK voices, long scripts, and offline use after populating the cache. Measure time and memory before choosing limits or designing streaming.
- Verify arm64 wheels and native binaries on an Apple silicon Mac before finalizing macOS packaging. Follow the [platform acceptance criteria](DEVELOPMENT.md#macos-apple-silicon).
- Confirm project and dependency licensing with the owner before public distribution. [Release guide](RELEASING.md)

## Verification after the initial cleanup

On Windows x64, 20 offline tests, 5 Qt/FFmpeg and Gradio tests, and 2 real Kokoro/eSpeak integration tests passed. The integration tests passed again with Hugging Face in offline mode. The build produced a Python wheel and a Windows portable package. With both voices cached, the portable app generated approximately five seconds of WAV audio from the default dialogue while offline. [Technical history](HISTORY.md)
