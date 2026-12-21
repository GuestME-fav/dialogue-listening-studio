# Checkpoint
Completed · Built the English Windows portable candidate and added a CI check for the reproducible eSpeak source recipe.
Results · Ruff and 37 tests passed. The exact unsigned ZIP passed offline Windows VM playback and WAV/MP3 export. First download on the new build awaits working guest DNS. [Windows acceptance](docs/WINDOWS_ACCEPTANCE.md#english-windows-016-portable-candidate)
Next · Complete the SignPath Foundation application with the repository owner. After acceptance, build through the approved signing pipeline and test the returned artifact, including download from an empty cache. [Code signing policy](docs/SIGNING_WINDOWS.md)
Goal · Publish the MIT source and an inventoried Windows package with open-source inference, then verify the exact signed artifact. [Public distribution scope](docs/PUBLIC_DEPENDENCIES.md)
History · Consult [docs/HISTORY.md](docs/HISTORY.md) for technical decisions, acceptance evidence and the [0.1.6 preview](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview).
