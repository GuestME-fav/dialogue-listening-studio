# Kiểm kê bộ cài Windows x64 0.1.3

Đã đối chiếu SHA-256 của `KokoroListeningStudio-Setup.exe` với tệp `SHA256.txt` trong `release/windows-x64-0.1.3/`. Bản đã cài và bản portable đối chiếu khớp SHA-256 từng tệp cho **9.484 tệp**. Inno Setup tạo thêm các tệp gỡ cài đặt khi cài. Bản cài dùng thư mục thử theo người dùng và đã được gỡ sau kiểm kê.

`release/windows-x64-0.1.3/windows-components.json` lưu `dist-info`, tên mô-đun trong kho nhúng của PyInstaller, phiên bản do thư viện báo, đường dẫn notice tìm thấy và SHA-256 của 15 tệp đại diện. SHA-256 của báo cáo là `4bfff92797d9842f0f1c728191f0267f6120bdbf13fe526f9c28b6e3f1e8e63d`.

## Thành phần cần rà soát trước khi phân phối

| Thành phần quan sát được | Bằng chứng và giấy phép được ghi nhận |
| --- | --- |
| FFmpeg CLI từ `imageio-ffmpeg` 0.8.1 | Tệp xuất MP3 báo phiên bản 9.0.2 Essentials của Gyan. Cấu hình có `--enable-gpl`, `--enable-version3` và `--enable-libmp3lame`. Lệnh `-L` của chính EXE báo GPL v3 hoặc mới hơn. [FFmpeg](https://ffmpeg.org/legal.html) · [Nhà cung cấp bản build](https://www.gyan.dev/ffmpeg/builds/) |
| FFmpeg của Qt Multimedia | DLL báo phiên bản 9.0.1. `avcodec_license()` báo LGPL 2.1 hoặc mới hơn. Đây là bộ nhị phân dùng cho phát âm thanh, có phiên bản và cấu hình riêng. [Qt Multimedia](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html) |
| Qt 6.12.0, PySide6, Qt PDF và Qt Virtual Keyboard | Các DLL và plugin có mặt trong bản cài. Bảng import PE của thư mục Qt cho thấy `qpdf.dll` tham chiếu `Qt6Pdf.dll` và `qtvirtualkeyboardplugin.dll` tham chiếu `Qt6VirtualKeyboard.dll`. Qt công bố Qt Virtual Keyboard theo GPL v3 hoặc giấy phép thương mại. [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html) · [Qt Virtual Keyboard](https://doc.qt.io/qt-6/qtvirtualkeyboard-index.html#licenses-and-attributions) |
| eSpeak NG 1.52.0 và `phonemizer-fork` 3.3.2 | `espeakng-loader` 0.2.4 đóng gói DLL và dữ liệu ngữ âm của eSpeak NG. Upstream eSpeak NG ghi GPL v3 hoặc mới hơn. Metadata của `phonemizer-fork` cũng ghi GPL v3 hoặc mới hơn và có tệp license. [eSpeak NG](https://github.com/espeak-ng/espeak-ng#license-information) · [espeakng-loader](https://pypi.org/project/espeakng-loader/0.2.4/) · [phonemizer-fork](https://pypi.org/project/phonemizer-fork/3.3.2/) |
| SoundFile 0.14.0 và libsndfile 1.2.2 | Metadata SoundFile ghi BSD 3-Clause. DLL libsndfile đi cùng tệp `_soundfile_data/COPYING` ghi LGPL 2.1. [libsndfile 1.2.2](https://github.com/libsndfile/libsndfile/blob/1.2.2/COPYING) |
| CPython, NumPy và PyTorch | `python311.dll` báo 3.11.18. Metadata NumPy 2.4.6 và PyTorch 2.15.0+cpu liệt kê nhiều giấy phép theo thành phần và có thư mục `licenses`. Báo cáo lưu riêng các DLL runtime Windows để đối chiếu khi lập notices. [Giấy phép CPython](https://docs.python.org/3.11/license.html) |
| Mô hình spaCy và tài nguyên Kokoro | `en_core_web_sm` 3.8.0 đi trong bản cài. `meta.json` ghi MIT và liệt kê nguồn dữ liệu riêng. Mã Kokoro 0.9.4 có mặt, còn model và voice Kokoro tải từ Hugging Face khi ứng dụng cần. Lượt kiểm kê tìm được 0 tệp `.pt`, `.pth`, `.safetensors` hoặc `.onnx` trong bản cài. Model card ghi Apache-2.0 cho trọng số và có tài liệu riêng về voice. [spaCy](https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0) · [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M) · [Danh sách voice](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) |

## Chênh lệch so với môi trường build

- `validated-environment.txt` có 112 mục, còn thư mục cài có 93 bản ghi `dist-info`. Trong đó, 92 có mục tương ứng với phiên bản đã ghi trong môi trường build. Mục còn lại là setuptools 79.0.1, được `pip freeze` mặc định bỏ qua trên Python 3.11. Hai con số mô tả các nguồn bằng chứng khác nhau. [Tài liệu pip freeze](https://pip.pypa.io/en/stable/cli/pip_freeze/)
- Cài đặt thiếu metadata riêng của PySide6, nhưng có DLL và các mô-đun PySide6 trong kho nhúng. Kho nhúng cũng có `_pytest` và `iniconfig`. Cần kiểm tra các thành phần này dựa trên tệp và mô-đun thực tế khi thu gọn bản đóng gói.
- Trong thư mục Qt và eSpeak NG, lượt kiểm kê ghi nhận danh sách tệp có tên `LICENSE`, `COPYING`, `NOTICE` hoặc `COPYRIGHT` trống. Metadata của `espeakng-loader` và `tokenizers` cũng cần bổ sung đối chiếu với giấy phép từ nguồn của từng bản phát hành.

## Mốc chuẩn bị tiếp theo

1. Thử bỏ plugin Qt PDF, Qt Virtual Keyboard và các mô-đun kiểm thử không cần thiết. Xác minh lại khởi động, tạo bài nghe offline, nhập liệu, phát và xuất WAV/MP3 trên bản đóng gói mới.
2. Chuẩn bị notices và truy vết mã nguồn tương ứng với đúng các tệp nhị phân đi kèm, ưu tiên hai bản FFmpeg, Qt và eSpeak NG. Ghi riêng điều khoản của PyInstaller và trình biên dịch Inno Setup. Lượt build dùng Inno Setup 6.7.4 và log trình biên dịch ghi chế độ `Non-commercial use only`. [PyInstaller](https://pyinstaller.org/en/stable/license.html) · [Giấy phép Inno Setup](https://jrsoftware.org/files/is/license.txt) · [Thông tin nhà phát hành Inno Setup](https://jrsoftware.org/inno-setup)
3. Chốt giấy phép mã nguồn với chủ dự án sau khi rà soát gói phân phối cuối. Nếu đổi cách cung cấp trọng số hay tệp voice, kiểm tra riêng giấy phép, attribution và phiên bản của tài nguyên sẽ đi kèm.
