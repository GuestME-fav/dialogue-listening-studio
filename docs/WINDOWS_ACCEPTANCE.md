# Nghiệm thu Windows x64

## Dialogue Listening Studio 0.1.6 với eSpeak build tái lập

Build từ ZIP nguồn có SHA-256 `2c3488978e5e3f15103104a0b3351519dedc3a5f20d764ceb97f28301f4bac0d`. CI local tạo ZIP portable đầu vào ký số. Bản kê ghi 4.086 tệp, trong đó có 157 tệp native.

| Hiện vật | Dung lượng | SHA-256 |
| --- | ---: | --- |
| ZIP portable đầu vào ký số | 146.284.027 byte | `b792de083f72ccacf2f0787b705fcbc6e86b3c9c39dde17fe88abea2d9fff292` |
| EXE trong ZIP | 19.633.176 byte | `ba47908891dc431c7d3b7dc00d8610b320fc261ab2bd86e9acbfbf2e6abc745b` |
| Bộ cài thử nghiệm | 101.002.130 byte | `99af89452a643a5342dd16ec37f3cb88a3bbabf62e47ec6c60da2288fcdd5e62` |

- Hai build eSpeak từ nguồn đã ghim cho 365 tệp trùng SHA-256, gồm DLL và 364 tệp dữ liệu. Cả 365 tệp trong ZIP khớp với hồ sơ hai build. Kết quả IPA của năm câu thử khớp với bản trước cho từng giọng eSpeak Anh-Mỹ và Anh-Anh.
- Cấu hình XML qua lược đồ chính thức của SignPath. Đường dẫn EXE trong cấu hình khớp đường dẫn trong ZIP. Tên sản phẩm và phiên bản lấy từ metadata của EXE là Dialogue Listening Studio 0.1.6. [Cấu hình ký số](SIGNING_WINDOWS.md)
- Portable trong VM Windows 11 ngắt mạng nạp đúng DLL eSpeak mới, đọc hội thoại hai giọng có số, phát và xuất WAV/MP3. Cả hai tệp xuất có SHA-256 trùng ứng viên trước với cùng đầu vào và giải mã được bằng trình FFmpeg độc lập.
- Bộ cài QA cài đúng 4.086 tệp theo bản kê, tạo shortcut và mở bản đã cài. Gỡ cài đặt giữ nguyên WAV và MP3 đã xuất. EXE portable và bộ cài QA đều đang ở trạng thái chưa ký Authenticode.
- **Tải lần đầu trên đúng bản portable.** Kiểm tra SHA-256 của ZIP và EXE trong VM, tạo cache mới với 0 tệp rồi tổng hợp hội thoại thử. Đối chiếu SHA-256 của bốn tệp tải được gồm mô hình ONNX, bảng phiên âm và hai giọng đã chọn. Log Hugging Face ghi các yêu cầu HTTPS `HEAD` và `GET` không mang token tới `huggingface.co` và CDN `us.aws.cdn.hf.co`. Đã kiểm tra phản hồi chuyển hướng HTTPS từ URL mô hình đã ghim. [Danh sách máy chủ tải chính thức](https://huggingface.co/docs/hub/en/models-downloading#downloading-behind-a-proxy-or-firewall)
- **Mở lại sau khi ngắt NAT.** Ứng dụng đọc được cùng hội thoại bằng cache đã tải. WAV trước và sau ngắt mạng có SHA-256 giống nhau. Log thư viện tải giữ nguyên tập tuyến yêu cầu đã ghi. [Quyền riêng tư](PRIVACY.md)

## Dialogue Listening Studio 0.1.6 với giấy phép và nguồn thư viện đi kèm

CI local build từ ZIP nguồn có SHA-256 `dc1669c98e2213a7971a5ac974880d73543822cb6a3785b0172847d109c16b8e`. Bản portable có 4.086 tệp, gồm 157 tệp native và 101 tệp thông báo trong `ThirdPartyNotices`. Đã đối chiếu từng byte của 62 tệp Python num2words và 23 tệp Python phonemizer với gói nguồn upstream. Hai thư viện nằm ở dạng mã Python trong `_internal`. Gói Windows bỏ Xet, dùng đường tải HTTPS đã cấu hình.

| Hiện vật QA | Dung lượng | SHA-256 |
| --- | ---: | --- |
| Portable ZIP Windows x64 | 147.979.241 byte | `c488aaab31b6e50dd3ccf45ab8a038eb5217d877257ac14fbd7514cdde44139d` |
| EXE trong ZIP | 19.633.176 byte | `c99afb0ae4684249b8a6ae1ac257f4c361c942f92bcbc561fae2b001fddc1025` |
| Bộ cài thử nghiệm | 101.004.033 byte | `d10a083f55442a40b9e5fac07dd58598c2a1c05bb05bfa1d63d4a344bced13b4` |

- CI local qua 23 bài offline và 4 bài GUI. VM Windows ngắt mạng dùng đúng ZIP, kiểm tra 85 tệp mã thư viện và bốn tệp giấy phép, tạo hội thoại có số đếm và số thứ tự bằng hai giọng, phát, tạm dừng, tua và xuất WAV/MP3 vào đường dẫn tiếng Việt. Lần nhập rỗng giữ được bản xem trước. Năm tệp cache bản cũ giữ nguyên SHA-256.
- Bộ cài tương ứng hiển thị logo DLS, tạo shortcut Start Menu và cài đúng 4.086 tệp theo SHA-256 của ZIP portable. Đã mở bản cài và chạy gỡ cài đặt. Hai tệp WAV và MP3 giữ nguyên SHA-256 và giải mã được bằng FFmpeg độc lập.
- Ứng viên còn ở dạng QA chưa ký. Hồ sơ phát hành kèm bản kê của đúng ZIP, checksum và gói 13 kho lưu trữ nguồn upstream đã đối chiếu. [Ký số Windows](SIGNING_WINDOWS.md)

## Dialogue Listening Studio 0.1.6 với Kokoro ONNX

CI local tạo bản portable từ ZIP nguồn có SHA-256 `5f4b757037fd4ff2504262040e1a26ff7e19e4d24aae6ce20a9244fe3d7cef18`. Bản kiểm kê của portable gồm 4.028 tệp, kể cả 99 tệp notices, và 158 tệp native. Bộ build loại PyTorch, oneMKL và DLL runtime OpenMP của Intel. EXE và bộ cài có cùng tên sản phẩm Dialogue Listening Studio và cùng bảy kích thước icon DLS từ 16 đến 256 px.

| Hiện vật QA | Dung lượng | SHA-256 |
| --- | ---: | --- |
| Portable ZIP Windows x64 | 155.453.465 byte | `a1a905ee9cb30e8c557e2dbfa4678742f5ec261ee91ed31b5127478a9dd345df` |
| EXE trong ZIP | 19.949.625 byte | `a6a6683055f00b1db2ae6ea06969cf371e605ec30595817a35a7e08ebb1b5787` |
| Bộ cài thử nghiệm | 103.870.323 byte | `f8f555a2764c6b08deeb98c8faec92f50bed363a0e01e2f953de5f5805a10721` |

- **Mã nguồn.** 23 bài offline, 8 bài GUI và Gradio, 6 bài tích hợp Kokoro/eSpeak đạt. Kiểm tra suy luận thật cho đủ 11 giọng, tốc độ khác nhau và đoạn dài. Khi cache trống, lượt thử yêu cầu đúng mô hình, bảng phiên âm và hai giọng đã chọn. Gradio chạy từ ZIP nguồn trên loopback, hiển thị logo và favicon, tạo WAV và MP3 bằng cache cục bộ.
- **Portable trong VM ngắt mạng.** Nạp đúng Qt 6.12.1, eSpeak build từ nguồn, CRT hệ thống và hai mô-đun native ONNX Runtime. Tạo hội thoại hai giọng, phát, tạm dừng, tua, dừng, rồi xuất hai tệp vào thư mục tiếng Việt. Cảnh báo nhập rỗng giữ nguyên bản xem trước. WAV và MP3 giữ nguyên SHA-256 sau khi đóng và giải mã thành công bằng FFmpeg cài riêng. Năm tệp cache Kokoro từ bản trước giữ nguyên SHA-256.
- **Bộ cài trong cùng VM ngắt mạng.** Kiểm tra tên và logo DLS trên wizard, cài theo tài khoản hiện tại, rồi đối chiếu SHA-256 của cả 4.028 tệp với bản kê portable. Xác minh shortcut Start Menu, mở bản đã cài và chạy gỡ cài đặt. Hai tệp WAV/MP3 giữ nguyên SHA-256.
- **Trạng thái phát hành.** EXE và bộ cài QA chưa ký Authenticode. Nghiệm thu lại đúng hiện vật sau khi ký. Báo cáo chi tiết và ảnh chụp VM nằm trong `.tools/public-release-0.1.6/`. [Hồ sơ thành phần Windows](WINDOWS_NOTICES.md) · [Chính sách ký số](SIGNING_WINDOWS.md)

## Bản QA 0.1.6 với Qt 6.12.1 và CRT hệ thống

- Build từ ZIP nguồn bằng CI local, dùng eSpeak 1.52.0 build offline và wheel NumPy 2.4.6 chuyển sang CRT đã cài trên Windows. ZIP portable có SHA-256 `c313e707bac36b0adc287d8503c9fbabf78283582d5f5eb3b46df114771f50e2` và kiểm kê 9.173 tệp. EXE gốc có SHA-256 `a07fd60dab16200075d48036aba926dcdc6aafa27007c162ef40741ed1c265fb`.
- VM ngắt card mạng kiểm tra SHA-256 rồi giải nén đúng ZIP. Tiến trình nạp Qt 6.12.1, eSpeak từ nguồn và `System32\msvcp140.dll` 14.52.37025.0. Đã tạo hội thoại hai giọng, phát, tạm dừng, tua và xuất WAV/MP3 vào thư mục tiếng Việt. Khi nhập rỗng, ứng dụng báo lỗi và phát lại được bản xem trước trước đó. Đã kiểm tra SHA-256 của hồ sơ Qt và NumPy trong thư mục `ThirdPartyNotices` có 95 tệp.
- Ứng viên này dùng PyTorch CPU có oneMKL và dành cho QA nội bộ. Bằng chứng và bản kê nằm ở `.tools/public-release-0.1.6/`. [Phạm vi bộ suy luận Windows](WINDOWS_NOTICES.md#numpy-và-bộ-suy-luận-windows)

## Ứng viên portable 0.1.6 với eSpeak build từ nguồn

- CI local thay DLL và 364 tệp dữ liệu eSpeak bằng bản build offline từ mã nguồn eSpeak NG 1.52.0. EXE có SHA-256 `230ac684a00d097dc40cb8d2cf03dfed550a8588f044c4ab49b7535f7daab3a0`. Tiến trình Desktop trong VM ngắt card mạng nạp đúng DLL eSpeak có SHA-256 `80d979a3b47a3a5f6cd84ff3e650583069c2c7e937baa13348651c7481742619`.
- Tạo hội thoại bằng hai giọng đã cache, phát, tạm dừng, tua đến giây thứ 2 và dừng về đầu. Qt dùng Windows Media Foundation. Ứng dụng xuất WAV và dùng FFmpeg cài riêng để xuất MP3 vào thư mục tiếng Việt. SHA-256 của hai tệp giữ nguyên sau khi đóng. Sáu bài Kokoro/eSpeak cũng đạt với đúng bản DLL này.
- Qt 6.12.1 qua bốn bài giao diện trên môi trường riêng. Trong một lượt VM ngắt mạng khác, thay đồng thời 43 DLL và binding Qt/PySide/Shiboken trên bản sao portable bằng các tệp cùng đường dẫn từ ba wheel Qt for Python 6.12.1 x64. EXE nạp `Qt6Core.dll` phiên bản `6.12.1.0` với SHA-256 `2ddd0de52a60683fb8ae000e81755334a2892eb75e3b7a720a5cf721e6539835`, dùng Media Foundation để phát WAV và xuất được WAV/MP3. Hai tệp xuất giữ nguyên SHA-256 sau khi đóng và giải mã được. ZIP portable đã kiểm kê dùng Qt 6.12.0. [Hồ sơ notices](WINDOWS_NOTICES.md#phạm-vi-ứng-viên-portable-016)

## Ứng viên portable 0.1.6 cho đợt chuẩn bị công khai

- CI local tạo bản portable mới với `ProductName` là Kokoro Listening Studio và `ProductVersion` là 0.1.6. SHA-256 của EXE là `3d46dd30eddc2b1b4550a867eecb21291d160cf23b3e160d73f842a4cea7e30c`. Bản QA chưa ký và có 29 tệp thông báo. Build dùng các phụ thuộc đã đối chiếu trong venv riêng và xác nhận đã loại Mesa, FFmpeg CLI, plugin/DLL FFmpeg của Qt và libsndfile.
- Trong bản sao VM Windows x64 ngắt card mạng, EXE chạy từ cache đã xác minh. Ứng dụng phát WAV qua `windowsmediaplugin.dll` và `MFPlat.DLL`, tạm dừng, tua đến giây thứ 2 rồi dừng về đầu. Lưu WAV và MP3 vào đường dẫn tiếng Việt. Bước MP3 dùng FFmpeg riêng trên PATH của VM. Hai tệp giữ nguyên SHA-256 sau khi đóng phiên. Đây là phép thử tự động trạng thái trình phát và giải mã, trong phạm vi thiết bị ảo.
- Từ mã nguồn, lượt cache trống tải duy nhất cấu hình, trọng số và hai tệp giọng đã chọn. Lượt mã giải nén từ ZIP tạo WAV/MP3 qua Gradio tại `127.0.0.1`. Bộ dò socket trong tiến trình kiểm thử không ghi nhận kết nối ra ngoài loopback. Bằng chứng và hiện vật QA nằm ở `.tools/public-release-0.1.6/`. [Phạm vi phát hành nguồn](PUBLIC_DEPENDENCIES.md) · [Ký số](SIGNING_WINDOWS.md)

## Ứng viên ổn định tạo và xuất âm thanh ngày 2026-12-19

- CI local tạo `.tools/vm/stability-qa-20261219/candidate/KokoroListeningStudio-Setup.exe`. Bộ cài thử mang phiên bản 0.1.5, chưa ký, có 260.691.891 byte và SHA-256 `47d0a2f3de2319c756cd7d56e2d0b0574236d9412fef64134ba45a062913139c`. Dùng lại môi trường phụ thuộc đã kiểm tra trong thư mục build riêng, với wheel NumPy chuẩn và PyTorch CPU. Lượt này mạng của phiên build chặn tải lại gói spaCy, nên dùng bản đã cài và đối chiếu SHA-256 của wheel ghi trong metadata. Ruff, 22 bài offline, 4 bài Qt/FFmpeg và 5 bài Kokoro/eSpeak đạt. Bản portable có 56 tệp thông báo.
- Cài theo người dùng trên bản sao từ `clean-windows-disk-boot`, Windows 11 Enterprise Evaluation x64 build 26300. Cài Visual C++ Redistributable x64 `14.52.37025.0` chỉ trong bản sao. Script nghiệm thu xác minh SHA-256 trước khi chạy Setup. Sau khi cài, kiểm tra phiên bản đã đăng ký và shortcut Start Menu trỏ đúng EXE.
- Cache Hub và Xet của lượt dùng đầu đều trống. Sau khi khôi phục kết nối NAT của bản sao, ứng dụng tải cấu hình, trọng số 327.212.226 byte và hai giọng Heart, Bella tại revision `f3ff3571791e39611d31c381e3a41a3af07b4987`. Từ lúc mở ứng dụng đến khi tạo xong mất 191,3 giây. Thao tác phát, tạm dừng, tua 2 giây và dừng đều đạt. Khi tạo lại, WAV và MP3 tạm của bài trước được dọn và SHA-256 của hai tệp xuất giữ nguyên.
- Ngắt cáp NAT và để `HF_HUB_OFFLINE` trống. Ứng dụng tạo lại bài từ cache trong 16,7 giây ở lượt hoàn tất. Lượt thử lưu đầu bị hộp thoại OneDrive che cửa sổ. Sau khi đóng hộp thoại và mở lại ứng dụng, bước lưu WAV/MP3 Unicode đạt. Cả bốn tệp của hai lượt giải mã được 119.400 mẫu mono ở 24 kHz bằng FFmpeg kèm gói.
- Gỡ bộ cài dọn thư mục ứng dụng, mục đăng ký gỡ và shortcut. Bảy SHA-256 của cache và hai bản xuất ban đầu khớp sau lượt offline và sau gỡ. Bản sao VM đã tắt. Danh sách snapshot gốc và 14 SHA-256 của bộ cài, gói bàn giao, tệp cấu hình build và chỉ mục nguồn đã bảo lưu đều khớp. Bằng chứng cài mới nằm trong `.tools/vm/stability-qa-20261219/evidence/`.

### Nâng cấp tại chỗ và xử lý lỗi Desktop

- Trên bản sao VM ngắt mạng với Visual C++ Runtime `14.52.37025.0`, cài đúng gói 0.1.5 đã bàn giao. Mở từ shortcut Start Menu, tổng hợp với cache Heart và Bella đã kiểm tra rồi lưu WAV/MP3 vào đường dẫn tiếng Việt. Sau đó chạy ứng viên ngày 2026-12-19 theo cùng tài khoản, vào cùng thư mục cài. Setup dọn đúng 12 DLL CRT cũ trong danh sách. Phiên bản và shortcut vẫn đúng, EXE đã cài khớp SHA-256 với bản portable mới. Kiểm tra 477 tệp trong bản cài, gồm cả 56 tệp `ThirdPartyNotices`.
- Mở bản nâng cấp từ Start Menu, tổng hợp lại khi card mạng vẫn ngắt và `HF_HUB_OFFLINE` để trống. Với cả WAV và MP3, hủy hộp thoại lưu và từ chối ghi đè giữ nguyên tệp đích. Đồng ý ghi đè cho kết quả khớp SHA-256 với âm thanh trong phiên. Xóa toàn bộ văn bản rồi bấm tạo cho thông báo tiếng Việt. Bản xem trước cũ vẫn phát, tạm dừng, tua và dừng được. Tệp WAV và MP3 trước và sau nâng cấp đều giải mã được 119.400 mẫu mono ở 24 kHz.
- Kiểm tra ngay sau khi trình gỡ trả mã 0 còn thấy thư mục cài đặt. Log ghi trình gỡ sẽ thử dọn lại. Lượt kiểm tra sau đó xác nhận thư mục cài, mục gỡ và shortcut đã biến mất mà không xóa thủ công. Bảy SHA-256 của cache và hai bản xuất cũ khớp trước nâng cấp, sau nâng cấp, sau khi sử dụng và sau khi gỡ. Hai bản xuất mới cũng giữ nguyên sau gỡ. Bản sao VM đã tắt, danh sách snapshot gốc và 15 SHA-256 của hiện vật bảo lưu khớp.
- Kiểm lại mã nguồn đạt Ruff, 22 bài offline và 7 bài Qt/FFmpeg/Gradio. Bằng chứng nằm trong `.tools/vm/stability-upgrade-20261219/evidence/`. Phạm vi là nghiệm thu tự động trong VM. Việc nghe trên thiết bị thực và các mục điều kiện phân phối vẫn cần xác minh riêng. [Đối chiếu native](WINDOWS_NOTICES.md#đối-chiếu-với-ứng-viên-windows-ngày-2026-12-19)

## Bộ cài 0.1.5

- Tệp `release/windows-x64-0.1.5/KokoroListeningStudio-Setup.exe`, kích thước 261.236.558 byte, chưa ký số. SHA-256 `edabedf803acf46718e61280673e1304533b73bac5e5c77ba885a0964472e5d6`. Ruff và 33 bài kiểm thử đạt, gồm 22 offline, 7 giao diện và 4 bài nhóm Kokoro/eSpeak với cache offline.
- Đã cài 0.1.3, nâng lên 0.1.4 rồi lên 0.1.5 trong cùng thư mục thử theo người dùng. Sau khi nâng lên 0.1.4, cả 366 tệp cũ vẫn còn. Khi nâng lên 0.1.5, Setup dọn đủ 366 tệp và xác nhận số lượng trong log. Hai tệp WAV/MP3 ở đường dẫn tiếng Việt và bốn tệp cache giữ nguyên SHA-256 qua các lần cài, chạy ứng dụng và gỡ. Cả 0.1.3 và 0.1.5 đều tạo WAV Kokoro 24 kHz với `HF_HUB_OFFLINE=1`.
- Một lượt cài mới 0.1.5 đã qua kiểm tra khởi động, tạo bài nghe offline và gỡ. Trong bài thử riêng với bộ cài giả lập, Setup giữ tệp đã sửa, tệp ngoài danh sách và dữ liệu bên kia junction. Setup cũng giữ tệp trùng SHA-256 ở thư mục cài mới khi chưa có đăng ký nâng cấp.
- Các lượt thử dùng máy Windows hiện tại và thư mục thử riêng theo người dùng. Kiểm thử trên máy Windows sạch vẫn là mốc trước khi phát hành công khai.

### Lần sử dụng đầu với cache trống

- Đối chiếu SHA-256 của đúng bộ cài bàn giao. Cài theo người dùng vào thư mục thử với hồ sơ ứng dụng và cache Hugging Face riêng. Cache ban đầu trống. Từ giao diện, ứng dụng tải Kokoro-82M tại revision `f3ff3571791e39611d31c381e3a41a3af07b4987`, trọng số khoảng 327 MB và hai giọng Heart, Bella. Bài thử lưu WAV 24 kHz và MP3 ở đường dẫn tiếng Việt. Lượt chạy đầu mất 80,4 giây trên máy thử, gồm mở ứng dụng, tải, tổng hợp và lưu hai tệp.
- Đóng ứng dụng rồi mở lại với `HF_HUB_OFFLINE=1`. Cả hai giọng tổng hợp được từ cùng cache. SHA-256 của model, cấu hình, hai tệp giọng và hai tệp đã xuất giữ nguyên qua lần chạy lại và gỡ cài. Trình gỡ dọn thư mục cài thử, mục gỡ cài đặt và shortcut Start menu. Bài thử offline giới hạn kết nối với Hugging Face Hub trong tiến trình ứng dụng. [Tài liệu Hugging Face](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables#hfhuboffline)
- Lượt này mô phỏng lần dùng đầu bằng hồ sơ thử trên máy Windows hiện tại. Lượt ngắt mạng toàn hệ thống được thực hiện riêng trên máy ảo dưới đây.

### Trên máy ảo Windows sạch

**Kết luận cho bộ cài 0.1.5.** Cài theo người dùng và mở Desktop thành công trên Windows 11 Enterprise Evaluation x64 build `26300.9457`. Khi tạo âm thanh từ cache trống, PyTorch dừng với `WinError 126` báo `shm.dll`. Đối chiếu bảng import PE của các DLL trùng SHA-256 với DLL đã cài cho thấy `shm.dll` nạp `torch_cpu.dll`, và `torch_cpu.dll` cần `VCRUNTIME140_THREADS.dll`. Tệp này vắng mặt ở cả gói 0.1.5 và Windows sạch. Bộ cài 0.1.5 hiện cần Visual C++ Runtime tương thích để tổng hợp trên cấu hình này.

- Thử lại với đúng ứng dụng 0.1.5 đã cài, sau khi thêm Microsoft Visual C++ v14 Redistributable x64 `14.52.37025.0` chỉ trong VM. Chữ ký Microsoft hợp lệ, SHA-256 của tệp Redistributable đã dùng là `7aca0477c32519e54d888102ecf02495c8c05f83d61858a73bf75958ddc29835`. Lượt thử lại bắt đầu với cache trống. [Microsoft Visual C++ Redistributable x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- Ứng dụng tải Kokoro tại revision `f3ff3571791e39611d31c381e3a41a3af07b4987` cùng Heart và Bella, rồi tạo bài nghe khoảng 5 giây. Hai tệp được lưu qua hộp thoại vào thư mục có dấu tiếng Việt. Cả WAV và MP3 giải mã thành 119.400 mẫu mono ở 24 kHz. Thanh phát tiến lên, giữ vị trí khi tạm dừng, tua tới giây thứ 2 và về 0 khi dừng. Đây là phép đo trạng thái giao diện và dữ liệu giải mã.
- Ngắt cáp NAT của riêng VM và xác nhận `Ethernet` báo `Disconnected` trong Windows khách. Mở lại ứng dụng từ cache, để `HF_HUB_OFFLINE` không được đặt, rồi tạo được bài nghe bằng cả hai giọng. Lượt mở và tổng hợp offline mất 17,7 giây. Khi gỡ, thư mục cài, mục đăng ký gỡ và shortcut Start menu biến mất. Cả bảy SHA-256 của tham chiếu revision, cấu hình, model, hai giọng và WAV/MP3 khớp qua lượt offline và lần kiểm tra sau gỡ.
- Bằng chứng cục bộ ở `.tools/vm/clean-015-evidence/`, gồm lỗi ban đầu, báo cáo JSON và hai bản xuất. Bộ cài và ZIP bàn giao giữ nguyên SHA-256. Bộ cài từ mã nguồn hiện tại đã được [nghiệm thu lại với bước kiểm tra runtime](#bộ-cài-thử-có-kiểm-tra-runtime-x64).

### Bộ cài thử có kiểm tra runtime x64

Đã build ngày 2026-12-16 qua CI local. Bộ cài nội bộ ở `.tools/vm/runtime-candidate/KokoroListeningStudio-Setup.exe` có SHA-256 `192426cc5f2b8f4e397e3cc45e8866f630f7e6299e2965a086c043284ab4f6c0` và vẫn mang phiên bản 0.1.5. Dùng bản sao liên kết từ snapshot `clean-windows-disk-boot`, chạy Windows 11 Enterprise Evaluation x64 build `26300.9457`.

- **Thiếu runtime.** Chạy bằng tài khoản thường với `/VERYSILENT /SP- /NORESTART /LOG=…` thoát mã 1 mà không cần thao tác. Log nêu `C:\Windows\System32\VCRUNTIME140_THREADS.dll` và liên kết tải x64. Thư mục ứng dụng, shortcut Start menu và mục gỡ trong HKCU đều chưa được tạo. Chạy có giao diện hiện hướng dẫn. Khi xác nhận mở link, trình duyệt nhận đúng địa chỉ tải của Microsoft và Setup thoát mã 1. [Microsoft Visual C++ v14 Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- **Có runtime.** Cài Redistributable x64 trong bản sao rồi xác nhận DLL hệ thống phiên bản `14.52.37025.0`. Chạy lại bộ cài thử ở chế độ im lặng trả mã 0. Ứng dụng được đăng ký theo người dùng và mở được từ Start menu.
- **Chạy và gỡ.** Nạp trước cache Kokoro đã xác minh cho Heart và Bella, sau đó ngắt card mạng. Giao diện tạo âm thanh, phát, tạm dừng, tua và dừng. WAV và MP3 ở đường dẫn tiếng Việt đều giải mã thành mono 24 kHz, dài 4,975 giây. Sau khi gỡ, thư mục ứng dụng, shortcut và mục gỡ biến mất. Cả bảy hash cache và tệp xuất đều khớp. Phép thử tải từ cache trống dùng kết quả bộ cài 0.1.5 ở mục trên.

Log, ảnh hộp thoại và báo cáo JSON ở `.tools/vm/runtime-qa-driver/`. Đã đối chiếu lại hash bộ cài và ZIP bàn giao 0.1.5 cùng nội dung ba workflow với gói mã nguồn đã bàn giao.

### Bộ cài thử kèm thông báo giấy phép

- CI local tạo ứng viên ở `.tools/vm/notices-candidate/KokoroListeningStudio-Setup.exe` với SHA-256 `4547773a9cafc7d332320233fe4dcc25cc98a0d067aeca0a8f3d99d94512ab87`. Gói thử có 261.276.912 byte, tăng 37.904 byte so với ứng viên kiểm tra runtime. Ứng viên vẫn mang phiên bản 0.1.5. [Thông báo đi kèm](WINDOWS_NOTICES.md#thông-báo-trong-build-windows-hiện-tại)
- Trên bản sao Windows 11 x64 đã có Visual C++ Runtime 14.52.37025.0, cài im lặng bằng tài khoản thường trả mã 0. Tất cả 19 tệp `ThirdPartyNotices` sau khi cài khớp SHA-256 với bản portable. Shortcut trỏ đúng EXE và giao diện Desktop mở được.
- Gỡ im lặng trả mã 0. Thư mục ứng dụng cùng các tệp thông báo, shortcut và mục gỡ trong HKCU đều đã được xóa. Báo cáo và hai log được lưu ở `.tools/vm/notices-qa-evidence/`. Bản sao VM đã tắt, hai snapshot gốc giữ nguyên UUID.

### Bộ cài thử dùng CRT hệ thống

- CI local tạo ứng viên `.tools/vm/system-crt-candidate/KokoroListeningStudio-Setup.exe` với SHA-256 `4f3279bb03e4f308d8b7270dc0e2ff31375d5de2c09245310a8454f4c391c57e`. Bộ cài có 260.690.147 byte. Bản portable giữ nguyên 19 tệp thông báo và DLL mang tên riêng của wheel NumPy, còn các DLL CRT có tên chuẩn lấy từ runtime hệ thống. [Hồ sơ CRT](WINDOWS_NOTICES.md#bản-thử-dùng-crt-hệ-thống)
- Trên bản sao sạch từ snapshot `clean-windows-disk-boot`, Setup chạy im lặng thoát mã 1 sau 19,1 giây. Log ghi đủ bảy DLL còn thiếu cùng link của Microsoft. Thư mục ứng dụng, shortcut và mục gỡ trong HKCU đều chưa được tạo. [Runtime Microsoft Visual C++ v14 x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- Trên bản sao thứ hai từ cùng snapshot, đã có Microsoft Visual C++ v14 x64 `14.52.37025.0`, cài im lặng trả mã 0 bằng tài khoản thường. Đối chiếu đủ 19 tệp thông báo qua SHA-256. Khi tổng hợp offline từ cache Heart và Bella, tiến trình nạp cả bảy DLL CRT chuẩn từ `System32` và DLL mang tên riêng từ `numpy.libs` trong thư mục ứng dụng. Phát, tạm dừng, tua và dừng đều đạt. Hai tệp WAV và MP3 giải mã thành mono 24 kHz, dài 4,975 giây.
- Gỡ cài đặt trả mã 0. Thư mục ứng dụng, shortcut và mục gỡ trong HKCU được dọn. Cả bảy hash cache và tệp xuất đều khớp. Báo cáo cài, module đã nạp, log và tệp âm thanh thử nằm ở `.tools/vm/system-crt-evidence/`.
- Đã cài đúng gói 0.1.5 bàn giao rồi nâng cấp tại chỗ lên ứng viên. Cả 12 bản sao CRT trong bản cài cũ khớp danh sách SHA-256 và được dọn. DLL NumPy mang tên riêng giữ nguyên SHA-256. Lượt gỡ sau nâng cấp cũng dọn thư mục ứng dụng, shortcut và mục gỡ. Hai bản sao thử đã tắt, hai snapshot gốc giữ nguyên UUID.

### Bộ cài thử dùng NumPy MSVC và CRT hệ thống

- CI local ngày 2026-12-17 tạo bản portable và `.tools/vm/numpy-system-crt-candidate/KokoroListeningStudio-Setup.exe`, vẫn mang phiên bản 0.1.5. Setup có 260.571.665 byte, SHA-256 `48933cbb5f79647e758530fa7d68cb81910deba0704a1f5f5754390cf08d286e`. Bản build chạy Ruff, 22 bài offline và 4 bài Qt/FFmpeg. Môi trường build tách riêng dùng lại bộ phụ thuộc đã xác minh do sandbox chặn tải PyTorch. Danh sách gói khớp mốc trước ngoài tham chiếu đến wheel NumPy thử đã ghim SHA-256.
- Kiểm tra 177 tệp PE trong bản portable, gồm bảng import thường và delay-load. Không tìm thấy bản sao CRT chuẩn, DLL mang tên riêng hoặc tham chiếu tới alias. Hai `.pyd` NumPy đã sửa bảng import và DLL OpenBLAS khớp SHA-256 với wheel thử. Trong 37 tài liệu bàn giao kèm gói có 17 tệp giấy phép NumPy giữ nguyên và một tệp ghi nguồn và thay đổi của wheel. [Hồ sơ wheel](WINDOWS_NOTICES.md#thử-wheel-numpy-msvc-dùng-crt-hệ-thống)
- Trên bản sao sạch từ `clean-windows-disk-boot`, ngắt cáp NAT, Setup chạy im lặng bằng phiên thường và thoát mã 1 sau 12,6 giây. Log ghi đủ 7 DLL thiếu và liên kết tải của Microsoft. Thư mục cài, shortcut và mục gỡ trong HKCU vẫn vắng. Cài Redistributable `14.52.37025.0` chỉ trong bản sao, rồi xác minh cả hai symbol NumPy yêu cầu có trong `System32\msvcp140.dll`. [Runtime Microsoft Visual C++ v14 x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- Setup thoát mã 0 trong phiên thường và cài đủ 37 tệp thông báo khớp bản portable. Bản portable và bản cài đều tổng hợp Heart và Bella từ cache khi ngắt mạng và để `HF_HUB_OFFLINE` trống. Bản cài mở từ shortcut Start Menu. Sau tổng hợp, cả hai tiến trình nạp 7 DLL CRT từ `System32` và OpenBLAS từ gói ứng dụng. Không nạp DLL NumPy mang tên riêng.
- Lượt tự động mở hộp thoại lưu bị vướng cửa sổ khác ở phía trước. Tiếp tục từ đoạn đã tổng hợp sau khi đưa Kokoro ra trước và phóng to cửa sổ. Qua bước phát, tạm dừng, tua đến 2 giây, dừng và xuất WAV/MP3 vào đường dẫn tiếng Việt. Hai tệp đều giải mã thành 119.400 mẫu mono ở 24 kHz, tương đương 4,975 giây. Gỡ cài thoát mã 0, dọn thư mục ứng dụng, shortcut và mục gỡ. Cả 7 hash cache và tệp xuất giữ nguyên.
- Cài bộ 0.1.5 đã bàn giao rồi nâng cấp tại chỗ. Setup dọn đúng 12 bản sao CRT chuẩn và một DLL NumPy cũ có đường dẫn cùng SHA-256 khớp danh sách. Hai mô-đun NumPy và DLL OpenBLAS sau nâng cấp khớp SHA-256 với gói thử. Gỡ sau nâng cấp dọn sạch thư mục cài, shortcut và đăng ký gỡ. Cả 7 hash dữ liệu giữ nguyên.
- Hồ sơ ở `.tools/numpy-system-crt-qa/`, gồm script build ứng viên, bảng kiểm PE, bảng phiên bản phụ thuộc, log và hai tệp xuất. Bản sao VM đã tắt, so sánh danh sách snapshot trước và sau cho kết quả giống nhau. Bộ cài ứng viên chưa ký. Lượt này dùng cache chuẩn bị sẵn và Redistributable `14.52.37025.0`. Giữ nguyên build mặc định và các tệp đã bàn giao.

#### Ngưỡng Visual C++ Runtime và lần tải model đầu tiên

- Dùng đúng Setup có SHA-256 `48933cbb5f79647e758530fa7d68cb81910deba0704a1f5f5754390cf08d286e`. Kiểm lại 177 tệp PE, trong đó 161 tệp import CRT. Thu được 312 symbol phân biệt theo DLL. `torch_cpu.dll` import 11 symbol từ `VCRUNTIME140_THREADS.dll`.
- Tách và kiểm tra DLL x64 từ mười gói Redistributable có chữ ký hợp lệ của Microsoft. Các DLL không được thực thi trong phép kiểm PE. Mẫu `14.36.32532.0` thiếu `VCRUNTIME140_THREADS.dll`. Mẫu `14.38.33135.0` là mẫu thấp nhất trong tập đã thử có đủ bảy DLL và toàn bộ symbol. Các mẫu đã thử từ `14.40.33816.0` đến `14.52.37025.0` cũng đủ. [Nguồn các gói Redistributable](https://learn.microsoft.com/en-us/cpp/windows/troubleshoot-vc-redistributable-installation-issues#download-old-versions-of-the-visual-c-redistributable-installer)
- Năm mô-đun native có linker 14.52, gồm `charset_normalizer`, `pydantic_core`, `regex` và PyYAML. Quy tắc Microsoft yêu cầu Redistributable cùng đời hoặc mới hơn bộ công cụ mới nhất dùng trong ứng dụng. Khi phát hành, dùng Redistributable x64 v14 mới nhất từ Microsoft thuộc dòng 14.52 hoặc mới hơn. Ngưỡng symbol quan sát được thấp hơn và chỉ áp dụng cho tập gói đã khảo sát. [Quy tắc tương thích Microsoft](https://learn.microsoft.com/en-us/cpp/porting/binary-compat-2015-2017) · [Bản x64 do Microsoft cung cấp](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
- Đã cài `14.36.32532.0` trên bản sao máy ảo và xác nhận thiếu đúng `VCRUNTIME140_THREADS.dll` trong `System32`. Setup thoát mã 1 và chưa tạo thư mục ứng dụng. Sau khi nâng bản sao lên `14.38.33135.0`, `LoadLibraryEx` và `GetProcAddress` xác nhận các DLL hệ thống cung cấp đủ 312 symbol. `14.44.35211.0` cũng qua bước này trên bản sao riêng. Kết quả phù hợp với việc Microsoft bổ sung DLL cho C11 threads trong Visual Studio 2022 17.8. [Thông báo C11 threads của Microsoft](https://devblogs.microsoft.com/cppblog/c11-threads-in-visual-studio-2022-version-17-8-preview-2/)
- Lượt đầu với `14.44.35211.0` dừng ở lỗi phân giải DNS trong NAT của máy ảo. Lượt sau dùng bản sao riêng hỗ trợ DNS qua máy chủ. HTTPS tới Hugging Face trả mã 200. Với `14.38.33135.0`, Setup cài thành công theo người dùng. Từ cache trống và không cần token, ứng dụng tải trọng số 327.212.226 byte, cấu hình và hai giọng Heart, Bella tại revision `f3ff3571791e39611d31c381e3a41a3af07b4987`. Lượt tạo đầu mất 167,3 giây tính từ khi mở ứng dụng. Thao tác phát, tạm dừng, tua, dừng và lưu WAV/MP3 vào đường dẫn tiếng Việt đều đạt. WAV và MP3 giải mã thành 119.400 mẫu mono ở 24 kHz. [Mô hình Kokoro tại revision đã kiểm tra](https://huggingface.co/hexgrad/Kokoro-82M/tree/f3ff3571791e39611d31c381e3a41a3af07b4987)
- Sau khi ngắt cáp NAT, mở lại từ shortcut và tổng hợp cùng hai giọng trong 14 giây với `HF_HUB_OFFLINE` để trống. Cả 7 hash cache và dữ liệu xuất đều khớp sau lượt offline và gỡ cài. Lưu báo cáo và log trong `.tools/numpy-system-crt-qa/runtime-floor-evidence/`. Các bản sao đã tắt. Bộ cài, cấu hình build và danh sách snapshot gốc giữ nguyên.

## Bộ cài 0.1.4

- Tệp `release/windows-x64-0.1.4/KokoroListeningStudio-Setup.exe`, kích thước 261.213.523 byte, giảm 3.776.108 byte (1,43%) so với 0.1.3. Đã đối chiếu SHA-256 `4035d74475d134f870dd210b24e975ea6b4bc62f8a69f8a1714bc98f533dea16` và phiên bản trong bộ cài. Bộ cài chưa ký số.
- Công thức PyInstaller trên Windows bỏ Qt PDF, Qt Virtual Keyboard, pytest và một số mô-đun, dữ liệu kiểm thử liên quan. Kiểm tra bản portable tìm thấy các mô-đun runtime Kokoro, spaCy, PyTorch và PySide6, đồng thời xác nhận các thành phần đã chọn để bỏ vắng mặt. Ruff và 33 bài kiểm thử mã nguồn đạt, gồm 22 bài offline, 7 bài giao diện và 4 bài nhóm Kokoro/eSpeak chạy với cache offline.
- Bản cài mới qua kiểm tra trong thư mục thử theo người dùng trên máy Windows hiện tại. 9.118 tệp khớp SHA-256 với bản portable, giảm 366 tệp và 8.189.626 byte dữ liệu sau giải nén. Tám tệp nhị phân âm thanh lấy mẫu giữ nguyên SHA-256. Báo cáo đối chiếu nằm ở `release/windows-x64-0.1.4/package-comparison.json`.
- Giao diện nhận tên nhân vật tiếng Việt, tạo WAV 24 kHz bằng Kokoro offline, phát tiếp sau khi tua đến giây thứ 3, tạm dừng và dừng về đầu. WAV và MP3 lưu vào đường dẫn Unicode khớp tệp trong phiên. FFmpeg đi kèm giải mã được MP3 đã xuất. Thoát dọn phiên tạm và gỡ bộ cài thử giữ nguyên hai bản xuất.
- Bài thử nâng cấp tại chỗ từ 0.1.3 lên 0.1.4 giữ nguyên SHA-256 của WAV, MP3 và cache Kokoro. Bản mới tạo được WAV offline từ cache cũ. Kiểm tra thư mục cài cho thấy 366 tệp của 0.1.3 vẫn còn trên đĩa sau khi nâng cấp.

## Bộ cài 0.1.3

- Tệp `release/windows-x64-0.1.3/KokoroListeningStudio-Setup.exe`, kích thước 264.989.631 byte, chưa ký số. SHA-256 `e852dc843c532bd43d33c0f951458ea3490319f4f44b1726e528225c8de9fd2d`. Đã đối chiếu hash với `SHA256.txt` và phiên bản trong bộ cài.
- Lần thử lại 0.1.2 đã tái hiện ghi đè WAV khi tự động hóa gửi thao tác Lưu mà chưa xác nhận. Bản 0.1.3 tự hiển thị hộp thoại **Xác nhận ghi đè** trên Windows và mặc định chọn từ chối. Nếu một tệp mới xuất hiện trong lúc ghi bản xuất, hệ thống giữ tệp đó và yêu cầu chọn lại tên.
- Trên bộ cài 0.1.3, tạo bài nghe Kokoro offline rồi thử cả WAV và MP3 trong đường dẫn tiếng Việt. Khi hộp thoại đang mở và sau khi chọn **No**, SHA-256 của tệp cũ giữ nguyên. Chọn **Yes** tạo tệp khớp SHA-256 với âm thanh trong phiên. Lưu WAV tên mới thành công mà hộp thoại ghi đè không mở. Thoát bình thường dọn phiên tạm. Gỡ bản cài thử dọn chỉ mục gỡ cài đặt và shortcut Start menu, giữ các bản xuất.
- Ruff và 33 bài kiểm thử đạt, gồm 22 bài offline, 7 bài Qt/FFmpeg/Gradio và 4 bài nhóm Kokoro/eSpeak chạy offline với venv đường dẫn ngắn. Trong nhóm cuối có hai bài tổng hợp thật và hai bài giả lập lỗi. Kiểm tra tài nguyên trước khi build ghi nhận 8 luồng CPU, RAM 15,7 GiB với 7,6 GiB khả dụng và ổ C còn 103,3 GiB. Dùng lại Python, Inno Setup và cache đã chuẩn bị.

### Nâng cấp tại chỗ từ 0.1.2

- Đối chiếu phiên bản và SHA-256 của hai bộ cài. Trên cùng máy Windows, cài 0.1.2 vào thư mục thử theo người dùng, tạo và lưu một WAV 24 kHz cùng một MP3 vào đường dẫn có tên tiếng Việt. Sau khi đóng ứng dụng, chạy bộ cài 0.1.3 vào đúng thư mục đó. Mục gỡ cài đặt báo 0.1.3 và shortcut Start menu trỏ đúng EXE.
- Cả hai bản tạo được WAV Kokoro 24 kHz với `HF_HUB_OFFLINE=1` từ cùng cache thử. Hai tệp đã xuất và bốn tệp cache (model, voice, cấu hình, tham chiếu phiên bản) giữ nguyên SHA-256 sau nâng cấp, sau lần chạy 0.1.3 và sau khi gỡ. Thoát ứng dụng dọn phiên âm thanh. Gỡ bản thử dọn thư mục cài, mục gỡ cài đặt và shortcut.

## Bộ cài 0.1.2

- Tệp `release/windows-x64-0.1.2/KokoroListeningStudio-Setup.exe`, kích thước 264.979.316 byte, chưa ký số. SHA-256 `8b54be0e41aff4b9e5f2aaffb868da575238b90c72d9d8824aae7376b9cbe9e5`. Danh sách phiên bản phụ thuộc nằm cạnh bộ cài.
- Bộ cài theo người dùng đăng ký đúng phiên bản và shortcut Start menu. Với mạng Hugging Face ở chế độ offline, ứng dụng báo thiếu giọng Bella bằng tiếng Việt và giữ nguyên từng byte của WAV trước đó. Chọn kịch bản dùng giọng có sẵn rồi tạo lại trong cùng tiến trình thành công, cho WAV dài khoảng 75 giây theo tốc độ mặc định của Desktop.
- Bộ thử thay một tệp đích trong đường dẫn Unicode bằng đúng nội dung WAV, thoát bình thường, dọn phiên âm thanh tạm và gỡ ứng dụng, mục đăng ký cùng shortcut QA. Tự động hóa hộp thoại native chưa quan sát được bước xác nhận ghi đè. Kiểm tra nút xác nhận thủ công ở lần dùng thực tế. Qt dùng xác nhận ghi đè mặc định cho hội thoại lưu. [QFileDialog](https://doc.qt.io/qt-6/qfiledialog.html#Option-enum)
- Tổng cộng 31 bài đạt, gồm 21 bài offline, 3 bài Qt, 3 bài Gradio và 4 bài nhóm Kokoro/eSpeak. Bài đo giả lập 60 lượt cho khoảng 20 phút âm thanh giảm đỉnh cấp phát Python từ 221,1 MiB xuống 4,2 MiB. Hai WAV giả lập khớp SHA-256. Phép đo này dùng engine giả lập để tách phần ghép và ghi WAV khỏi bộ nhớ mô hình.

## Bộ cài 0.1.1

- Tệp `release/windows-x64-0.1.1/KokoroListeningStudio-Setup.exe`, kích thước 264.985.224 byte, chưa ký số. SHA-256 `7cf4f7ffecca997d4da1cd8bf9e63ca31b7a999b6302b141c1bde0692e7953ea`. Danh sách phụ thuộc nằm cạnh bộ cài.
- Sửa lỗi phím tua di chuyển thanh trượt mà vị trí phát đứng yên. Phím mũi tên tua từng giây, Page Up và Page Down tua từng 5 giây. Test hồi quy xác nhận thao tác bàn phím cập nhật vị trí thật của trình phát.
- Trên máy thật, bộ cài 0.1.1 đã tạo bài nghe offline với 1, 3 và 4 vai, phát tiếp từ giây thứ 3, tạm dừng, dừng về đầu và lưu WAV 24 kHz cùng MP3 vào đường dẫn Unicode. Hủy hộp thoại lưu giữ nguyên bản xuất trước đó. Thoát bình thường dọn phiên tạm. Gỡ bộ cài thử dọn chương trình, mục đăng ký và shortcut, đồng thời giữ hai tệp xuất.
- Test mã nguồn xác nhận ghi đè thay tệp đúng cách và giữ tệp cũ nếu quá trình sao chép bị gián đoạn. Xác nhận ghi đè qua hộp thoại native đã thử thành công với bản portable 0.1.0. Phần xác nhận này trên 0.1.1 cần thử thủ công vì tự động hóa hộp thoại chưa xác nhận được kết quả.
- Kiểm tra mã nguồn đạt 20 bài offline, 3 bài Qt, 3 bài Gradio và 2 bài Kokoro/eSpeak thực trên venv đường dẫn ngắn.

## Bộ cài 0.1.0

- Tệp `release/windows-x64-0.1.0/KokoroListeningStudio-Setup.exe`, kích thước 264.989.190 byte, chưa ký số.
- SHA-256 `c3a811f65526ed9dd6c99ce1a18a807709f4fbec8f6c2349f5bbf33fbb13896e`. Hash và `validated-environment.txt` nằm cạnh bộ cài. SHA-256 của bộ cài đi kèm snapshot ban đầu được đối chiếu riêng.
- Build ngày 16-12-2026 bằng Python 3.11.18 x64, PyTorch 2.15.0+cpu, PyInstaller 6.22.3 và Inno Setup 6.7.4. Trình biên dịch Inno Setup được tải từ nhà phát hành, xác minh chữ ký và chạy ở chế độ portable. [Inno Setup Downloads](https://jrsoftware.org/inno-setup/downloads#innosetup6)
- Dùng `-BuildRoot` trỏ tới thư mục tạm có đường dẫn ngắn và `-ReleaseRoot release\windows-x64-0.1.0` để tạo bộ cài trong thư mục nghiệm thu riêng. Xem [lệnh build](../BUILD_DESKTOP.md).

## Kết quả trên máy kiểm thử

Máy dùng Windows x64 build 26300. Bộ cài chạy dưới tài khoản thường, cài vào thư mục tạm với nhóm shortcut riêng. Tiến trình ứng dụng dùng cache mới và PATH hệ thống trong bài kiểm thử.

| Bước | Kết quả |
| --- | --- |
| Kiểm tra môi trường build | `pip check`, Ruff lint, Ruff format, checkpoint, 20 bài offline và 2 bài Qt/FFmpeg đạt. Hai bài Kokoro/eSpeak US/UK thật chạy offline cũng đạt trong cùng môi trường Python. |
| Cài và khởi động | Đăng ký phiên bản 0.1.0 ở phạm vi người dùng. Shortcut Start menu trỏ đúng EXE và EXE hiện cửa sổ Desktop. |
| Tải model và chạy lại offline | App tải trọng số cùng hai voice mặc định từ cache trống, tạo bài nghe hai vai khoảng 5 giây. Chạy lại đạt với `HF_HUB_OFFLINE=1`. |
| Xuất tệp | Hộp thoại lưu Windows xuất WAV 24 kHz và MP3 vào đường dẫn tiếng Việt. FFmpeg đi kèm giải mã MP3 thành công. |
| Thoát và gỡ cài đặt | App dọn phần âm thanh tạm khi thoát. Uninstaller dọn ứng dụng, shortcut và mục đăng ký gỡ cài đặt. WAV và MP3 đã xuất còn đọc được sau khi gỡ. |
| Cài lại | Cài lại đúng phiên bản, tạo lại shortcut, chạy hội thoại offline và gỡ lần cuối thành công. |

## Nghiệm thu trước phát hành

Dùng máy hoặc VM Windows x64 sạch để lặp lại các bước trong [bảng kiểm Windows](../BUILD_DESKTOP.md#nghiệm-thu-bản-đóng-gói). Trên thiết bị đích, nghe thử, kiểm tra phát, tạm dừng, tua, xác nhận ghi đè và hủy lưu. Kiểm tra hội thoại 1, 3 và 4 vai, cũng như tình huống mất mạng ngoài bài thử với chế độ offline của Hugging Face. Quyết định ký số và phân phối theo [lộ trình phát hành](RELEASING.md).

Máy Windows hiện tại có Intel i7-1185G7, 15,7 GiB RAM và ảo hóa firmware đang bật. Windows Sandbox hỗ trợ các phiên bản như Pro, Enterprise và Education. Máy chủ đang dùng Windows Home Single Language. Các lượt nghiệm thu bộ cài trên đây được thực hiện trên máy thật. [Microsoft Learn](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-overview)

Phương án kiểm thử không cần mua phần mềm ảo hóa là VirtualBox Base Package và Windows 11 Enterprise Evaluation x64 chính thức, dùng trong thời hạn đánh giá 90 ngày. Kiểm tra lại tài nguyên trước khi cài. Với 8 luồng CPU, khoảng 8,6 GiB RAM khả dụng và ổ D còn khoảng 130 GiB tại thời điểm rà soát, cấu hình thử dự kiến là 4 vCPU, 6 GiB RAM và đĩa ảo cấp phát động 80 GiB. [Giấy phép VirtualBox Base Package](https://docs.oracle.com/en/virtualization/virtualbox/7.2/licensing/licensing-licensing-info.html) · [Windows 11 Enterprise Evaluation](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise)

Trên VM sạch, ghi phiên bản Windows và xác minh SHA-256 của bộ cài 0.1.5. Dùng mạng của máy khách cho lượt tải model và giọng qua giao diện. Đóng ứng dụng, ghi hash bộ tệp cache và WAV/MP3, rồi ngắt card mạng của VM để mở lại và thử tổng hợp khi hệ điều hành mất mạng. Sau cùng, gỡ cài đặt, đối chiếu lại các hash và ghi trạng thái thư mục cài, mục gỡ và shortcut.

- Đã tải VirtualBox Base Package 7.2.24 vào `.tools/vm/`. SHA-256 khớp bản của Oracle, `689ce8e01977ebbc083ff2b7ba330f827d96e4a2d571738ef7882edf2a454bb5`. Windows báo chữ ký hợp lệ của Oracle America, Inc. Chủ máy xác nhận UAC để cài thành phần lõi, sau đó dịch vụ driver `VBoxSup` chạy và máy ảo EFI trống khởi động thành công. [Bản tải VirtualBox 7.2.24](https://download.virtualbox.org/virtualbox/7.2.24/) · [Hướng dẫn cài của Oracle](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/installation.html)
- Máy ảo thử `KLS-Windows11-QA-015` dùng 4 vCPU, RAM 6 GiB, TPM 2.0 và VDI động 80 GiB. Cấu hình và đĩa ảo nằm trong `.tools/vm/`, thư mục Git bỏ qua. Trong phiên PowerShell quản lý VM, đặt `$env:VBOX_USER_HOME = (Resolve-Path '.tools/vm/registry').Path` từ gốc dự án để dùng cấu hình riêng. VM dùng NAT để bật hoặc ngắt mạng của máy khách. Thư mục chia sẻ `KokoroQAInput` có quyền chỉ đọc và chứa bộ cài 0.1.5 cùng script nghiệm thu.
- Ảnh cài Windows 11 Enterprise Evaluation x64, index 1, phiên bản trong ISO `10.0.26300.9457`, tải từ Microsoft Evaluation Center và có kích thước 8.225.329.152 byte. SHA-256 tính cục bộ là `bc3f24086ebadc94489066b5ad78089e2cf5c3491e90e790bb81a2b199c10e38`. [Tải Windows Evaluation x64](https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise)
- Đã cài `EnterpriseEval` build `26300.9457` và xác nhận Windows vào Desktop. Guest Additions 7.2.24 hoạt động sau một lần khởi động lại máy khách. Từ bên trong VM, đã đọc được script nghiệm thu, xác minh SHA-256 của bộ cài trong thư mục chỉ đọc và xác nhận Kokoro chưa được cài. Snapshot ban đầu `clean-windows-before-kokoro` còn gắn đĩa cài Windows. Đã lưu thêm snapshot `clean-windows-disk-boot` với ổ quang trống và xác nhận khởi động được từ VDI. Dùng snapshot này cho các lượt thử sạch tiếp theo.
- [Quy trình thu bằng chứng 0.1.5](../BUILD_DESKTOP.md#thu-bằng-chứng-cho-bộ-cài-015-trên-windows-sạch) ghi bốn báo cáo JSON. Đã thử script với đúng bộ cài và bản sao cache cùng WAV/MP3 từ lần nghiệm thu thật. Script từ chối bộ cài sai hash, phát hiện WAV bị sửa dù giữ nguyên kích thước, báo MP3 bị thiếu và đối chiếu đủ bảy hash sau khi khôi phục tệp thử. Kết quả này xác minh công cụ thu bằng chứng trên máy hiện tại.
