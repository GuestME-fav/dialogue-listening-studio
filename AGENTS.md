# Repository instructions

## Read before making changes

1. Read the first six lines of [CHECKPOINT.md](CHECKPOINT.md) for the current task and test status. Consult the [technical history](docs/HISTORY.md) when tracing a result or decision.
2. Read the relevant sections of the [development guide](docs/DEVELOPMENT.md). For TTS runtime changes, read the audio contract and integration test instructions. For builds, read [BUILD_DESKTOP.md](BUILD_DESKTOP.md). For releases, read the [release guide](docs/RELEASING.md).
3. Check Git status when available and read the affected files. Preserve the user's existing work.

## Goals and checkpoints

- Before starting a workstream with its own deliverable, create a Goal if the session provides a Goal tool. Include the deliverable, verifiable acceptance criteria, required reading, and scope. If the tool supports one active Goal, complete that workstream before creating the next Goal. When the tool is unavailable, record the same details on the Goal line of the checkpoint and continue.
- An export fix Goal could read “Fix WAV and MP3 exports on Windows. Read docs/DEVELOPMENT.md and BUILD_DESKTOP.md. Verify Unicode paths, preservation of an existing file if copying fails, and successful offline and Qt/FFmpeg tests.”
- After each workstream, update the first six lines of `CHECKPOINT.md` in the following order. Include the test commands or counts and any remaining verification. Update `docs/HISTORY.md` when a finding, failure, or decision matters to future work.
  1. `# Checkpoint`
  2. `Completed · …`
  3. `Results · …`
  4. `Next · …`
  5. `Goal · …`
  6. `History · …`
- Complete a Goal after meeting the acceptance criteria and recording the evidence. Record blockers and continue independent work.

## Working permissions

- Use local execution and components that require no payment. Keep installers, release archives, caches, and test data outside Git. See the [release guide](docs/RELEASING.md#repository-and-release-file-sizes) before preparing uploads.
- Within the assigned scope, read and edit project files, add necessary regression tests, run lint and tests, and retry recoverable failures. Install declared dependencies in a local environment, download necessary test assets, and build inside the project or temporary storage as session permissions allow. Handle routine, reversible implementation decisions independently.
- Request permission before expanding scope significantly, writing or installing at system level, deleting user data or durable artifacts, rewriting Git history, publishing source, sending external content, or choosing a license on behalf of the owner. When the sandbox requires permission, describe the specific action and impact, then continue independent work.
- Report assumptions that affect behavior or verification. Cite the affected files and lines when reporting defects.

## Editing and verification

- Keep Desktop and Gradio on the shared audio generation service. Follow the `core`, `runtime`, and `ui` boundaries in the development guide.
- Route desktop speech engine selection through `runtime/rendering.py`. Keep optional model weights and runtimes outside base installers. Document each engine's local processing, downloads, license, and native acceptance. See the [speech engine boundaries](docs/DEVELOPMENT.md#speech-engine-boundaries) and [release size checks](docs/RELEASING.md#repository-and-release-file-sizes).
- Follow the [usability rules](docs/DEVELOPMENT.md#design-for-first-time-users) for frontend and backend changes. Verify the task from a first-time user's entry point, including the feedback and recovery path.
- Use comments to explain decisions, platform constraints, and invariants next to the code they affect. Add docstrings for APIs whose inputs, side effects, or errors need explanation. See the [comment and review guidelines](docs/DEVELOPMENT.md#comments-and-review).
- Run `python scripts/ci.py verify` against the version being committed or pushed. Run it again when the changes under review move to a different version. Keep the console results and the interface JUnit report with the QA evidence. Use the same checks when handing off changes locally.
- Check the current GitHub Actions documentation and the referenced action inputs for workflow edits. Run the affected build, integration, or release acceptance tests on the appropriate platform. Record any native-platform verification that remains pending. Distinguish tests that use real assets from tests that use fakes.
