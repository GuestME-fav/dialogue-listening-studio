# Phát triển Dialogue Listening Studio

## Kiến trúc

```mermaid
flowchart TD
    Qt[Desktop Qt] --> Core[Dịch vụ tạo bài nghe]
    Web[Gradio cục bộ] --> Core
    Qt --> Runtime[Kokoro, FFmpeg, lưu trữ phiên]
    Web --> Runtime
    Runtime --> Core
    Windows[PyInstaller] --> Qt
```

| Vị trí | Trách nhiệm |
| --- | --- |
| `desktop.py`, `app.py` | Hai lệnh khởi chạy từ mã nguồn. |
| `src/kokoro_studio/core/` | Parser, danh sách giọng, dịch vụ tạo bài nghe, ghép và ghi WAV. Nhận hàm tổng hợp qua tham số để chạy test offline. |
| `src/kokoro_studio/runtime/` | Kokoro, cache eSpeak, FFmpeg, đường dẫn theo hệ điều hành và phiên âm thanh. |
| `src/kokoro_studio/ui/` | Giao diện Qt, vòng đời worker và giao diện Gradio tùy chọn. Desktop cài Qt Essentials và Addons để dùng Widgets và Multimedia. |
| `packaging/`, `.github/workflows/` | Cách build và kiểm tra tự động. |
| `pyproject.toml` | Metadata dự án, phụ thuộc, cấu hình Ruff và pytest. |

`core` dùng thư viện chuẩn và NumPy. `runtime` và `ui` gọi `core`. Dịch vụ tạo WAV mono 24 kHz PCM 16-bit trong thư mục phiên bằng `wave`. SoundFile được dùng trong một số bài kiểm thử để đối chiếu đầu ra. Tốc độ `0.7–1.2` được truyền vào engine, khoảng nghỉ `0–3` giây được chèn khi ghép. Một vai trên Desktop có thể nhập văn bản thường. Khi có nhãn trùng tên vai, parser áp dụng định dạng hội thoại cho cả văn bản. Gradio giữ yêu cầu nhập nhãn. Tên phân biệt hoa thường.

Anh-Mỹ và Anh-Anh dùng chung một phiên ONNX Runtime CPU. Misaki và eSpeak chuyển văn bản thành phiên âm. Runtime chia phiên âm thành đoạn tối đa 510 ký hiệu và tổng hợp mỗi đoạn bằng vector của giọng đã chọn. Tệp model và giọng có revision và SHA-256 ghim. Cache đầy đủ cho phép chạy offline. [Luồng dữ liệu](PRIVACY.md)

Tên hiển thị dùng `src/kokoro_studio/branding.py`. Logo DLS dùng cùng thiết kế trên Qt, Gradio và các gói build. Tái tạo PNG, ICO và ICNS bằng `python scripts/generate_studio_icons.py` trong môi trường có Pillow.

Với kịch bản nhiều lượt, ứng dụng ghi từng lượt vào WAV tạm rồi công bố tệp sau lượt cuối. Nếu một lượt lỗi, file đang ghi được dọn và bản trước đó vẫn nghe được. Khi tạo thành công, Desktop chuyển bản xem trước và dọn WAV cùng MP3 tạm của bản trước. Nếu Qt còn khóa tệp, ứng dụng thử xóa lại khi đóng. Gradio chuyển PCM WAV đã tạo tới trình phát cục bộ bằng dữ liệu tệp, bỏ bước dò codec của Gradio. Lưu MP3 chuyển đổi khi cần. Tệp người dùng được ghi qua file tạm trong thư mục đích. Qt dùng một worker nền mỗi tác vụ và cập nhật widget qua signal.

## Kiểm tra và test

### Chạy CI trên máy của bạn

Mở thư mục chứa `pyproject.toml` và dùng Python 3.11 để chạy job cần thiết.

```text
python scripts/ci.py check
python scripts/ci.py interfaces
python scripts/ci.py build
```

| Job | Đầu ra và điều kiện |
| --- | --- |
| `check` | Tạo venv kiểm tra, cài `dev`, chạy Ruff, pytest offline và kiểm tra checkpoint. |
| `interfaces` | Tạo venv giao diện, kiểm tra Qt, FFmpeg, Gradio và ghi `.build/local-ci/interface-tests.xml`. Dùng `--report` để chọn tệp khác. |
| `build` | Chạy recipe đóng gói tương ứng với hệ điều hành. Xem [Windows x64](../BUILD_DESKTOP.md) và [macOS arm64](../BUILD_MACOS.md). |
| `source-release` | Tạo ZIP mã nguồn với danh sách tệp cho phép, bảng SHA-256 trong ZIP và SHA-256 của cả ZIP. Dùng `--release-root` để chọn thư mục khác. |
| `windows-signing-input` | Kiểm tra payload eSpeak build từ nguồn và tạo ZIP portable, bản kê, SHA-256 trong thư mục đầu ra mới. [Cách dùng](../BUILD_DESKTOP.md#build-espeak-ng-từ-nguồn-cho-ứng-viên-phân-phối) |

Trên Windows có thể dùng `py -3.11` thay cho `python`. Hai job test dùng venv riêng trong `%TEMP%\kokoro-ci-<mã-checkout>\` trên Windows và `.build/local-ci/` trên macOS. Dùng `--work-dir` để chọn thư mục khác có quyền ghi. Chạy từng job theo thứ tự khi dùng chung thư mục làm việc. Bước cài phụ thuộc có thể cần Internet. Các lệnh chạy ngay trên máy hiện tại và dùng cùng điểm vào với workflow GitHub Actions.

### Chạy riêng từng nhóm test

Trong venv Python 3.11, cài `python -m pip install -e ".[dev]"` rồi chạy các lệnh tương ứng với phần vừa sửa.

| Lệnh | Phạm vi và điều kiện |
| --- | --- |
| `python scripts/check.py` | Ruff lint, định dạng, test offline và cấu trúc checkpoint. |
| `python -m pytest -q -m gui` | Cài thêm `python -m pip install -e ".[desktop,dev]"`. Kiểm tra Qt offscreen và FFmpeg thật với đường dẫn Unicode. |
| `python -m pytest -q -m legacy` | Cài thêm `python -m pip install -e ".[legacy,dev]"`. Test lượt thoại, tải và sự kiện Gradio. |
| `python -m pytest -q -m integration` | Cài `speech` và `requirements-model-en.txt`. Dùng eSpeak/Kokoro thật, tải model/voice ở lần đầu. |
| `python -m pytest -q -m "gui or legacy"` | Chạy cả hai nhóm giao diện trong môi trường đã cài các extra tương ứng. |

Để nghiệm thu bằng cache riêng, đặt `HF_HUB_CACHE` và `KOKORO_ESPEAK_DATA_DIR` vào các thư mục thử trước khi chạy Python. Chạy test tích hợp với `HF_HUB_OFFLINE=1` sau khi nạp model và các giọng Heart, George. Bài hồi quy cache chặn các lời gọi tải của Kokoro để kiểm tra đường đọc cache ngay từ lần tạo đầu của tiến trình. Khi sửa, thêm test tái hiện lỗi cụ thể nếu bộ hiện tại bỏ sót. Với giao diện hoặc installer, kiểm tra hành trình người dùng trong [hướng dẫn build](../BUILD_DESKTOP.md).

Workflow `Repository checks` chạy kiểm tra offline trên Windows x64 và macOS arm64. Job Windows kiểm tra thêm Qt/FFmpeg và Gradio. Ruff tự gắn annotation theo file và dòng trên GitHub, script ghi pass/fail vào Actions Summary, pytest giao diện xuất JUnit XML. Các báo cáo dùng quyền đọc của workflow. Khi có lỗi, mở annotation hoặc log rồi chạy lại bài tương ứng. [GitHub Actions workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)

## Comment và review

- Viết comment ngắn cạnh đoạn liên quan. Ưu tiên giải thích điều kiện khó thấy trong code, ví dụ Misaki gán đường dẫn eSpeak khi import, rồi bộ phiên âm cần chuyển sang cache đã xác minh. Với quy tắc lâu dài, dùng docstring hoặc tài liệu kiến trúc.
- Chọn tên dễ đọc. Xóa code bị comment vì Ruff kiểm tra trường hợp nhận diện được qua `ERA001`. `TODO` nên trỏ đến issue hoặc mốc cụ thể và ghi điều kiện hoàn thành. Nếu phải tắt một kiểm tra cục bộ, ghi lý do và mã kiểm tra cạnh đoạn liên quan.
- Khi review, chỉ ra file, dòng, điều kiện tái hiện và hậu quả. Đề xuất sửa hoặc bài test. Ruff kiểm tra cú pháp, import, định dạng và code bị comment. Người review kiểm tra ý nghĩa và độ chính xác của comment.
- `python -m ruff check --fix src tests scripts desktop.py app.py` sửa các lỗi Ruff hỗ trợ tự sửa. `python -m ruff format src tests scripts desktop.py app.py` định dạng lại. Xem diff, rồi chạy `python scripts/check.py`.

## macOS Apple Silicon

Bắt đầu từ cùng package sau khi Windows đạt nghiệm thu. Trên máy Apple Silicon, dùng Python 3.11 native, xác nhận `python -c "import platform; print(platform.machine())"` trả `arm64`. Cài phụ thuộc trong môi trường macOS sạch rồi chạy offline, Qt và Kokoro thật. Dùng CPU làm mốc trước khi thử MPS. Kiểm tra multimedia Qt, xuất Unicode, dữ liệu eSpeak và FFmpeg đóng gói. [espeakng-loader hỗ trợ macOS arm64](https://github.com/thewh1teagle/espeakng-loader#platforms)

Recipe trong `packaging/macos/` và workflow thủ công dựng ứng viên arm64 từ cùng mã nguồn. Tệp phụ thuộc Mac giữ các phiên bản đã dùng ở Windows trong phạm vi đã đối chiếu wheel tương ứng. Cần nghiệm thu trên máy arm64 và chốt phiên bản macOS tối thiểu theo kết quả. Ký Developer ID, notarization và đóng gói DMG thuộc mốc phát hành. [Hướng dẫn build macOS](../BUILD_MACOS.md)
