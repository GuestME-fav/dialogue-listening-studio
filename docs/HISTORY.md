# Lịch sử kỹ thuật

## 2026-12-20 · Công khai repo GitHub

- Chủ dự án chuyển `GuestME-fav/kokoro-listening-studio` sang Public. Đã kiểm tra bằng API GitHub không đăng nhập rằng repo và commit trên `main` truy cập được. Chuẩn bị preview Windows x64 với bản portable đã nghiệm thu, mã nguồn, danh sách thành phần và SHA-256.
- Đăng `v0.1.6-preview` dạng pre-release. Tag trỏ tới commit `3fac8113d14a09de01c6af7a75d5ef9d67247135` và hai lượt gọi API từ GitHub xác nhận SHA-256 của cả bảy tệp đính kèm. [Bản phát hành](https://github.com/GuestME-fav/kokoro-listening-studio/releases/tag/v0.1.6-preview)

## 2026-12-19 · Nghiệm thu tải lần đầu trên bản portable 0.1.6

- Dùng VM Windows 11 với cache mới và đúng SHA-256 của ZIP đầu vào ký. Xác minh chuyển hướng từ URL model đã ghim tới CDN chính thức. Lượt thử ghi nhận đúng bốn tệp, kiểm tra SHA-256 từng tệp và xuất WAV/MP3. Ngắt NAT, mở lại chương trình và đối chiếu WAV có cùng SHA-256. [Nghiệm thu 0.1.6](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-với-espeak-build-tái-lập)

## 2026-12-19 · Tái lập eSpeak và chuẩn bị đầu vào ký Windows

- Build hai lần cùng nguồn và toolchain phát hiện chín từ điển eSpeak có thứ tự byte khác nhau, trong khi DLL và từ điển tiếng Anh trùng SHA-256. Sửa bộ so sánh trong công cụ biên dịch để giữ thứ tự nguồn cho nhóm trùng tên. Hai build độc lập sau sửa trùng SHA-256 ở cả 365 tệp payload.
- Thêm job `windows-signing-input` kiểm tra giấy phép và hồ sơ eSpeak khi đóng ZIP. Cấu hình SignPath qua kiểm tra lược đồ chính thức và trùng metadata EXE. Hồ sơ nghiệm thu kiểm tra cả ZIP chứa các tệp eSpeak đã tái lập. [Nghiệm thu 0.1.6](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-với-espeak-build-tái-lập)

## 2026-12-19 · Kiểm kê gói Windows 0.1.6 trước khi công khai

- Build lại Windows với giấy phép MIT cạnh EXE và tệp giấy phép PyInstaller, num2words. Đối chiếu 85 tệp Python có thể thay thế của num2words và phonemizer-fork với gói nguồn đúng phiên bản. Loại HF Xet khỏi bản đóng gói Windows.
- Tạo gói gồm 13 kho lưu trữ nguồn đã đối chiếu SHA-256 cho hai thư viện Python, PyInstaller, Qt, PySide, eSpeak NG và các thư viện toolchain liên kết tĩnh. VM ngắt mạng thử hội thoại có số, xuất WAV/MP3, kiểm tra 4.086 tệp sau khi cài và đối chiếu tệp xuất sau khi gỡ. [Nghiệm thu Windows](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-với-giấy-phép-và-nguồn-thư-viện-đi-kèm)

## 2026-12-19 · Dialogue Listening Studio và Kokoro ONNX

- Đổi tên hiển thị trên web, Desktop và bộ cài thành Dialogue Listening Studio. Tạo logo chữ lồng DLS, dùng favicon trên Gradio và tài nguyên icon bản native. Giữ định danh ứng dụng, thư mục cài mặc định và thư mục cache cũ để nhận diện bản đã cài.
- Dùng ONNX Runtime CPU và ghim revision, SHA-256 của mô hình, bảng phiên âm và 11 voice profile. Dùng Misaki cùng eSpeak để phiên âm. CI local kiểm tra giấy phép, nguồn của ba tệp native Windows và loại các thư viện từ PyTorch cùng oneMKL.
- Từ ZIP nguồn, tạo bản portable 0.1.6 và bộ cài thử nghiệm. VM ngắt mạng chạy đúng ZIP, kiểm tra mô-đun ONNX Runtime thực sự nạp, phát và xuất WAV/MP3, bảo toàn cache từ bản trước. Kiểm tra tên, logo trên trình cài và 4.028 tệp sau khi cài. Gỡ app và đối chiếu hai tệp xuất vẫn nguyên vẹn. [Nghiệm thu DLS 0.1.6](WINDOWS_ACCEPTANCE.md#dialogue-listening-studio-016-với-kokoro-onnx)
- Đưa 162 tệp theo danh sách của ZIP nguồn lên repo GitHub đã xác nhận. GitHub trả đúng checksum cây tệp trước khi cập nhật main theo kiểu fast-forward. Repo vẫn ở chế độ Private và không có lượt Actions tự chạy khi cập nhật main.

## 2026-12-19 · Build Qt 6.12.1 và thử Kokoro ONNX

- Áp dụng lock Qt 6.12.1, kiểm tra hash của 43 tệp native và đưa 46 mục ghi công vào notices. Thêm bước tạo wheel NumPy dùng CRT hệ thống, giữ nguyên mã thực thi và OpenBLAS. Từ ZIP nguồn, kiểm tra bằng chính các tệp giấy phép có trong ZIP. VM ngắt mạng nghiệm thu bản portable mới và xác nhận vẫn phát WAV khi báo lỗi nhập rỗng. [Nghiệm thu Qt 6.12.1](WINDOWS_ACCEPTANCE.md#bản-qa-016-với-qt-6121-và-crt-hệ-thống)
- Cấu hình build của PyTorch Windows xác nhận có Intel oneMKL. Chạy thử Kokoro ONNX với CPU, Misaki và eSpeak trong venv đã bỏ PyTorch và plugin spaCy phụ thuộc PyTorch. Đủ 11 giọng ra âm thanh, mẫu hội thoại hai giọng xuất WAV/MP3 và tốc độ 0.7 dài hơn 1.2 với cùng đầu vào. [Hồ sơ bộ suy luận](WINDOWS_NOTICES.md#numpy-và-bộ-suy-luận-windows)

## 2026-12-19 · Build eSpeak từ nguồn cho portable 0.1.6

- CI local nhận payload eSpeak tự build, đối chiếu toàn bộ tệp trước và sau đóng gói, và dùng cache mới theo hồ sơ build. Trong VM ngắt card mạng, Desktop nạp đúng SHA-256 của DLL, tạo hội thoại rồi phát và xuất WAV/MP3. Thu giấy phép cho các thư viện MinGW liên kết tĩnh và thêm công cụ kiểm kê ZIP. [Nghiệm thu eSpeak](WINDOWS_ACCEPTANCE.md#ứng-viên-portable-016-với-espeak-build-từ-nguồn)
- Với Qt 6.12.0, 43 tệp native khớp wheel và 34 tệp khớp thêm SDK. Kiểm tra ba wheel Qt 6.12.1 có SBOM và chạy bốn bài GUI với Qt mới trong môi trường tách biệt. Thay đồng thời 43 tệp trên bản sao portable bằng wheel 6.12.1, kiểm tra DLL thực sự nạp và phát/xuất âm thanh trong VM ngắt mạng.
- Smoke test từ ZIP phát hiện Gradio gọi `ffprobe` khi máy chỉ có `ffmpeg`, dù WAV đã đúng chuẩn PCM. Giao diện chuyển tệp WAV đã tạo thẳng tới trình phát. Desktop dùng hai gói Qt cần thiết để cài từ nguồn, giảm phụ thuộc từ gói PySide6 tổng hợp.

## 2026-12-19 · Chuẩn bị mã nguồn MIT 0.1.6 và ứng viên ký Windows

- Ghim revision Kokoro và chỉ tải tài nguyên công khai qua HTTPS. Tắt telemetry, chia sẻ Gradio và phông mạng. Dùng `wave` để ghi PCM. Bản portable Windows dùng Media Foundation và chuyển MP3 bằng FFmpeg cài riêng. Build kiểm tra loại libsndfile, Mesa và hai thành phần FFmpeg từng đóng gói theo Windows.
- Đối chiếu mã Python của loader eSpeak với commit upstream có MIT. Tạo ZIP nguồn và danh sách SHA-256. Kiểm tra từ cache trống với đúng bốn tài nguyên Hugging Face, lượt tạo qua loopback bằng mã giải nén từ ZIP và bản portable trong VM ngắt mạng. Chuẩn bị chính sách Authenticode miễn phí. [Nghiệm thu 0.1.6](WINDOWS_ACCEPTANCE.md#ứng-viên-portable-016-cho-đợt-chuẩn-bị-công-khai)

## 2026-12-19 · Khép nghiệm thu nội bộ ứng viên Windows

- Dùng đúng ứng viên đã nghiệm thu cài mới để nâng cấp tại chỗ từ bộ 0.1.5 đã bàn giao trong VM ngắt mạng. Setup dọn 12 DLL CRT cũ và 477 tệp sau cài khớp bản portable. Desktop vượt qua hủy lưu, từ chối và đồng ý ghi đè cho WAV/MP3, cùng lỗi văn bản rỗng. Sau khi trình gỡ hoàn tất dọn thư mục cài, 7 hash dữ liệu ban đầu và 2 hash bản xuất mới vẫn khớp. Đối chiếu 418 tệp native và 18 gói nguồn đã lưu. [Nghiệm thu nâng cấp](WINDOWS_ACCEPTANCE.md#nâng-cấp-tại-chỗ-và-xử-lý-lỗi-desktop)

## 2026-12-19 · Nghiệm thu bộ cài thử sau sửa luồng âm thanh Windows

- Build qua CI local trong thư mục QA riêng với phụ thuộc đã xác minh. Trên VC Runtime 14.52 trong bản sao Windows sạch, cài theo người dùng, tải model từ cache trống, tạo lại và xác nhận dọn hai tệp tạm của bài trước. Ngắt cáp NAT, mở lại và xuất WAV/MP3 Unicode khi offline. Đối chiếu bảy hash dữ liệu qua lượt offline và gỡ. Lưu kết quả khắc phục NAT và hộp thoại OneDrive trong hồ sơ QA. Bản sao đã tắt và danh sách snapshot gốc khớp. [Báo cáo nghiệm thu](WINDOWS_ACCEPTANCE.md#ứng-viên-ổn-định-tạo-và-xuất-âm-thanh-ngày-2026-12-19)

## 2026-12-17 · Ổn định tạo và xuất âm thanh từ mã nguồn Windows

- Tái hiện hai lỗi. Kokoro gọi hàm tải dù model và voice đã có trong cache. Desktop giữ WAV/MP3 tạm của bài đã thay thế đến khi đóng. Runtime ưu tiên cấu hình và trọng số cùng snapshot và đọc voice từ cache. Desktop chuyển nguồn phát trước khi dọn tệp cũ. Nếu lần tạo mới lỗi, bản xem trước trước đó vẫn dùng được.
- Chạy `python scripts/ci.py check` và `python scripts/ci.py interfaces` với venv sẵn có và thư mục tạm riêng. Đạt 22 bài offline và 7 bài Qt/FFmpeg/Gradio. Đạt 5 bài tích hợp Kokoro/eSpeak với cache riêng và Hub offline. Kiểm tra hồi quy chặn lời gọi tải model/voice từ lần tạo đầu tiên của tiến trình. Cảnh báo của PyTorch/Misaki vẫn xuất hiện trong bài tích hợp.
- Thử Desktop Qt offscreen với Kokoro Heart và George. Hai bản WAV/MP3 tên Unicode giải mã được 124.200 mẫu ở 24 kHz. SHA-256 không đổi sau khi tạo bài khác và thoát. Lượt này nghiệm thu từ mã nguồn và cache đã nạp trên Windows. Lần tải đầu qua mạng, nghe trên thiết bị thật, EXE mới và macOS nằm ngoài lượt thử. SHA-256 của bộ cài đã chốt và gói bàn giao khớp hồ sơ. [Hướng dẫn nghiệm thu](../BUILD_DESKTOP.md)

## 2026-12-17 · Rà nguồn native của ứng viên Windows NumPy MSVC

- Đối chiếu 418 tệp với wheel, truy ngược 40 nhị phân Qt về SDK Windows x64 6.12.0 và xác định Mesa 11.2.2 cùng LLVM 3.6.2 trong trình dựng Qt. Bổ sung giấy phép, ghi công theo SBOM và tham chiếu nguồn vào quy trình staging. Bản portable riêng có 74 tệp thông báo, giữ SHA-256 của 9.107 tệp ứng dụng. Các khoảng trống giấy phép wrapper và nguồn build được ghi trong hồ sơ phát hành. [Đối chiếu nguồn native](WINDOWS_NOTICES.md#rà-nguồn-native-của-ứng-viên-numpy-msvc)

## 2026-12-17 · Xác minh ngưỡng CRT và lần dùng đầu của ứng viên NumPy MSVC

- Đối chiếu PE của 10 gói Redistributable ký bởi Microsoft. VM với 14.36 thiếu `VCRUNTIME140_THREADS.dll` và Setup từ chối. VM với 14.38.33135 tải model và hai voice từ cache trống, xuất WAV/MP3 rồi tổng hợp lại khi ngắt mạng. Dòng 14.52 trở lên vẫn là ngưỡng hướng dẫn phát hành vì ứng viên có mô-đun link bằng 14.52. Lỗi DNS ở lượt đầu được khoanh vùng vào NAT của bản sao thử. [Hồ sơ ngưỡng CRT](WINDOWS_ACCEPTANCE.md#ngưỡng-visual-c-runtime-và-lần-tải-model-đầu-tiên)

## 2026-12-17 · Nghiệm thu bộ cài thử dùng NumPy MSVC và CRT hệ thống

- Build tách riêng dùng wheel `1klssystemcrt` đã ghim hash. PyInstaller giữ hai mô-đun native và OpenBLAS khớp wheel, Setup mang 37 tệp thông báo. Trên bản sao Windows sạch, xác nhận luồng thiếu CRT, nạp CRT từ `System32`, Kokoro offline, xuất WAV/MP3, nâng cấp dọn 13 DLL cũ và gỡ mà vẫn giữ dữ liệu. Build mặc định vẫn dùng wheel PyPI. [Hồ sơ nghiệm thu](WINDOWS_ACCEPTANCE.md#bộ-cài-thử-dùng-numpy-msvc-và-crt-hệ-thống)

## 2026-12-17 · Thử wheel NumPy MSVC dùng CRT hệ thống

- Dùng delvewheel đổi hai bảng import của wheel NumPy PyPI sang `msvcp140.dll`, giữ hash section thực thi, OpenBLAS và giấy phép. Venv Windows x64 nạp đúng DLL hệ thống và đạt 642 bài FFT/đại số tuyến tính cùng các bài kiểm thử Kokoro. Lưu wheel với build tag riêng để thử gói PyInstaller ở mốc sau. [Hồ sơ wheel thử](WINDOWS_NOTICES.md#thử-wheel-numpy-msvc-dùng-crt-hệ-thống)

## 2026-12-17 · Thử wheel NumPy từ nguồn trên Windows x64

- MinGW-w64 tạo được wheel NumPy 2.4.6 không có DLL Visual C++ đổi tên, dùng OpenBLAS ILP64 trùng wheel PyPI. Các phép đo số và bài thử Kokoro offline đạt. Bộ test FFT và đại số tuyến tính upstream gặp lỗi truy cập bộ nhớ với wheel thử, nên giữ wheel này trong hồ sơ nội bộ và giữ cấu hình đóng gói hiện tại. [Kết quả và giấy phép wheel thử](WINDOWS_NOTICES.md#thử-wheel-numpy-246-với-mingw-w64)

## 2026-12-17 · Chuyển Visual C++ CRT có tên chuẩn sang runtime hệ thống

- Dùng chung danh sách DLL cho PyInstaller và bước kiểm tra trước cài. Windows sạch thiếu runtime dừng với mã 1. Bản sao có runtime 14.52.37025.0 cài theo người dùng và nạp cả bảy DLL chuẩn từ `System32` khi tổng hợp offline. DLL mang tên riêng của NumPy khớp wheel gốc và được giữ lại. Nâng cấp từ gói bàn giao đã dọn 12 bản sao CRT khớp hash. [Nghiệm thu ứng viên](WINDOWS_ACCEPTANCE.md#bộ-cài-thử-dùng-crt-hệ-thống)

## 2026-12-16 · Kèm notices vào bản đóng gói Windows x64

- Thêm bước chép văn bản giấy phép đã xác minh cạnh EXE trong cả bản portable và bộ cài. Đối chiếu đủ 19 tệp qua SHA-256 sau khi cài bằng tài khoản thường, mở Desktop và xác nhận tất cả tệp thông báo được xóa khi gỡ. Ghi lại DLL Visual C++ mang tên riêng mà NumPy yêu cầu để kiểm tra phương án CRT hệ thống. [Nghiệm thu ứng viên](WINDOWS_ACCEPTANCE.md#bộ-cài-thử-kèm-thông-báo-giấy-phép)

## 2026-12-16 · Rà soát notices của ứng viên Windows x64

- Đối chiếu nhị phân với wheel công bố, thư mục đóng gói và log cài Windows, lưu ZIP 208 mục. Gắn DLL libsndfile với submodule đã ghim, lưu giấy phép nguồn PySide/Shiboken và ghi các tệp thông báo còn thiếu trong ứng viên. Kiểm kê 13 DLL CRT vẫn còn trong gói. Bộ cài thử, gói bàn giao và workflow giữ nguyên. [Hồ sơ notices](WINDOWS_NOTICES.md#đối-chiếu-ứng-viên-windows-x64-có-kiểm-tra-runtime)

## 2026-12-16 · Kiểm tra Visual C++ Runtime trước khi cài

- Thêm kiểm tra DLL hệ thống x64 vào bước khởi tạo Setup. Bản sao Windows sạch xác nhận mã thoát 1 và link Microsoft khi thiếu runtime, rồi cài theo người dùng với mã thoát 0 sau khi có runtime. Tạo, phát, xuất âm thanh offline từ cache và gỡ đều đạt. Gói bàn giao 0.1.5, workflow và snapshot gốc được giữ nguyên. [Nghiệm thu bộ cài thử](WINDOWS_ACCEPTANCE.md#bộ-cài-thử-có-kiểm-tra-runtime-x64)

## 2026-12-16 · Nghiệm thu 0.1.5 trên Windows sạch

- Tái hiện `WinError 126` khi tạo âm thanh. Theo import PE từ `shm.dll` qua `torch_cpu.dll` đến `VCRUNTIME140_THREADS.dll` còn thiếu. Sau khi cài Microsoft Visual C++ v14 x64 trong VM, chạy đạt tải model/giọng, WAV/MP3 qua giao diện, phát và tua, tổng hợp khi ngắt card mạng, rồi gỡ và đối chiếu bảy hash. Lưu snapshot Windows sạch với ổ quang trống để tránh VM khởi động lại vào ảnh cài. [Báo cáo Windows sạch](WINDOWS_ACCEPTANCE.md#trên-máy-ảo-windows-sạch)

## 2026-12-16 · Máy ảo Windows sạch sẵn sàng

- Cài VirtualBox Base Package 7.2.24 sau xác nhận UAC và xác minh driver `VBoxSup`. Cài Windows 11 Enterprise Evaluation x64 build 26300.9457 trong VM, khởi động lại máy khách để Guest Additions hoạt động và đối chiếu SHA-256 bộ cài 0.1.5 từ thư mục chỉ đọc. Lưu snapshot `clean-windows-before-kokoro` khi máy khách đã tắt và Kokoro chưa được cài. [Cấu hình và bằng chứng VM](WINDOWS_ACCEPTANCE.md#nghiệm-thu-trước-phát-hành)

## 2026-12-16 · Công thức FFmpeg của Qt trên Windows

- Ghép tag Qt 6.12.0 với script build FFmpeg 9.0.1, xác minh checksum gói mã nguồn FFmpeg và đối chiếu đủ 17 cờ với DLL đã ghi hash trong hồ sơ 0.1.5. Ghi phần còn thiếu để tái lập bản nhị phân. [Bằng chứng cấu hình FFmpeg](WINDOWS_NOTICES.md#cấu-hình-ffmpeg-của-qt-trên-windows-x64)

## 2026-12-16 · Chuẩn bị bằng chứng Windows sạch

- Thêm script PowerShell xác minh bộ cài 0.1.5 và đối chiếu bảy hash cache, tham chiếu revision và tệp xuất qua các mốc online, offline và sau gỡ. Đã thử với bản sao dữ liệu thật và tái hiện lỗi khi thiếu hoặc sửa tệp. Tải và xác minh chữ ký bộ cài VirtualBox cơ sở. Phiên hiện tại cần quyền quản trị Windows để cài driver. [Quy trình thu bằng chứng](../BUILD_DESKTOP.md#thu-bằng-chứng-cho-bộ-cài-015-trên-windows-sạch)

## 2026-12-16 · Dung lượng nhập Git và tệp tải 0.1.5

- Liệt kê bằng Git trong thư mục tạm và xác nhận 52 tệp nguồn, khoảng 210 KB. Bổ sung quy tắc bỏ qua bản nén, trình cài và cache. Ghi cách đưa một ZIP 249,6 MiB vào GitHub Releases khi được phép, dùng đúng SHA-256 đã bàn giao. Tải cấu hình và hai voice Kokoro không dùng token, các hash khớp cache nghiệm thu. [Lộ trình phát hành](RELEASING.md#dung-lượng-repo-và-tệp-phát-hành)

## 2026-12-16 · Tham chiếu nguồn cho Windows 0.1.5

- Xác minh SHA-256 gói mã nguồn Qt Multimedia 6.12.0 và mục ghi công FFmpeg 9.0.1. Đối chiếu DLL eSpeak và toàn bộ 364 tệp dữ liệu giữa tài sản GitHub của nhà phát hành và wheel Windows x64 0.2.4. Ghi lại các bước còn thiếu để xác nhận nguồn tương ứng của bản nhị phân. SHA-256 của bộ cài và ZIP bàn giao khớp bản đã chốt. [Bằng chứng đối chiếu](WINDOWS_NOTICES.md#tham-chiếu-mã-nguồn-theo-phiên-bản)

## 2026-12-16 · Lần dùng đầu Windows 0.1.5

- Dùng lại đúng bộ cài bàn giao và một cache thử trống. Tải model Kokoro cùng Heart và Bella qua giao diện, lưu WAV/MP3 vào đường dẫn Unicode rồi mở lại với `HF_HUB_OFFLINE=1`. Các tệp cache và tệp xuất khớp SHA-256 sau khi gỡ bản thử. [Nghiệm thu lần dùng đầu](WINDOWS_ACCEPTANCE.md#lần-sử-dụng-đầu-với-cache-trống)

## 2026-12-16 · Nâng cấp tại chỗ và gói bàn giao 0.1.5

- Tái hiện 366 tệp của 0.1.3 còn lại sau khi cài đè 0.1.4. Dùng danh sách tên tệp và SHA-256 của bản đã cài để Setup 0.1.5 chỉ dọn các tệp cũ còn khớp. Đã thử đường dẫn liên kết, tệp bị sửa và tệp không có trong danh sách với bộ cài giả lập. [Kết quả Windows](WINDOWS_ACCEPTANCE.md#bộ-cài-015)
- Nghiệm thu cả cài mới lẫn nâng cấp, xác minh SHA-256 của WAV, MP3 và cache sau khi gỡ. Đối chiếu năm DLL FFmpeg Qt, DLL eSpeak NG và 364 tệp dữ liệu ngữ âm với các wheel trên PyPI. [Notices](WINDOWS_NOTICES.md)

## 2026-12-16 · Thu gọn bộ cài Windows 0.1.4

- Loại Qt PDF, Qt Virtual Keyboard và nhóm mô-đun kiểm thử đã xác định khỏi bản Windows. Bộ cài giảm khoảng 3,78 MB, còn 9.118 tệp khớp bản portable. Trên bản cài thử, đã kiểm tra nhập tên nhân vật Unicode, Kokoro offline, phát và tua, lưu WAV/MP3, giải mã MP3, thoát và gỡ bản thử. [Nghiệm thu](WINDOWS_ACCEPTANCE.md#bộ-cài-014)
- Đối chiếu FFmpeg CLI với EXE trong ZIP của Gyan theo SHA-256. Gom thông báo và tệp giấy phép vào gói dự thảo 0.1.4 và tạo gói nguồn cùng phiên bản để mang sang macOS. [Notices dự thảo](WINDOWS_NOTICES.md)

## 2026-12-16 · Kiểm kê thành phần Windows 0.1.3

- Đối chiếu SHA-256 của 9.484 tệp bên trong bản cài với bản portable. Lưu báo cáo JSON theo đúng hash của bộ cài, kèm metadata và phiên bản nhị phân kiểm chứng được.
- Xác nhận FFmpeg dùng khi xuất MP3 báo GPL v3 hoặc mới hơn, còn các DLL của Qt báo LGPL 2.1 hoặc mới hơn. Ghi các plugin Qt PDF, Qt Virtual Keyboard và mô-đun kiểm thử cần xem lại khi thu gọn gói. [Báo cáo thành phần](WINDOWS_COMPONENTS.md)

## 2026-12-16 · Xác nhận ghi đè trên Windows 0.1.3

- Tái hiện ghi đè WAV trên bản cài 0.1.2 trong lần kiểm tra hộp thoại native. Bản 0.1.3 yêu cầu xác nhận trong ứng dụng trước khi thay đường dẫn đã tồn tại trên Windows. Khi chưa được cho phép ghi đè, bước công bố bản xuất giữ tệp xuất hiện đồng thời tại đường dẫn đích.
- Build cục bộ bằng Python và Inno Setup đã có. Qua 33 bài kiểm thử. Trên bộ cài đã đối chiếu SHA-256, thử **No** và **Yes** cho WAV và MP3, lưu tên mới, thoát và gỡ bản thử. [Báo cáo nghiệm thu](WINDOWS_ACCEPTANCE.md)
- Chuẩn bị gói nguồn 0.1.3 đã có `scripts/ci.py`. Xác minh workflow và chạy kiểm tra nguồn sau khi giải nén. Ghi lệnh kiểm tra kiến trúc, RAM, ổ đĩa và công cụ trước khi cài phụ thuộc trên Mac. [Hướng dẫn build macOS](../BUILD_MACOS.md)
- Nghiệm thu nâng cấp tại chỗ từ 0.1.2 lên 0.1.3 trên Windows. Cả hai bản dùng cùng cache để tạo âm thanh offline. Đối chiếu SHA-256 WAV, MP3 và cache qua nâng cấp và gỡ cài. [Kết quả nâng cấp](WINDOWS_ACCEPTANCE.md#nâng-cấp-tại-chỗ-từ-012)

## 2026-12-16 · CI chạy trên máy cá nhân

- Thêm `scripts/ci.py` với ba job `check`, `interfaces` và `build`. Các workflow gọi cùng điểm vào. Trên Windows, script dùng thư mục làm việc ngắn riêng theo checkout trong `%TEMP%` để tránh lỗi đường dẫn dài của phụ thuộc.
- Windows qua Ruff, 21 test offline và 6 test Qt/FFmpeg/Gradio. Báo cáo JUnit nằm ở `.build/local-ci/interface-tests.xml`. Bộ cài 0.1.2 build thành công ở `release/windows-x64/` với SHA-256 `fc07132caac2d124721f841cb472841804c83f9c60d5760178decd93e58c8a3f`. Bản portable đã khởi tạo phiên âm thanh khi chạy offscreen.
- Đã kiểm tra cấu hình workflow, chuyển tiếp đường dẫn vào recipe và cú pháp Bash cho macOS. Kết quả build `.app` vẫn cần máy Apple Silicon hoặc runner macOS arm64. [Chạy CI local](DEVELOPMENT.md#chạy-ci-trên-máy-của-bạn)

## 2026-12-16 · Ổn định tạo bài nghe trên Windows 0.1.2

- Ghi WAV theo lượt thoại vào tệp tạm và chỉ công bố sau khi toàn bộ lời thoại đã tổng hợp thành công. Khi có lỗi ở lượt sau, dọn tệp tạm và giữ bản WAV đã tạo trước đó.
- Phân biệt lỗi tải mô hình với lỗi tải một giọng. Thông báo tiếng Việt nhận diện giọng và hướng dẫn tạo lại bằng giọng đã có trong cache. Chi tiết gốc vẫn được ghi trong log.
- Với bài đo giả lập 60 lượt và khoảng 20 phút âm thanh, đỉnh cấp phát Python đo bằng `tracemalloc` giảm từ 221,1 MiB xuống 4,2 MiB. Hai WAV giả lập có SHA-256 giống nhau. Kokoro thật tạo được bài nghe khoảng 71 giây từ cùng kịch bản 213 từ.
- Bộ cài 0.1.2 đã qua tình huống thiếu giọng Bella, bảo toàn WAV cũ, tạo lại offline, thay đúng nội dung ở tệp đích và gỡ bản cài thử trên máy thật. [Báo cáo nghiệm thu](WINDOWS_ACCEPTANCE.md)
- Chuẩn bị gói nguồn 0.1.2 để nhập vào repo GitHub riêng tư và chạy workflow macOS arm64. Gói gồm mã nguồn, cấu hình, kiểm thử và tài liệu dự án. [Hướng dẫn build macOS](../BUILD_MACOS.md)

## 2026-12-16 · Sửa thanh tua Windows 0.1.1 và chuẩn bị macOS

- Tái hiện phím End di chuyển thanh trượt mà trình phát giữ nguyên vị trí. Đồng bộ thanh trượt và vị trí phát theo hai hướng, chặn phản hồi tín hiệu từ các cập nhật do trình phát phát sinh. Thêm bài Qt dùng WAV thật để bắt lỗi hồi quy bàn phím.
- Build ứng viên Windows x64 0.1.1. Trên bản đã cài, tạo offline với 1, 3 và 4 vai, xác nhận phát tiếp sau khi tua, tạm dừng và dừng về đầu. [Báo cáo nghiệm thu](WINDOWS_ACCEPTANCE.md)
- Kiểm tra phần cứng máy Windows và thành phần chạy VM cài sẵn. Dùng máy thật cho đợt nghiệm thu này vì hiện thiếu hypervisor hoạt động.
- Dùng cùng cấu hình PyInstaller để khai báo bundle macOS arm64. Thêm recipe, ràng buộc phụ thuộc và workflow thủ công. Đã kiểm tra cú pháp, nhánh cấu hình và metadata wheel. [Hướng dẫn build macOS](../BUILD_MACOS.md)

## 2026-12-16 · Bộ cài Windows x64 0.1.0

- Dùng Inno Setup 6.7.4 portable và venv Python mới để build bộ cài từ mã nguồn hiện tại. Tham số `-ReleaseRoot` ghi sản phẩm vào thư mục nghiệm thu riêng.
- Xác nhận người dùng thường có thể cài và gỡ, tạo âm thanh từ cache trống và chạy lại offline, xuất WAV 24 kHz và MP3 qua hộp thoại Windows vào đường dẫn Unicode. Cài lại, chạy offline và dọn lần cuối đều đạt. [Báo cáo nghiệm thu](WINDOWS_ACCEPTANCE.md)
- Mốc tiếp theo là lặp lại nghiệm thu trên Windows sạch trước khi chuyển sang Apple Silicon.

## 2026-12-16 · Chuẩn hóa bản nguồn 0.1.0

- Bản giải nén chứa hai giao diện, bộ cài Windows và sản phẩm build. Hash của bộ cài cũ khớp báo cáo đi kèm. Môi trường `.venv` đi kèm trỏ đến Python trên máy khác. Xem [audit](AUDIT.md) cho phát hiện ban đầu.
- Tổ chức lại thành một package Python. Desktop là điểm vào chính, Gradio dùng cùng dịch vụ tạo audio. Phần nền tảng, model và tiến trình FFmpeg nằm ở lớp runtime.
- Đổi luồng xuất Desktop sang ghi file tạm trước khi thay thế đích. Dọn phiên lỗi theo khả năng và ghi log khi có file đang bị giữ.
- Bộ test gốc chạy được 14 bài offline. Sau khi chuyển package, cả 20 bài offline, 5 bài Qt/FFmpeg và Gradio, và 2 bài Kokoro/eSpeak thật qua trên Windows. Lặp lại hai bài Kokoro với `HF_HUB_OFFLINE=1` đạt. Đường dẫn môi trường lồng sâu gây lỗi mở file trong Transformers, giải quyết bằng venv tại đường dẫn ngắn.
- Build được wheel và bản portable PyInstaller Windows x64. Qua UI Automation, bản portable tạo WAV khoảng 5 giây từ hội thoại mặc định với mạng Hugging Face bị tắt. Phải tải sẵn cả Heart và Bella vào cache. Máy kiểm thử thiếu Inno Setup. Mốc kế tiếp là tạo bộ cài và nghiệm thu trên Windows sạch.
- Kiểm tra cú pháp PowerShell, YAML workflow, quyền chỉ đọc và liên kết tài liệu tại máy. Chạy mô phỏng Actions Summary thành công. Bản giải nén chưa có phiên GitHub Actions để chạy workflow trên runner.
