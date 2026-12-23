# Developing Dialogue Listening Studio

## Architecture

```mermaid
flowchart TD
    Qt[Qt desktop] --> Core[Audio generation service]
    Web[Local Gradio] --> Core
    Qt --> Runtime[Speech engines, FFmpeg, session storage]
    Web --> Runtime
    Runtime --> Core
    Windows[PyInstaller] --> Qt
```

| Location | Responsibility |
| --- | --- |
| `desktop.py`, `app.py` | Entry points for running from source. |
| `src/kokoro_studio/core/` | Parser, voice catalog, generation service, and WAV assembly and writing. The service takes a synthesis function so it can be tested offline. |
| `src/kokoro_studio/runtime/` | Speech engine adapters, download and cache policies, local projects, FFmpeg, platform paths, and audio sessions. |
| `src/kokoro_studio/ui/` | Qt interface and worker lifecycle, plus the optional Gradio interface. Desktop uses Qt Essentials and Addons for Widgets and Multimedia. |
| `packaging/`, `.github/workflows/` | Build recipes and automated checks. |
| `pyproject.toml` | Project metadata, dependencies, and Ruff and pytest configuration. |

`core` uses the standard library and NumPy. `runtime` and `ui` call into `core`. The generation service writes 24 kHz mono 16-bit PCM WAVs to the session directory with `wave`. Some tests verify the output using SoundFile. The engine receives a speech speed between 0.7 and 1.2. The service inserts pauses of 0 to 3 seconds while joining clips. With one desktop speaker, input can be plain text. When a label matches that speaker, the parser treats the whole input as dialogue. Gradio requires speaker labels. Names are case-sensitive.

US and UK voices share one ONNX Runtime CPU session. Misaki and eSpeak convert text to phonemes. The runtime splits the phonemes into segments of no more than 510 symbols and synthesizes each segment with the selected voice vector. Model and voice files have pinned revisions and SHA-256 hashes. A populated cache supports offline use. [Data flow](PRIVACY.md)

The display name comes from `src/kokoro_studio/branding.py`. Qt, Gradio, and packaged builds use the same DLS logo. Regenerate the PNG, ICO, and ICNS with `python scripts/generate_studio_icons.py` in an environment with Pillow.

Desktop Help uses the same Markdown and license files in the checkout, Python wheel, and standalone app. Add each new Help document to `DOCUMENTS` in `ui/desktop_text.py` and the wheel data list in `pyproject.toml`. PyInstaller uses `DOCUMENTS` directly. The Qt tests cover local display and missing files. The packaged acceptance report records the number of Help documents opened.

Projects keeps the existing Qt tree items across refreshes. Update the displayed metadata for a changed project and remove only the affected row after deletion. The Qt test also checks selection when a saved project moves to a new sort position. [Native Windows project-list QA](WINDOWS_ACCEPTANCE.md#024-project-list-accessibility-qa)

For multi-turn scripts, the app writes each turn to a temporary WAV and publishes the file after the final turn. If a turn fails, the partially written file is cleaned up and the previous preview remains playable. When generation succeeds, Desktop replaces the preview and removes the previous temporary WAV and MP3. If Qt still holds a file open, the app tries again on exit. Gradio passes the PCM WAV directly to its local player as file data, bypassing codec probing. MP3 encoding runs on demand. Exports are written through a temporary file in the destination directory. Qt uses one background worker per task and updates widgets through signals.

Desktop passes speaker pitch to the shared generation service by speaker name. Different speakers can use the same model voice at different pitches. Zero passes the clips through unchanged. For a nonzero semitone setting, the NumPy transform changes pitch while preserving the PCM sample count for each turn. The dialogue pause and duration accounting use the same frame counts as the unshifted generation. A 0.2.0 project inherits its original shared pitch in each saved speaker row when opened.

Explicit inline pause cues insert silence after the voice and pitch transforms. The service validates cues before synthesis and retains the surrounding speaker and turn count. Optional speaker leveling calibrates one gain per speaker from that speaker's first audible turn. It limits gain and output peaks while preserving the difference between louder and quieter lines. Older projects open with speaker leveling disabled and keep their existing settings format when saved with leveling disabled.

Desktop stores each project draft and latest WAV in the user data SQLite database. A successful generation commits the new draft and WAV together. A revision check prevents an older editor from overwriting or deleting a changed project. Opening a saved project streams its WAV into the current audio session for playback and export. Deleting a project reclaims database pages. External exports and the model cache have separate lifetimes. [Project workflow](USER_GUIDE.md#manage-projects-and-space)

### Evaluate expressive speech

Keep speaker identity, default delivery, and line-level cues as separate data. A character can retain the same voice across a scene while an inline cue changes the delivery of one line. Preserve Kokoro as the local baseline and represent added model support explicitly in the editor. Keep pauses deterministic in the shared audio service. [Speaker profiles and audio tags in Google AI Studio](https://deepmind.google/models/gemini-audio/speech-generation/)

Evaluate audible events such as laughter separately from speaking styles such as anger. Chatterbox Nano and Turbo document vocal events, and their implementation ignores the exaggeration control in those models. Nano's published code also constrains NumPy below 2 on Python 3.11. Evaluate it in a separate environment before adding an option to the app. Qwen3-TTS 1.7B CustomVoice documents instruction-based style control and is a separate candidate for speaking style. [Chatterbox implementation](https://github.com/resemble-ai/chatterbox/blob/master/src/chatterbox/tts_turbo.py) · [Chatterbox dependency constraints](https://github.com/resemble-ai/chatterbox/blob/master/pyproject.toml) · [Qwen3-TTS model capabilities](https://github.com/QwenLM/Qwen3-TTS#overview)

The experimental Qwen3-TTS path uses the Apache-2.0 CustomVoice Q4_K weights and an independent MIT-licensed `speech.cpp` executable. The 1.33 GB checkpoint stays outside the installer. The Windows CPU comparison used a local file path, fixed seed, and the same named voice and sentence for calm, mildly annoyed, angry, and tearful reads. Repeating the calm read produced the same WAV hash. A two-character prototype kept each speaker's voice ID and delivery notes across turns, mapped the anger and sadness cues to individual lines, and inserted a half-second pause. Its 12.68-second scene rendered in 43.62 seconds using four CPU threads, and both WAV and MP3 decoded. Listening evaluation and Apple silicon validation remain open. [Model revision and checksums](https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/tree/a72e6c6575d67652488cdffc1c863215a9899978) · [Local speech runtime](https://github.com/nyosegawa/speech.cpp)

Use the same synthetic English script and supported voices when comparing models. Check whether listeners can distinguish the requested expression and still recognize the same character, whether the words remain clear, and whether a change introduces clipping or unexplained pauses. Record generation time, RAM or VRAM, required download size, and package licenses for Windows x64 and Apple silicon. Confirm that the selected model can run with local text and audio after its checked assets are available.

Desktop stores an optional expressive mode and directions for the four speaker rows. Legacy projects inherit Kokoro settings. The shared generation service validates line cues before synthesis, resets the emotion at each turn, and handles pitch, pauses, leveling, and WAV writing for both engines. The Windows adapter verifies the downloaded archives at generation time, extracts the approved runtime into a temporary directory and sends spoken text through standard input. The interface suite substitutes a local engine to check the editor, persistence and generation wiring. A separate real-model smoke check uses all four voices and an independent MP3 decoder. [Set up the Windows preview](USER_GUIDE.md#direct-a-characters-voice-on-windows-x64)

Build preset instructions in `core/direction.py`. Describe the emotion first with an audible cue. Use personality to guide phrasing and intensity to guide emphasis. For example, a reserved character can still speak cheerfully with a light pitch lift. Compare preset changes on the same text, seed, voice, and character settings. Pitch, loudness, and timing measurements help identify changes in delivery. Evaluate naturalness by listening. [Qwen3-TTS instruction support](https://github.com/QwenLM/Qwen3-TTS#overview)

Run `python scripts/ci.py expressive --runtime-zip <local-zip> --model <local-gguf>` on a native supported host. The command compares two performances of the same sentence, voice and seed. It also opens the Qt editor, renders four characters, reopens the project, seeks in the preview and decodes both exports. Supply the approved assets separately. The real-model tests run in a dedicated manual workflow on Apple silicon. [Apple silicon native QA](../BUILD_MACOS.md#test-the-expressive-preview-on-apple-silicon)

### Speech engine boundaries

Desktop takes a snapshot of the draft and settings on the UI thread. Its worker calls `runtime/rendering.py` to initialize the selected local engine, map the speaker settings, and pass them to `core/generation.py`. The worker commits the successful WAV through the project store. Gradio uses the same core with the standard Kokoro engine. The core handles dialogue, pauses, pitch, levels, cancellation, and WAV assembly through callable engine interfaces.

Each adapter owns its platform support, asset verification, cache or runtime setup, and cleanup. `runtime/kokoro.py` uses a shared local ONNX session, a verified voice cache, and public downloads for missing assets. `runtime/expressive.py` verifies the local speech.cpp archive and Qwen3-TTS model. One local worker loads the model on the first spoken fragment and keeps it for the dialogue. Each request supplies its own voice and delivery instructions over process pipes. Cancellation terminates the worker before the generation can publish a WAV or save the project. An expressive project applies one expressive mode to all its speakers. The existing project format stores that selection and the speaker directions. [speech.cpp worker protocol](https://github.com/nyosegawa/speech.cpp/blob/v0.20.0/docs/worker.md)

The supported Windows x64, Apple silicon macOS and Linux x86_64 desktop previews use Qwen3-TTS. The setup button calls `runtime/expressive_assets.py` in a background task. The module accepts the published assets by expected size and SHA-256 and moves each complete file into the local cache. Audio generation uses local paths after setup. Opening a project created with standard voices uses expressive directions for a future render. Saving or generating records the selected engine and directions through the existing project store.

New profiles use the `DialogueListeningStudio` data directory. The path resolver keeps an existing `KokoroListeningStudio` directory when it contains independent data. If the old path is a compatibility link to the new directory, both names reach the same storage and the resolver reports the new name.

The Qwen3-TTS worker supplies no numeric rate control. `core/pace.py` trims long leading and trailing gaps and adjusts timing outside a broad conversational range with pitch-preserving overlap-add. Short phrases keep their speaking pace. The shared generation service inserts the requested dialogue pauses after synthesis. [Qwen3-TTS runtime options](https://github.com/nyosegawa/speech.cpp/blob/v0.20.0/docs/models/qwen3-tts.md)

When adding an engine, document its asset source, license, checksums, supported platforms, disk requirements, and offline setup in [public dependencies](PUBLIC_DEPENDENCIES.md) and the [user guide](USER_GUIDE.md). Route it through the desktop rendering boundary. Preserve existing project records and verify invalid or missing assets, cancellation, cleanup, playback and export using the packaged app on each supported platform.

## Design for first-time users

Start with what the person wants to accomplish. For Dialogue Listening Studio, a first session should lead from opening the app to hearing a sample and saving the result through the regular interface.

### Frontend

- Use familiar verbs and label buttons with their result, such as **Generate audio**, **Save WAV**, and **Open project**. Give related actions the same names in the interface, help, and tests. Translate instructions, progress, and recoverable errors together.
- Give each screen one clear primary action and useful defaults. Present advanced controls where they apply and reveal them when the user chooses that feature. In Studio, the Characters panel leaves the script visible and groups the controls for the selected character. Choosing expressive speech reveals the local model's delivery controls.
- Show when work is running, what completed, and what to do if an action fails. For a first download, identify what is being fetched and how to use the app offline later. Keep the previous preview playable after a failed generation.
- Use keyboard navigation, visible focus, accessible control names, and readable status text. A confirmation should name the exact project and describe what the app removes. Prefer reversible actions for routine mistakes.

### Backend

- Validate input at the boundary and return an error the interface can translate into a next step. Keep diagnostic details in local logs. Keep script text, generated audio, and credentials out of routine diagnostics.
- Use the existing local synthesis and project APIs for both interfaces. Keep model and codec work off the interface thread. Report progress at meaningful stages and make retries safe.
- Preserve the last successful project and export on error. Use transactions or atomic writes for new results, check revisions when saving or deleting, and keep existing project formats readable.
- Fetch approved model assets only when needed. Keep asset selection and local-only settings explicit. Keep text, audio, and project processing on the device.

### Review the complete task

Test first launch, sample generation, playback, saving, reopening, and offline use through the normal interface. Exercise a missing asset, a failed export and an action the user cancels. Verify recovery through the visible controls in English and Vietnamese, by mouse and keyboard. Use a copy or a synthetic project for destructive QA.

## Checks and tests

### Run CI locally

Run the Windows GitHub test suite locally with Python 3.11 from the directory containing `pyproject.toml`.

```powershell
py -3.11 scripts/ci.py verify
```

Run this command against the source you intend to commit or push. It validates the workflow files and runs both test jobs in separate environments. The command returns a failure status when a check fails. The interface job writes `.build/local-ci/interface-tests.xml`. GitHub calls the same entry points, which can also be invoked individually.

```text
python scripts/ci.py check
python scripts/ci.py interfaces
python scripts/ci.py build
```

| Job | Output and prerequisites |
| --- | --- |
| `verify` | Runs `workflow`, `check`, and `interfaces` in sequence. Use `--work-dir` for the tool cache and test environments and `--report` for the interface JUnit XML. |
| `workflow` | Validates all `.github/workflows/` YAML files with the pinned upstream actionlint release. The first run fetches the tool and verifies its SHA-256. |
| `check` | Creates a test venv, installs `dev`, and runs Ruff, offline pytest, and checkpoint validation. |
| `interfaces` | Creates an interface venv, tests Qt, FFmpeg, and Gradio, and writes `.build/local-ci/interface-tests.xml`. Use `--report` to choose another file. |
| `build` | Runs the packaging recipe for the current OS. See [Windows x64](../BUILD_DESKTOP.md), [macOS arm64](../BUILD_MACOS.md), and [Linux x86_64](../BUILD_LINUX.md). |
| `source-release` | Builds an allowlisted source ZIP with an internal file manifest and a checksum for the ZIP. Use `--release-root` to choose a different output directory. |
| `windows-signing-input` | Verifies the source-built eSpeak payload and emits the portable signing ZIP, inventory, and SHA-256 in a new directory. [Usage](../BUILD_DESKTOP.md#build-espeak-ng-from-source-for-distribution) |

On Windows, `py -3.11` can replace `python`. The two test jobs use separate venvs in `%TEMP%\kokoro-ci-<checkout-id>\` on Windows and `.build/local-ci/` on macOS. Use `--work-dir` to choose another writable location. Run jobs sequentially when they share a workspace. Dependency installation may need internet access. Local CI uses the same entry points as GitHub Actions.

### Run individual test groups

Install `python -m pip install -e ".[dev]"` in a Python 3.11 venv and run the tests relevant to the change.

| Command | Scope and prerequisites |
| --- | --- |
| `python scripts/check.py` | Ruff lint and formatting, offline tests, and checkpoint validation. |
| `python -m pytest -q -m gui` | Install `python -m pip install -e ".[desktop,dev]"`. Tests Qt offscreen and real FFmpeg with Unicode paths. |
| `python -m pytest -q -m legacy` | Install `python -m pip install -e ".[legacy,dev]"`. Tests dialogue turns, downloads, and Gradio events. |
| `python -m pytest -q -m integration` | Install the `speech` extra and `requirements-model-en.txt`. Uses real eSpeak and Kokoro and downloads the model and voices on first use. |
| `python -m pytest -q -m "gui or legacy"` | Runs both interface groups in an environment with the corresponding extras. |

Set `HF_HUB_CACHE` and `KOKORO_ESPEAK_DATA_DIR` to test directories before running acceptance tests with isolated caches. After caching the model and the Heart and George voices, run the integration tests with `HF_HUB_OFFLINE=1`. The cache regression test blocks Kokoro's download calls to exercise a cache-only first generation in a fresh process. Add a focused test when an existing test misses a specific regression. For interface or installer changes, exercise the user flows in the [Windows guide](../BUILD_DESKTOP.md).

The `Repository checks` workflow runs offline checks on Windows x64 and macOS arm64. Windows also tests Qt/FFmpeg and Gradio. Ruff annotates files and lines on GitHub, the check script writes a pass/fail summary, and the interface tests emit JUnit XML. These reports use read-only workflow permissions. Inspect the annotation or log and rerun the corresponding test after a failure. [GitHub Actions workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)

For a workflow change, validate GitHub Actions syntax and expressions locally. Check the current GitHub documentation and the inputs of each action version the workflow references. Update the actionlint version and pinned archive hashes when adopting workflow syntax that needs a newer validator. Run platform-specific packaging and acceptance jobs on their target systems and record the corresponding artifact and results. [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [actionlint releases](https://github.com/rhysd/actionlint/releases)

## Comments and review

- Write short comments next to the relevant code. Explain conditions that are easy to miss. For example, Misaki sets eSpeak paths at import time, so the phonemizer must be pointed to the verified cache afterward. Use docstrings or architecture documentation for long-lived rules.
- Choose clear names. Remove commented-out code. Ruff flags recognizable cases with `ERA001`. A `TODO` should refer to an issue or milestone and describe when it can be removed. If a local rule suppression is necessary, record the reason and check code next to it.
- In review, identify the file, line, conditions needed to reproduce the issue, and its impact. Suggest a fix or test. Ruff checks syntax, imports, formatting, and commented-out code. Reviewers check whether comments are accurate and helpful.
- Run `python -m ruff check --fix src tests scripts desktop.py app.py` for supported autofixes and `python -m ruff format src tests scripts desktop.py app.py` to format files. Inspect the diff, then run `python scripts/check.py`.

## macOS Apple silicon

Start from the same package after Windows acceptance. On an Apple silicon Mac, use native Python 3.11 and confirm that `python -c "import platform; print(platform.machine())"` returns `arm64`. Install dependencies in a clean macOS environment, then run offline, Qt, and real Kokoro tests. Establish a CPU baseline before testing MPS. Check Qt Multimedia, Unicode exports, eSpeak data, and bundled FFmpeg. [espeakng-loader macOS arm64 support](https://github.com/thewh1teagle/espeakng-loader#platforms)

The recipe under `packaging/macos/` and the manually triggered workflow build an arm64 candidate from the same source. The macOS lock file retains the Windows-tested versions where corresponding wheels have been reviewed. Validate on arm64 hardware and determine the minimum supported macOS version from the results. Developer ID signing, notarization, and DMG packaging are release milestones. [macOS build guide](../BUILD_MACOS.md)
