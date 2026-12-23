# Privacy and local processing

The supported 0.2.5 desktop previews use Qwen3-TTS through a local speech.cpp process. The app combines dialogue turns into a 24 kHz WAV in the session directory. FFmpeg receives a local WAV path when the user requests MP3. Exports go to a directory the user chooses. A normal exit cleans up the session directory. The next launch checks for abandoned session files after an abrupt exit.

Saved Desktop projects store the script, speaker and pitch settings, and the latest generated WAV in a local SQLite database. The Projects page shows the storage folder. Deleting a selected project removes its row and stored audio and reclaims database pages. Exported files and downloaded model assets are stored separately.

Desktop Help reads its guide, license, notices and policies from the installation. The viewer displays reference links without opening them.

When you select **Download voice files** in the desktop app, DLS requests the pinned speech.cpp ZIP from GitHub and the pinned Qwen3-TTS GGUF from Hugging Face. Their file servers and content delivery networks receive the asset request and ordinary connection information. DLS verifies the byte count and SHA-256 before saving each file to its local voice folder. You can also select previously downloaded files under **Settings**. One local process loads the model per dialogue and receives text and character directions through standard input. Audio returns through standard output for local timing adjustments and WAV assembly. DLS disables runtime update checks and discards runtime diagnostic output. Character directions and final audio are stored with the saved project. [Download instructions](USER_GUIDE.md#expressive-voices-on-desktop)

## Legacy Kokoro interfaces

The optional local Gradio interface and earlier standard-voice desktop builds use Kokoro through Misaki, eSpeak, spaCy, and local ONNX Runtime. They can download the phoneme vocabulary from `hexgrad/Kokoro-82M`, and the ONNX model and selected voice files from `onnx-community/Kokoro-82M-v1.0-ONNX`. These downloads use pinned revisions and file hashes. The CPU runtime has telemetry disabled. Use `HF_HUB_OFFLINE=1` to generate from an existing cache. [Pinned ONNX model](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231) · [Hugging Face privacy policy](https://huggingface.co/privacy)

The download client uses public assets and disables automatic token forwarding. The download server receives ordinary connection and HTTP information such as the IP address, requested filename, and library User-Agent. Hugging Face may redirect file requests to a CDN such as `us.aws.cdn.hf.co`. Those hosts can change when the provider updates its infrastructure. [Hugging Face model download documentation](https://huggingface.co/docs/hub/en/models-downloading#downloading-behind-a-proxy-or-firewall)

In legacy desktop builds, the **Standard voices** page lists approved Kokoro voice files. A manual download stores verified bytes in a separate DLS cache. Removing a voice on that page frees the DLS copy. The shared model, Hugging Face files, projects, and exports stay in their own locations.

In Desktop **Settings**, enable **Use downloaded Kokoro assets only** to stop new model and voice downloads. The setting is saved on the computer and applies to generation and the Voices page. With an incomplete cache, the app displays an error and keeps the previous playback and project audio available. The shared Kokoro engine continues to honor `HF_HUB_OFFLINE=1` for command-line and Gradio use. [Hub offline setting](https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables#hfhuboffline)

The optional Gradio interface sends data between the browser and a server on `127.0.0.1:7860`. It uses system fonts and disables public sharing, analytics, run history, and the monitoring endpoint. The local server handles model and voice downloads. Diagnostic logs stay on the machine and may include paths or error details. Review that information before sharing a log.
