# ONNX Runtime for Windows

The CPU runtime comes from the ONNX Runtime 1.32.0 Windows x64 wheel for CPython 3.11. Its build reports commit `fab30a4`, which matches the published v1.32.0 tag. [Release files](https://pypi.org/project/onnxruntime/1.32.0/#files) · [Matching source tree](https://github.com/microsoft/onnxruntime/tree/fab30a46491a40f5e4c968b80e8a59acbbb91b53)

[PROVENANCE.json](PROVENANCE.json) records the wheel, native files and notices checked before packaging. The application configures only `CPUExecutionProvider` and disables ONNX Runtime telemetry before starting inference. It downloads the Kokoro model and selected voices separately. [Kokoro ONNX asset source](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231)
