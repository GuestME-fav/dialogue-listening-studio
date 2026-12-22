# Dialogue Listening Studio user guide

## Create and listen to a project

1. Select **New project**, give it a name, and enter English text. One speaker can read an unlabeled passage. For multiple speakers, start each turn with its case-sensitive name and a colon.
2. Select **Characters** in Studio to open the right panel. Choose a character in the list, enter the same name as in the script, and pick a voice. For example, select Heart for Rosy and George for Theo.
3. Set **Pitch** for each character. Zero preserves the voice's original pitch. Positive values raise it and negative values lower it by up to six semitones. Two speakers can use the same voice with different pitches. **Speech speed** and **Pause (seconds)** under **Dialogue timing** apply to the whole script. Pitch preserves the timing of the generated audio. Use **Close panel** or press **Esc** to give the script the full workspace width.
4. Choose **Generate audio**. The first run needs internet access for the public Kokoro model and selected voices. Generate with cached voices to work offline afterward. Use the playback buttons or seek slider to review the result.
5. Choose **Save project** to keep only the current text and settings. Successful generation also updates the project's latest WAV. **Save WAV** and **Save MP3** create separate exports at the location you choose. MP3 export uses a local FFmpeg with `libmp3lame` on PATH.

While DLS prepares or generates audio, choose **Stop generating** to cancel that attempt. The status shows when it is stopping. The previous saved WAV and the script in the editor stay available. If a model is loading, the app returns to Studio as soon as that operation can stop safely. You can generate again from the same script.

Use `[pause]` or `[ngừng nhẹ]` for a quarter-second pause inside a line. Write `[pause=0.5]` for a half-second pause. These cues are removed from the text sent to the voice. Turn on **Balance speaker volume** to bring the speakers' listening levels closer while retaining relative changes between lines. The project saves the option.

## Manage Kokoro voice downloads

Open **Voices** and choose **Standard voices** to see which Kokoro voices are ready to use. Select a voice and choose **Download voice** to prepare it ahead of a session. You can select **Remove download** to free its space in the DLS cache. The status reports progress and completion. Your existing projects and saved audio stay available.

When you choose **Generate audio**, DLS automatically downloads a missing voice and shows its name. The first generation can also need the shared Kokoro model. Downloading a voice from the list prepares that voice file. The model downloads when a generation first needs it. If **Use downloaded Kokoro assets only** is enabled, enable downloads in **Settings** or choose a voice that is already on the computer.

## Direct a character's voice on Windows x64

The optional expressive preview in the current Desktop source uses a local Qwen3-TTS model for English scripts. Keep both downloads on a local drive. Choose the original ZIP and the GGUF file under **Settings**. The app checks their SHA-256 before use.

| File | SHA-256 |
| --- | --- |
| [speech.cpp 0.20.0 Windows x64 Vulkan ZIP](https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/speech-0.20.0-windows-x64-vulkan.zip) | `cf375bfb105aa46ec982c041cd03826d7ff8aff98e31d2cc5cb103bafa3f30c2` |
| [Qwen3-TTS CustomVoice Q4_K GGUF, 1.33 GB](https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/resolve/a72e6c6575d67652488cdffc1c863215a9899978/Qwen3-TTS-12Hz-1.7B-CustomVoice-Q4_K.gguf) | `d643b25ffa11e7c9687aae50d21b5a47076c4f5642c5e6b957f101a98024cc74` |

Review Aiden, Ryan, Vivian, and Serena under **Voices** → **Expressive voices (preview)**. All four share the files above. In Studio, open **Characters** and choose **Expressive voices (preview)** in **Voice mode** for the project. Select each character by name, then choose a voice, personality, default emotion, and intensity. The character names in the script stay the same when you switch voice modes. The model determines the speech rate. Set pitch per character and use **Dialogue timing** for between-turn pauses and volume balancing.

Use **Insert cue** or type a tag where the delivery should change. Use `[calm]`, `[happy]`, `[angry]`, `[sad]`, `[laugh]`, `[sob]` or `[neutral]`. A cue applies to the words that follow until the next cue or the end of that turn. Use `=subtle`, `=moderate` or `=strong` to override the character's intensity for that span. Laugh and sob guide how the words are performed, and how audibly the model expresses them varies. Add spoken text after a cue. Pause tags insert exact silence as before.

```text
Alex: I thought you had the map. [angry=strong] We leave in five minutes.
Morgan: [laugh] This could be a very short trip. [pause=0.5] [calm] Let's ask for help.
Alex: I'll check with the conductor.
```

Save or generate to store the casting and direction in the project. Listen to the preview before exporting. Long scripts and tags within sentences can take longer to generate on the CPU. The published 0.2.4 preview downloads use Kokoro. Apple silicon validation of expressive speech is pending. [Optional model and runtime sources](PUBLIC_DEPENDENCIES.md#optional-expressive-preview)

## Manage projects and space

**Projects** shows saved project names, timestamps, and approximate space used by their text, settings, and latest WAV. Open a project to restore its editor and preview. Saving updates the current project. Use **New project** to start a separate one, even if both projects have the same title.

You can visit other pages and return to Studio with the current draft intact. When you close the app, create a new project, or open a different project with unsaved edits, choose **Save project**, **Don't save**, or **Cancel**.

Select a project and choose **Delete project** to remove its saved script, settings, and audio after confirmation. The application frees database space as it removes stored audio. The confirmation applies only to the selected project. Audio exports, other projects, and downloaded model files remain stored separately.

The Projects page shows the user data folder. The project database is named `projects.sqlite3`. Close all open instances before backing up or copying the database. If two instances edit a project, the older copy prompts you to reopen the current revision before saving.

## Settings and help

Choose **English** or **Tiếng Việt** in **Settings**. The language choice is remembered. Generate speech from English scripts in either interface language. In **Help**, use the buttons to read the quick-start guide, project license, third-party source and license references, privacy policy, and Windows signing status offline.

Turn on **Use downloaded Kokoro assets only** in Settings after downloading the model and your preferred voices. This keeps later generation in the local cache even while the computer is connected. Choose a previously downloaded voice or turn the setting off when you want the app to fetch a missing asset.

On Windows, the installer uses the installed Visual C++ v14 Redistributable x64. Open **Dialogue Listening Studio** from Start. Use Windows Settings to uninstall the app. Your project database, model cache and exports remain in their own locations. [Windows runtime requirements](../BUILD_DESKTOP.md#visual-c-runtime-on-the-target-machine)

## Privacy and licenses

Text, project data, playback and audio generation stay local. The first generation downloads the pinned model and missing voices. Project work uses the MIT license and the Kokoro model and libraries have separate terms. [Data flow](PRIVACY.md) · [Dependency sources and licenses](PUBLIC_DEPENDENCIES.md) · [Project license](../LICENSE)
