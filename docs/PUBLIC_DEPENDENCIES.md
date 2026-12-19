# Nguồn và phạm vi hiện vật công khai

ZIP mã nguồn kèm MIT, công thức kiểm thử, logo và bản kê SHA-256. Các EXE, DLL, trình biên dịch, wheel, model, giọng, bản xuất và hồ sơ QA cục bộ nằm ngoài ZIP. Người dùng mã nguồn cài phụ thuộc từ nhà phát hành tương ứng theo [README](../README.md).

| Thành phần | Nguồn và cách sử dụng |
| --- | --- |
| Kokoro và giọng | [Mã Kokoro](https://github.com/hexgrad/kokoro), [model card và credit giọng](https://huggingface.co/hexgrad/Kokoro-82M/blob/f3ff3571791e39611d31c381e3a41a3af07b4987/README.md). Nhà phát hành ghi Apache-2.0 cho trọng số và mô tả nguồn dữ liệu huấn luyện trong model card. Chỉ tải cấu hình, trọng số và tệp giọng cần dùng từ revision đã ghim. |
| Xử lý tiếng Anh | [Misaki](https://github.com/hexgrad/misaki), [spaCy và `en_core_web_sm` 3.8.0](https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0), [phonemizer-fork](https://github.com/thewh1teagle/phonemizer-fork) và [eSpeak NG](https://github.com/espeak-ng/espeak-ng/tree/1.52.0). Mã Python của loader trong wheel 0.2.4 khớp cây nguồn có [giấy phép MIT](https://github.com/thewh1teagle/espeakng-loader/blob/0ddc87adf77e5850d7eeb542ac8a87d421b64daa/LICENSE) sau chuẩn hóa xuống dòng và khoảng trắng cuối tệp. DLL eSpeak và dữ liệu vẫn theo giấy phép upstream. |
| Suy luận và mảng | [ONNX Runtime CPU](https://github.com/microsoft/onnxruntime/tree/v1.32.0), [bản xuất Kokoro ONNX](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231) và [NumPy](https://github.com/numpy/numpy). Dùng môi trường Python cục bộ. |
| Giao diện | [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) và [Gradio tùy chọn](https://github.com/gradio-app/gradio). |
| Xuất audio | WAV dùng `wave` của Python. MP3 dùng [FFmpeg](https://ffmpeg.org/download.html) có `libmp3lame` trên máy. Gói kiểm thử có thể lấy công cụ FFmpeg từ wheel `imageio-ffmpeg`. |

Recipe Windows tạo bản portable với ONNX Runtime và Media Foundation của Qt. Build kiểm tra không có PyTorch, Intel oneMKL, DLL FFmpeg của Qt, FFmpeg CLI, Mesa hoặc libsndfile. Xuất MP3 dùng FFmpeg trên PATH. Ứng viên phân phối dùng eSpeak build từ nguồn với hồ sơ SHA-256. Windows dùng Visual C++ Runtime do người dùng cài từ Microsoft. [Hồ sơ Windows](WINDOWS_NOTICES.md) · [Ký số Windows](SIGNING_WINDOWS.md)
