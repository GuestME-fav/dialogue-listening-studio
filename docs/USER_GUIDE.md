# Dialogue Listening Studio user guide

## Create and listen to a project

1. Select **New project**, give it a name, and enter English text. One speaker can read an unlabeled passage. For multiple speakers, start each turn with its case-sensitive name and a colon.
2. Select **Characters** in Studio to open the right panel. Select a character, enter the same name as in the script, and choose a voice.
3. Set **Pitch** for each character and **Pause (seconds)** for the gap between turns. Zero preserves the voice's original pitch. Positive values raise it and negative values lower it by up to six semitones. Use **Close panel** or press **Esc** to give the script the full workspace width.
4. Choose **Set up voices** on first use. Select **Download voice files** to prepare the four expressive voices together. Once they are ready, use **Generate audio**, then review the result with the playback buttons or seek slider.
5. Choose **Save project** to keep only the current text and settings. Successful generation also updates the project's latest WAV. **Save WAV** and **Save MP3** create separate exports at the location you choose. MP3 export uses a local FFmpeg with `libmp3lame` on PATH.

While DLS prepares or generates audio, choose **Stop generating** to cancel that attempt. The status shows when it is stopping. The previous saved WAV and the script in the editor stay available. If a model is loading, the app returns to Studio as soon as that operation can stop safely. You can generate again from the same script.

Use `[pause]` or `[ngừng nhẹ]` for a quarter-second pause inside a line. Write `[pause=0.5]` for a half-second pause. These cues are removed from the text sent to the voice. Turn on **Balance speaker volume** to bring the speakers' listening levels closer while retaining relative changes between lines. The project saves the option.

## Manage Kokoro voice downloads in compatible builds

Open **Voices** and choose **Standard voices** to see which Kokoro voices are ready to use. Select a voice and choose **Download voice** to prepare it ahead of a session. You can select **Remove download** to free its space in the DLS cache. The status reports progress and completion. Your existing projects and saved audio stay available.

When you choose **Generate audio**, DLS automatically downloads a missing voice and shows its name. The first generation can also need the shared Kokoro model. Downloading a voice from the list prepares that voice file. The model downloads when a generation first needs it. If **Use downloaded Kokoro assets only** is enabled, enable downloads in **Settings** or choose a voice that is already on the computer.

<a id="direct-a-characters-voice-on-windows-x64"></a>

## Expressive voices on desktop

The Windows x64, Apple silicon macOS and Linux x86_64 desktop builds use Qwen3-TTS expressive voices for English scripts. Open **Voices** and choose **Download voice files**. The four voices share one download of about 1.35 GB. The status shows progress and **Cancel download** stops the transfer. Retrying keeps any file that already passed verification. When the files are ready, the app returns to Studio and generates audio offline.

If you already have the files, select the original ZIP under **Runtime ZIP** and the GGUF file under **Expressive model** in **Settings**. **Verify voice files** checks your local files and downloads any approved file needed to repair the setup. Both files stay separate from the installer.

| File | SHA-256 |
| --- | --- |
| [speech.cpp 0.20.0 Windows x64 Vulkan ZIP](https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/speech-0.20.0-windows-x64-vulkan.zip) | `cf375bfb105aa46ec982c041cd03826d7ff8aff98e31d2cc5cb103bafa3f30c2` |
| [speech.cpp 0.20.0 macOS arm64 Metal ZIP](https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/speech-0.20.0-macos-arm64-metal.zip) | `51a42cc2b0ad5e084de9f82d9d382af9b777bfeb4f7f058c7fcbc1607940be3a` |
| [speech.cpp 0.20.0 Linux x86_64 CPU ZIP](https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/speech-0.20.0-linux-x64-cpu.zip) | `656efca32843612ef119de566b90fbe0599b9d451b647144cdb102903b2ac7e9` |
| [Qwen3-TTS CustomVoice Q4_K GGUF, 1.33 GB](https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/resolve/a72e6c6575d67652488cdffc1c863215a9899978/Qwen3-TTS-12Hz-1.7B-CustomVoice-Q4_K.gguf) | `d643b25ffa11e7c9687aae50d21b5a47076c4f5642c5e6b957f101a98024cc74` |

Review Aiden, Ryan, Vivian, and Serena under **Voices**. In Studio, open **Characters**, select each character by name and choose a voice, personality, default emotion, and intensity. DLS slightly adjusts unusually fast or slow expressive clips and retains the pauses you set. Use **Dialogue timing** for between-turn pauses and volume balancing. When opening a project made with standard voices, DLS uses the saved expressive profiles or the starter profiles for the next generation. The previous WAV plays as saved.

Each new project starts with these editable expressive profiles. Select the character in **Characters** to change any value. Saving the project keeps your choices.

| Voice | Personality | Emotion | Intensity |
| --- | --- | --- | --- |
| Aiden | Warm | Calm | Moderate |
| Ryan | Lively | Neutral | Moderate |
| Vivian | Measured | Happy | Subtle |
| Serena | Reserved | Calm | Subtle |

Set **Emotion** to give a character a default delivery for their turns. **Happy** asks for a bright lift on key words. The personality guides phrasing. **Subtle** keeps the expression light, and **Strong** asks for more emphasis at conversational volume. Listen to a few turns before generating a long dialogue because the model's response varies with the voice and wording.

Use **Insert cue** or type a tag where the delivery should change. Use `[calm]`, `[happy]`, `[angry]`, `[sad]`, `[laugh]`, `[sob]` or `[neutral]`. A cue applies to the words that follow until the next cue or the end of that turn. Use `=subtle`, `=moderate` or `=strong` to override the character's intensity for that span. Laugh and sob guide how the words are performed, and how audibly the model expresses them varies. Add spoken text after a cue. Pause tags insert exact silence as before.

```text
Alex: I thought you had the map. [angry=strong] We leave in five minutes.
Morgan: [laugh] This could be a very short trip. [pause=0.5] [calm] Let's ask for help.
Alex: I'll check with the conductor.
```

Save or generate to store the casting and direction in the project. Listen to the preview before exporting. The expressive model loads once for each dialogue. Longer lines and additional emotion cues can still take more time on the CPU. Use **Stop generating** to interrupt the current dialogue and keep the last successful preview. [Model and runtime sources](PUBLIC_DEPENDENCIES.md#optional-expressive-preview)

## Manage projects and space

**Projects** shows saved project names, timestamps, and approximate space used by their text, settings, and latest WAV. Open a project to restore its editor and preview. Saving updates the current project. Use **New project** to start a separate one, even if both projects have the same title.

You can visit other pages and return to Studio with the current draft intact. When you close the app, create a new project, or open a different project with unsaved edits, choose **Save project**, **Don't save**, or **Cancel**.

Select a project and choose **Delete project** to remove its saved script, settings, and audio after confirmation. The application frees database space as it removes stored audio. The confirmation applies only to the selected project. Audio exports, other projects, and downloaded model files remain stored separately.

The Projects page shows the user data folder. The project database is named `projects.sqlite3`. Close all open instances before backing up or copying the database. If two instances edit a project, the older copy prompts you to reopen the current revision before saving.

## Settings and help

Choose **English** or **Tiếng Việt** in **Settings**. The language choice is remembered. Generate speech from English scripts in either interface language. In **Help**, use the buttons to read the quick-start guide, project license, third-party source and license references, privacy policy, and Windows signing status offline.

Turn on **Use downloaded Kokoro assets only** in Settings after downloading the model and your preferred voices. This keeps later generation in the local cache even while the computer is connected. Choose a previously downloaded voice or turn the setting off when you want the app to fetch a missing asset.

On Windows, the installer uses the installed Visual C++ v14 Redistributable x64. Open **Dialogue Listening Studio** from Start. Use Windows Settings to uninstall the app. Your project database, model cache and exports remain in their own locations. [Windows runtime requirements](../BUILD_DESKTOP.md#visual-c-runtime-on-the-target-machine)

Windows previews use a separate application folder for each version and share the same per-user DLS data folder. A newer preview reuses compatible voice files after verification. A verified download replaces a damaged managed file at the same path. Voice files with older filenames and caches from older engines can coexist. In **Settings**, you can select a compatible model and runtime that you already have.

On compatible Linux x86_64 systems, install the Debian package with a package manager or make the AppImage executable and open it. Install FFmpeg for AppImage MP3 exports. [Linux installation guide](../BUILD_LINUX.md#install-and-run)

## Privacy and licenses

Text, project data, playback and audio generation stay local. The first generation downloads the pinned model and missing voices. Project work uses the MIT license and the Kokoro model and libraries have separate terms. [Data flow](PRIVACY.md) · [Dependency sources and licenses](PUBLIC_DEPENDENCIES.md) · [Project license](../LICENSE)
