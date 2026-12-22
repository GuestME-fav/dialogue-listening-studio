# Developing Dialogue Listening Studio

## Architecture

```mermaid
flowchart TD
    Qt[Qt desktop] --> Core[Audio generation service]
    Web[Local Gradio] --> Core
    Qt --> Runtime[Kokoro, FFmpeg, session storage]
    Web --> Runtime
    Runtime --> Core
    Windows[PyInstaller] --> Qt
```

| Location | Responsibility |
| --- | --- |
| `desktop.py`, `app.py` | Entry points for running from source. |
| `src/kokoro_studio/core/` | Parser, voice catalog, generation service, and WAV assembly and writing. The service takes a synthesis function so it can be tested offline. |
| `src/kokoro_studio/runtime/` | Kokoro, the eSpeak cache, FFmpeg, platform-specific paths, and audio sessions. |
| `src/kokoro_studio/ui/` | Qt interface and worker lifecycle, plus the optional Gradio interface. Desktop uses Qt Essentials and Addons for Widgets and Multimedia. |
| `packaging/`, `.github/workflows/` | Build recipes and automated checks. |
| `pyproject.toml` | Project metadata, dependencies, and Ruff and pytest configuration. |

`core` uses the standard library and NumPy. `runtime` and `ui` call into `core`. The generation service writes 24 kHz mono 16-bit PCM WAVs to the session directory with `wave`. Some tests verify the output using SoundFile. The engine receives a speech speed between 0.7 and 1.2. The service inserts pauses of 0 to 3 seconds while joining clips. With one desktop speaker, input can be plain text. When a label matches that speaker, the parser treats the whole input as dialogue. Gradio requires speaker labels. Names are case-sensitive.

US and UK voices share one ONNX Runtime CPU session. Misaki and eSpeak convert text to phonemes. The runtime splits the phonemes into segments of no more than 510 symbols and synthesizes each segment with the selected voice vector. Model and voice files have pinned revisions and SHA-256 hashes. A populated cache supports offline use. [Data flow](PRIVACY.md)

The display name comes from `src/kokoro_studio/branding.py`. Qt, Gradio, and packaged builds use the same DLS logo. Regenerate the PNG, ICO, and ICNS with `python scripts/generate_studio_icons.py` in an environment with Pillow.

For multi-turn scripts, the app writes each turn to a temporary WAV and publishes the file after the final turn. If a turn fails, the partially written file is cleaned up and the previous preview remains playable. When generation succeeds, Desktop replaces the preview and removes the previous temporary WAV and MP3. If Qt still holds a file open, the app tries again on exit. Gradio passes the PCM WAV directly to its local player as file data, bypassing codec probing. MP3 encoding runs on demand. Exports are written through a temporary file in the destination directory. Qt uses one background worker per task and updates widgets through signals.

Desktop passes speaker pitch to the shared generation service by speaker name. Different speakers can use the same model voice at different pitches. Zero passes the clips through unchanged. For a nonzero semitone setting, the NumPy transform changes pitch while preserving the PCM sample count for each turn. The dialogue pause and duration accounting use the same frame counts as the unshifted generation. A 0.2.0 project inherits its original shared pitch in each saved speaker row when opened.

Desktop stores each project draft and latest WAV in the user data SQLite database. A successful generation commits the new draft and WAV together. A revision check prevents an older editor from overwriting or deleting a changed project. Opening a saved project streams its WAV into the current audio session for playback and export. Deleting a project reclaims database pages. External exports and the model cache have separate lifetimes. [Project workflow](USER_GUIDE.md#manage-projects-and-space)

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
| `build` | Runs the packaging recipe for the current OS. See [Windows x64](../BUILD_DESKTOP.md) and [macOS arm64](../BUILD_MACOS.md). |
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
