# Build thử Dialogue Listening Studio cho macOS Apple Silicon

Công thức build và workflow này được chuẩn bị từ Windows. Cần chạy trên một máy Apple Silicon hoặc runner macOS arm64 để xác minh runtime và tạo `.app`. Baseline của workflow là macOS 15 và Python 3.11 arm64. Máy thử cục bộ cần các công cụ dòng lệnh của Xcode.

## Kiểm tra máy trước khi cài phụ thuộc

Trên máy Mac dự kiến dùng để build, chạy các lệnh chỉ đọc sau từ thư mục dự án.

```bash
uname -m
sw_vers -productVersion
sysctl hw.logicalcpu hw.memsize
df -h . "${TMPDIR:-/tmp}"
xcode-select -p
python3.11 -c 'import platform, sys; print(platform.machine(), sys.version.split()[0])'
```

Xác nhận hệ điều hành và Python đều báo `arm64`. Kiểm tra dung lượng trống trên ổ chứa checkout, thư mục tạm và ổ sẽ dùng cho `--build-root` nếu đặt riêng. Lượt build đầu cần chỗ cho venv, cache model, thư mục build, bundle và ZIP. Khi thiếu công cụ, cài Python 3.11 arm64 hoặc Xcode Command Line Tools tương ứng rồi kiểm tra lại. Để chạy macOS ảo theo hướng dẫn Apple, máy chủ cần Apple Silicon. [Apple Virtualization](https://developer.apple.com/documentation/virtualization/running-macos-in-a-virtual-machine-on-apple-silicon)

## Build trên macOS

Nếu chuyển từ Windows, dùng ZIP mã nguồn cùng phiên bản và tệp SHA-256 đi kèm. Chạy `shasum -a 256 -c SHA256.txt` trong thư mục chứa gói nguồn. Nếu lấy ZIP nguồn từ gói bàn giao, dùng `source-SHA256.txt` cho bước này. Sau khi giải nén, mở thư mục chứa `pyproject.toml`. Build trực tiếp trên Mac dùng CI local của repo.

```bash
python3.11 scripts/ci.py build
```

Lệnh này dùng chung với workflow GitHub và gọi `packaging/macos/build.sh` bằng Python 3.11 đang chạy. Script tạo venv theo nền tảng, dùng ràng buộc từ `packaging/macos/requirements-arm64.txt`, kiểm tra Ruff, Qt, FFmpeg và Kokoro/eSpeak thật trước khi đóng gói. Lần đầu cần mạng để tải gói, model và voice, sau đó script chạy lại test tích hợp ở chế độ offline. Dùng `--build-root` để đổi thư mục trung gian và `--release-root` để đổi thư mục kết quả. Khi gọi trực tiếp recipe Bash, có thể đặt `PYTHON`, `KOKORO_BUILD_ROOT` và `KOKORO_RELEASE_ROOT`.

Mô hình spaCy dùng wheel riêng có SHA-256. Kiểm tra giải phụ thuộc và runtime trên máy Mac trước khi chốt phiên bản hệ điều hành tối thiểu. [Tệp PyPI của eSpeak NG](https://pypi.org/project/espeakng-loader/0.2.4/#files) · [Tệp PyPI của FFmpeg](https://pypi.org/project/imageio-ffmpeg/0.8.1/#files)

PyInstaller tạo `Dialogue Listening Studio.app`. Script xác nhận executable là arm64, kiểm tra chữ ký ad hoc, kiểm tra app khởi tạo phiên âm thanh và nén bằng `ditto` để giữ cấu trúc bundle. Kết quả mặc định nằm ở `release/macos-arm64/`, gồm ZIP, SHA-256 và phiên bản phụ thuộc thực tế. Khi repo có trên GitHub, workflow **macOS Apple Silicon candidate** có thể được chạy thủ công trên runner `macos-15`. Wheel ONNX Runtime cho Python 3.11 arm64 yêu cầu macOS 14 trở lên. [Wheel ONNX Runtime](https://pypi.org/project/onnxruntime/1.32.0/#files) · [PyInstaller macOS](https://pyinstaller.org/en/stable/feature-notes.html#macos-multi-arch-support)

## Nghiệm thu trên máy Mac

Mở app từ Finder, tạo hội thoại US/UK, nghe, tua bằng chuột và bàn phím, rồi lưu WAV và MP3 vào đường dẫn Unicode. Chạy lại với giọng đã tải khi ngắt mạng. Kiểm tra cache eSpeak, log ở `~/Library/Logs/KokoroListeningStudio/` và việc dọn âm thanh tạm sau khi đóng. Chốt phiên bản macOS tối thiểu theo các máy đã thử.

ZIP này phục vụ nghiệm thu. Phát hành ngoài App Store là mốc riêng có Developer ID, notarization và kiểm thử sản phẩm phân phối trên máy sạch. [Apple Developer](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution/)

## Dùng runner macOS từ máy Windows

1. Giải nén gói nguồn cùng phiên bản, rồi đưa nội dung thư mục chứa `pyproject.toml` lên nhánh mặc định của repo GitHub riêng tư. Giữ thư mục `.github/workflows/` trong repo.
2. Trong **Actions**, chọn **macOS Apple Silicon candidate** rồi bấm **Run workflow**. Cần quyền ghi vào repo để chạy workflow thủ công. [GitHub Docs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
3. Khi job thành công, tải artifact `Kokoro-Listening-Studio-macOS-arm64`. Dùng `SHA256.txt` để đối chiếu tệp ZIP chứa `.app`. Tệp `validated-environment.txt` ghi phiên bản phụ thuộc thực tế trên runner.
