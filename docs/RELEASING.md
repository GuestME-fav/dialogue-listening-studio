# Lộ trình phát hành

Mỗi đợt bàn giao gom các thay đổi đã nghiệm thu vào một phiên bản. Các lần build thử trong cùng đợt dùng thư mục riêng và ghi SHA-256 để đối chiếu. Gói bàn giao chốt chứa bộ cài, mã nguồn cùng phiên bản, kết quả kiểm tra và notices tương ứng.

## Windows trước

- Build lại từ nguồn sạch trên Windows x64. Lưu báo cáo kiểm thử, bản ghi phụ thuộc và SHA-256 cùng sản phẩm.
- Nghiệm thu bằng tài khoản Windows thường theo [BUILD_DESKTOP.md](../BUILD_DESKTOP.md), gồm tải mới, chạy offline, lưu WAV/MP3, ghi đè, thoát khi chạy tác vụ, gỡ và cài lại.
- Chủ dự án quyết định cách phân phối và ký bộ cài Windows.
- Xem [các ứng viên Windows và kết quả nghiệm thu cục bộ](WINDOWS_ACCEPTANCE.md).

Gói bàn giao `release/handoff-0.1.5/KokoroListeningStudio-0.1.5-Windows-x64.zip` có SHA-256 `8dbdbbf9555c73616882b1a4a03f27f78e32cf03b794e45c43fd2f7d3ac535c3`. Hồ sơ nghiệm thu và tham chiếu nguồn bổ sung sau bàn giao được cập nhật trong repo. [Nghiệm thu lần dùng đầu](WINDOWS_ACCEPTANCE.md#lần-sử-dụng-đầu-với-cache-trống) · [Tham chiếu nguồn Qt Multimedia và eSpeak](WINDOWS_NOTICES.md#tham-chiếu-mã-nguồn-theo-phiên-bản)

## Chuẩn bị GitHub mã nguồn mở

Tên công khai của ứng dụng là Dialogue Listening Studio. Đích đã xác nhận là `GuestME-fav/kokoro-listening-studio`. README ghi công Kokoro-82M trong phần mô hình và dùng thương hiệu DLS cho phần mềm.

- Mã của dự án dùng [MIT](../LICENSE). Công bố [chính sách dữ liệu](PRIVACY.md), [tham chiếu phụ thuộc](PUBLIC_DEPENDENCIES.md) và [chính sách ký số](SIGNING_WINDOWS.md) cạnh hướng dẫn sử dụng.
- Dùng `python scripts/ci.py source-release --release-root release/source` để tạo ZIP mã nguồn với danh sách tệp được phép. Kiểm tra SHA-256 bên cạnh ZIP và bản kê `SOURCE-MANIFEST.sha256` bên trong. Lần công khai đầu tiên dùng cây mã nguồn đã kiểm tra, đưa thư mục `.tools`, `release`, caches, hiện vật test và dữ liệu người dùng ra ngoài repo công khai.
- Dùng [kiểm kê Windows 0.1.3](WINDOWS_COMPONENTS.md) làm mốc và [hồ sơ notices của ứng viên Windows x64](WINDOWS_NOTICES.md) để hoàn thiện gói cuối. Kiểm tra `ThirdPartyNotices` cạnh EXE sau khi cài, đối chiếu SHA-256 và chốt các mục nguồn tương ứng còn mở. Giữ thông báo model và voice theo đúng cách phân phối.
- Ứng viên phân phối Windows dùng [eSpeak build từ nguồn](../BUILD_DESKTOP.md#build-espeak-ng-từ-nguồn-cho-ứng-viên-phân-phối). Tạo kiểm kê JSON bằng `scripts/inventory_windows.py` cho đúng ZIP gửi ký và tạo lại trên ZIP đã ký. Công bố bản kê, SHA-256 và tham chiếu nguồn với bản phát hành sau nghiệm thu.
- Tạo repo từ thư mục có `pyproject.toml`. Dùng bước kiểm tra dung lượng và danh sách tệp bên dưới trước khi nhập mã nguồn hoặc đính kèm bộ cài.
- Ghi hướng dẫn báo lỗi, cách chạy test và cấu hình hỗ trợ. CI local là đường chạy chính. Workflow `Windows portable QA` chỉ tạo bản kiểm thử.

### Dung lượng repo và tệp phát hành

- **Mã nguồn trong Git.** Dùng danh sách tệp của ZIP nguồn và đối chiếu bằng `git status --short --untracked-files=all` cùng `git diff --cached --stat`. Giữ bộ cài, bản nén, backup, môi trường ảo, cache, trọng số và dữ liệu người dùng ở ngoài Git. GitHub chặn tệp Git thông thường lớn hơn 100 MiB. Dung lượng mã nguồn hiện tại không cần Git LFS. [Giới hạn tệp GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- **Tệp tải cho người dùng.** Ứng viên QA 0.1.6 với eSpeak build tái lập có ZIP portable khoảng 139,5 MiB. Chuẩn bị gói nguồn upstream riêng cho người cần kiểm tra hoặc dựng lại thư viện. Đính kèm bản đã ký và đã kiểm thử vào GitHub Releases, ghi SHA-256 và dẫn tới tag mã nguồn cùng phiên bản. Giới hạn mỗi tệp Release là dưới 2 GiB. [Nghiệm thu DLS 0.1.6](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-với-espeak-build-tái-lập) · [Giới hạn tệp GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases#storage-and-bandwidth-quotas)

### Công cụ và chi phí

Tổng hợp âm thanh bằng CPU cục bộ. Model và giọng Kokoro tải công khai, không cần tài khoản, token hay dịch vụ suy luận trả phí. Build và test chạy bằng `scripts/ci.py` trên máy hiện tại. [Model Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)

PyInstaller tạo bản portable Windows mặc định và là đường build được chuẩn bị cho [ký số miễn phí dành cho mã nguồn mở](SIGNING_WINDOWS.md). Công thức Inno Setup tùy chọn phục vụ kiểm thử bộ cài Windows. Đối chiếu điều kiện thương mại của phiên bản trình biên dịch trước khi chọn dùng để phân phối. Build thử macOS dùng chữ ký ad hoc. Developer ID và notarization thuộc quy trình phân phối riêng của Apple. [Điều kiện Inno Setup](https://jrsoftware.org/inno-setup/order) · [Apple Developer Program](https://developer.apple.com/programs/)

## macOS sau

Tạo ứng viên arm64 trên máy Apple Silicon hoặc runner macOS theo [hướng dẫn build macOS](../BUILD_MACOS.md). Nghiệm thu ở mức CPU trước. Chốt macOS tối thiểu, ký và notarization sau khi kiểm thử nền tảng.
