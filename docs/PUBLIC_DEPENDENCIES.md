# Sources and public distribution scope

The source ZIP includes the MIT License, test recipes, logo, and a SHA-256 manifest. Executables, DLLs, compilers, wheels, model weights, voice files, audio exports, and local QA records are stored outside the source ZIP. When running from source, install the dependencies from their publishers as described in the [README](../README.md).

<a id="optional-expressive-preview"></a>

## Desktop speech

The supported Windows, macOS and Linux 0.2.5 desktop previews use Qwen3-TTS for speech generation. The model and runtime are separate downloads. [Pinned files and hashes](USER_GUIDE.md#expressive-voices-on-desktop)

| Component | License and source |
| --- | --- |
| speech.cpp 0.20.0 | [MIT license](https://github.com/nyosegawa/speech.cpp/blob/v0.20.0/LICENSE) and [tagged source](https://github.com/nyosegawa/speech.cpp/tree/v0.20.0). The app runs the approved CLI on the CPU. |
| Qwen3-TTS 1.7B CustomVoice Q4_K | Apache-2.0. [Pinned GGUF model card and weights](https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/tree/a72e6c6575d67652488cdffc1c863215a9899978) and [original model revision](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/tree/0c0e3051f131929182e2c023b9537f8b1c68adfe). |
| Truststore 0.10.5 | [MIT license](https://github.com/sethmlarson/truststore/blob/v0.10.5/LICENSE). Uses the operating system certificate store when downloading expressive voice files. |
| Desktop and export | [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) provides the interface and playback. WAV uses Python's `wave` module. MP3 uses local [FFmpeg](https://ffmpeg.org/download.html) with `libmp3lame`. [Windows notices](WINDOWS_NOTICES.md) · [macOS notices](MACOS_NOTICES.md) · [Linux notices](LINUX_NOTICES.md) |

## Legacy Kokoro

The optional local Gradio interface and earlier standard-voice builds use Kokoro. The Windows and macOS package notices record the legacy libraries still present in those bundles.

| Component | Source and use |
| --- | --- |
| Kokoro and voices | [Kokoro source](https://github.com/hexgrad/kokoro) and [model card and voice credits](https://huggingface.co/hexgrad/Kokoro-82M/blob/f3ff3571791e39611d31c381e3a41a3af07b4987/README.md). The publisher lists Apache-2.0 for the weights and describes the training data in the model card. The legacy engine downloads the required configuration, weights, and voice files from pinned revisions. |
| English language processing | [Misaki](https://github.com/hexgrad/misaki), [spaCy and `en_core_web_sm` 3.8.0](https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0), [phonemizer-fork](https://github.com/thewh1teagle/phonemizer-fork), and [eSpeak NG](https://github.com/espeak-ng/espeak-ng/tree/1.52.0). After normalizing line endings and trailing whitespace, the Python loader in wheel 0.2.4 matches the source tree covered by the [MIT License](https://github.com/thewh1teagle/espeakng-loader/blob/0ddc87adf77e5850d7eeb542ac8a87d421b64daa/LICENSE). The eSpeak DLL and data follow their upstream licenses. |
| Inference and arrays | [ONNX Runtime CPU](https://github.com/microsoft/onnxruntime/tree/v1.32.0), [the Kokoro ONNX export](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231), and [NumPy](https://github.com/numpy/numpy) run in the local Python environment. |
| Browser interface | [Gradio](https://github.com/gradio-app/gradio) serves the optional local site. |

The Windows recipe builds a portable package with ONNX Runtime and Qt's Windows Media Foundation backend. It checks for excluded components including PyTorch, Intel oneMKL, Qt FFmpeg DLLs, the FFmpeg CLI, Mesa, and libsndfile. MP3 export uses FFmpeg on PATH. The distribution candidate uses source-built eSpeak with a SHA-256 record. Users install the Microsoft Visual C++ Runtime separately. [Windows notices](WINDOWS_NOTICES.md) · [Windows signing](SIGNING_WINDOWS.md)
