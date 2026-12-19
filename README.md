# Dialogue Listening Studio

Dialogue Listening Studio là dự án độc lập dùng mô hình Kokoro-82M để tạo bài nghe tiếng Anh trên máy của bạn. Nhập văn bản hoặc hội thoại tối đa bốn vai, chọn giọng Anh-Mỹ hoặc Anh-Anh, chỉnh tốc độ và khoảng nghỉ, nghe thử rồi lưu WAV hoặc MP3. Lộ trình ưu tiên Windows x64, sau đó phát triển macOS Apple Silicon từ cùng mã nguồn. [Nguồn mô hình](https://huggingface.co/hexgrad/Kokoro-82M)

## Chạy Desktop từ mã nguồn trên Windows

Cài Python 3.11 x64. Mở PowerShell tại thư mục chứa `pyproject.toml`. Đặt thư mục dự án ở đường dẫn ngắn nếu gặp lỗi đường dẫn khi cài hoặc chạy phụ thuộc.

```powershell
py -3.11 -m venv .venv-dev
.\.venv-dev\Scripts\python.exe -m pip install --constraint requirements-lock-windows.txt -r requirements-desktop.txt
.\.venv-dev\Scripts\python.exe desktop.py
```

Nếu Python 3.11 đã có trong PATH nhưng thiếu Python Launcher `py`, dùng `python -m venv .venv-dev` sau khi chạy `python --version`. Lần đầu tổng hợp cần Internet để tải mô hình Kokoro ONNX khoảng 326 MB và khoảng 0,5 MB cho mỗi giọng được chọn. Sau đó có thể tạo bài nghe offline bằng các giọng đã tải. WAV chạy ngay. Muốn lưu MP3 từ bản mã nguồn, đặt FFmpeg có `libmp3lame` trên PATH.

## Nhập và xuất âm thanh

```text
Rosy: Hello, Emily! How was your trip?
Emily: It was great. I bought a blue bag.
Rosy: That sounds nice!
```

Desktop chấp nhận đoạn văn không nhãn khi chỉ cấu hình một vai. Với hội thoại, tên vai phải khớp cả chữ hoa và chữ thường. Có thể dùng dạng Markdown `**Rosy:**`. Dòng nối tiếp không nhãn được ghép vào lượt trước. WAV nghe thử là mono 24 kHz trong thư mục phiên. Chọn **Lưu WAV** hoặc **Lưu MP3** để giữ bản kết quả. MP3 192 kbps chỉ được chuyển khi yêu cầu lưu.

Nếu đang offline và một giọng chưa nằm trong cache, chọn giọng đã tải rồi bấm **Tạo âm thanh** lại. Khi chưa có mô hình Kokoro hoặc muốn tải một giọng mới, kết nối Internet trước khi tạo.

Trên Windows, eSpeak NG dùng cache ASCII có quyền ghi, theo thứ tự `LOCALAPPDATA`, `PROGRAMDATA` rồi thư mục tạm. Có thể đặt `KOKORO_ESPEAK_DATA_DIR` thành **thư mục gốc của cache**, ví dụ `C:\KokoroCache`. Ứng dụng tạo các thư mục dữ liệu con và kiểm tra manifest SHA-256. Log Desktop trên Windows nằm ở `%LOCALAPPDATA%\KokoroListeningStudio\logs\`.

Giao diện Gradio cục bộ vẫn chạy bằng `python app.py` sau khi cài `requirements.txt`. Nó mở ở `127.0.0.1:7860`, yêu cầu nhãn nhân vật trong kịch bản và dùng FFmpeg cục bộ để lưu MP3.

## Quyền riêng tư, giấy phép và ký số

Văn bản, xử lý giọng và âm thanh nằm trên máy chạy ứng dụng. Xem [luồng dữ liệu và kết nối mạng](docs/PRIVACY.md). Mã của dự án dùng [MIT](LICENSE). Các mô hình và thư viện có [giấy phép và nguồn riêng](docs/PUBLIC_DEPENDENCIES.md). Xem trạng thái [ký số Windows](docs/SIGNING_WINDOWS.md) trước khi chạy một tệp tải xuống.

## Phát triển và phát hành

- [Chạy CI local](docs/DEVELOPMENT.md#chạy-ci-trên-máy-của-bạn) bằng `python scripts/ci.py check`, `interfaces` hoặc `build` trên máy có Python 3.11.
- [Phát triển và kiểm thử](docs/DEVELOPMENT.md) trình bày kiến trúc, lệnh kiểm tra và mốc macOS arm64.
- [Build Windows](BUILD_DESKTOP.md) hướng dẫn tạo bản portable và bộ cài.
- [Build thử macOS](BUILD_MACOS.md) hướng dẫn kiểm tra và đóng gói trên Apple Silicon.
- [Audit kỹ thuật](docs/AUDIT.md) ghi phát hiện và các bước còn phải nghiệm thu.
- [Checkpoint](CHECKPOINT.md) ghi trạng thái hiện tại. [AGENTS.md](AGENTS.md) hướng dẫn trợ lý AI và cộng tác trong repo.
- [Lộ trình phát hành](docs/RELEASING.md) ghi các việc trước khi đưa dự án lên GitHub công khai.
