# Dialogue Listening Studio user guide

## Create and listen to a project

1. Select **New project**, give it a name, and enter English text. One speaker can read an unlabeled passage. For multiple speakers, start each turn with its case-sensitive name and a colon.
2. Enter the same speaker names in Studio and choose a voice for each. For example, select Heart for Rosy and George for Theo.
3. Set **Pitch** in each speaker's row. Zero preserves the voice's original pitch. Positive values raise it and negative values lower it by up to six semitones. Two speakers can use the same voice with different pitches. **Speech speed** and **Pause (seconds)** apply to the whole script. Pitch preserves the timing of the generated audio.
4. Choose **Generate audio**. The first run needs internet access for the public Kokoro model and selected voices. Generate with cached voices to work offline afterward. Use the playback buttons or seek slider to review the result.
5. Choose **Save project** to keep only the current text and settings. Successful generation also updates the project's latest WAV. **Save WAV** and **Save MP3** create separate exports at the location you choose. MP3 export uses a local FFmpeg with `libmp3lame` on PATH.

## Manage projects and space

**Projects** shows saved project names, timestamps, and approximate space used by their text, settings, and latest WAV. Open a project to restore its editor and preview. Saving updates the current project. Use **New project** to start a separate one, even if both projects have the same title.

Select a project and choose **Delete project** to remove its saved script, settings, and audio after confirmation. The application frees database space as it removes stored audio. The confirmation applies only to the selected project. Audio exports, other projects, and downloaded model files remain stored separately.

The Projects page shows the user data folder. The project database is named `projects.sqlite3`. Close all open instances before backing up or copying the database. If two instances edit a project, the older copy prompts you to reopen the current revision before saving.

## Settings and help

Choose **English** or **Tiếng Việt** in **Settings**. The language choice is remembered. Speech still uses the selected English Kokoro voice. The **Help** page provides the quick-start guide, project license, third-party source and license references, privacy policy, and Windows signing status.

On Windows, the installer uses the installed Visual C++ v14 Redistributable x64. Open **Dialogue Listening Studio** from Start. Use Windows Settings to uninstall the app. Your project database, model cache and exports remain in their own locations. [Windows runtime requirements](../BUILD_DESKTOP.md#visual-c-runtime-on-the-target-machine)

## Privacy and licenses

Text, project data, playback and audio generation stay local. The first generation downloads the pinned model and missing voices. Project work uses the MIT license and the Kokoro model and libraries have separate terms. [Data flow](PRIVACY.md) · [Dependency sources and licenses](PUBLIC_DEPENDENCIES.md) · [Project license](../LICENSE)
