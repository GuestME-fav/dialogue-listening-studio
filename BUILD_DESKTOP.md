# Build và nghiệm thu Windows x64

Từ checkout hoặc bản giải nén có `pyproject.toml`, dùng Windows x64 và Python 3.11 x64. Cần Internet để tải phụ thuộc và đủ dung lượng cho môi trường cùng bản portable. Dùng đường dẫn checkout ngắn nếu thư viện native vượt giới hạn đường dẫn Windows.

```powershell
py -3.11 scripts/ci.py build
```

Dùng `python` thay `py -3.11` nếu Python 3.11 x64 đã có trong PATH. Lệnh này cũng là điểm vào của workflow **Windows portable QA**. Nó gọi [recipe PowerShell](packaging/build_windows.ps1), cài ONNX Runtime CPU và các gói theo `requirements-lock-windows.txt`, chạy kiểm tra offline và Qt/FFmpeg rồi tạo bản portable bằng PyInstaller. `validated-environment.txt` ghi các gói thực tế đã dùng.

CI local đặt venv và tệp trung gian trong `%TEMP%\kokoro-ci-<mã-checkout>\windows\` để giữ đường dẫn ngắn. Dùng `--build-root` để chọn thư mục khác có quyền ghi. `--portable-only` ghi rõ chế độ mặc định. Để tái hiện bộ cài nội bộ cũ bằng công cụ đã được cấp quyền, truyền `--inno-setup-compiler "C:\path\ISCC.exe"` và dùng `--release-root release\windows-x64-qa` để tách đầu ra.

Nếu đã có wheel mô hình spaCy tiếng Anh trên máy, truyền `--model-wheel <đường-dẫn-wheel>`. CI đối chiếu tên tệp và SHA-256 trong `requirements-model-en.txt` trước khi cài. Có thể dùng `PIP_NO_INDEX=1` và `PIP_FIND_LINKS` với thư mục đã chứa đủ wheel cho phần phụ thuộc còn lại.

| Đầu ra mặc định | Mục đích |
| --- | --- |
| `dist\KokoroListeningStudio\` trong thư mục build | Bản portable gồm EXE và thư mục thư viện. Copy cả thư mục để thử trên máy khác. |
| `dist\KokoroListeningStudio\ThirdPartyNotices\` | Giấy phép và ghi công đã đối chiếu. Bộ cài chép thư mục này cạnh EXE trong thư mục ứng dụng. |
| `release\windows-x64\KokoroListeningStudio-Setup.exe` | Bộ cài tạo bằng Inno Setup. Build bộ cài thành công sẽ thay sản phẩm cùng tên. |
| `release\windows-x64\SHA256.txt` và `release\windows-x64\validated-environment.txt` | Hash và bản ghi phụ thuộc của bộ cài mới. |

Khi gọi trực tiếp `packaging/build_windows.ps1`, chế độ tạo bộ cài nội bộ dùng thư mục `release\` nếu bạn cung cấp trình biên dịch mà bỏ qua thư mục đầu ra. Workflow **Windows portable QA** chạy thủ công và tạo hiện vật kiểm thử. Xem thêm [CI chạy local](docs/DEVELOPMENT.md#chạy-ci-trên-máy-của-bạn).

Xem [báo cáo nghiệm thu Windows x64](docs/WINDOWS_ACCEPTANCE.md) để biết bộ cài nào đã được kiểm thử và các bước còn lại trên máy sạch.

## Thông báo giấy phép đi kèm

Build chép giấy phép và hồ sơ đã đối chiếu vào `ThirdPartyNotices`. Với Qt 6.12.1, build kiểm tra SHA-256 của đúng tập DLL và binding đã rà trong `Qt/PROVENANCE.json`. Bản portable dùng Qt Media Foundation để nghe WAV. MP3 cần FFmpeg có `libmp3lame` trên PATH. Recipe kiểm tra backend Windows và loại các bản sao thư viện media đã bỏ. Khi đổi phiên bản wheel Windows, đối chiếu lại nhị phân, mã nguồn và thông báo đi kèm. [Hồ sơ notices Windows](docs/WINDOWS_NOTICES.md)

Recipe dùng wheel NumPy 2.4.6 Windows x64 có SHA-256 ghim. Nó đổi tên thư viện Visual C++ được tham chiếu trong hai tệp NumPy sang tên hệ thống, loại bản sao DLL trong wheel và giữ nguyên OpenBLAS cùng giấy phép. `ThirdPartyNotices/NumPy/BUILD-INFO.json` ghi lại các tệp đã xác minh. [Hồ sơ NumPy](packaging/windows-notices/NumPy/SOURCES.md)

### Build eSpeak NG từ nguồn cho ứng viên phân phối

Chuẩn bị gói nguồn eSpeak NG 1.52.0 và bộ công cụ đã kiểm tra. Lần nghiệm thu dùng CMake 3.31.8, Ninja 1.13.2 và MSYS2 UCRT64 GCC/G++ 16.2.0-7. Thay các đường dẫn mẫu bằng vị trí bộ công cụ và chọn một thư mục đầu ra mới. Script xác minh gói nguồn tar.gz và build offline. [Gói tar.gz eSpeak NG 1.52.0](https://codeload.github.com/espeak-ng/espeak-ng/tar.gz/refs/tags/1.52.0) · [Hồ sơ thư viện liên kết tĩnh](packaging/windows-notices/eSpeak-NG/MinGW/SOURCES.md)

```powershell
py -3.11 scripts/build_espeak_windows.py .\espeak-ng-1.52.0.tar.gz .\.build\espeak-qa --cmake C:\tools\cmake\bin\cmake.exe --ninja C:\tools\ninja.exe --gcc C:\msys64\ucrt64\bin\gcc.exe --gxx C:\msys64\ucrt64\bin\g++.exe
py -3.11 scripts/ci.py build --portable-only --espeak-payload .\.build\espeak-qa\payload
```

PyInstaller dùng DLL và dữ liệu ngữ âm từ payload sau khi đối chiếu SHA-256. Recipe giữ thứ tự nhóm quy tắc trong nguồn khi tên nhóm trùng nhau, để kết quả build từ điển không phụ thuộc địa chỉ bộ nhớ. Bản portable chép hồ sơ sang `ThirdPartyNotices/eSpeak-NG/BUILD-INFO.json`. Giữ log build và các đầu vào mã nguồn cùng hồ sơ phân phối.

Với `--build-root .\.build\windows-signing`, đóng gói thư mục portable đã build bằng lệnh sau. Kết quả gồm ZIP để gửi ký, kiểm kê và SHA-256. Kiểm kê lại đúng ZIP trả về từ SignPath vì SHA-256 của EXE thay đổi sau ký. [Cấu hình ký số](docs/SIGNING_WINDOWS.md)

```powershell
py -3.11 scripts/ci.py windows-signing-input .\.build\windows-signing\dist\KokoroListeningStudio --release-root .\release\signing-input
```

```powershell
$sha = (Get-FileHash .\KokoroListeningStudio-portable.zip -Algorithm SHA256).Hash
py -3.11 scripts/inventory_windows.py .\KokoroListeningStudio-portable.zip $sha .\KokoroListeningStudio-inventory.json
```

## Visual C++ Runtime trên máy đích

Các thư viện native cần Microsoft Visual C++ v14 Redistributable x64. Recipe Windows lấy danh sách DLL dùng chung từ `packaging/windows-system-crt.txt`. PyInstaller bỏ các tên này khỏi bản portable và Setup kiểm tra từng tệp trong thư mục hệ thống 64 bit. Khi thiếu, bộ cài dừng và hỏi có mở bản tải chính thức của Microsoft không. Windows có thể yêu cầu quyền quản trị khi cài runtime dùng chung. Dialogue Listening Studio cài theo tài khoản người dùng. [Microsoft Visual C++ v14 Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)

Với cài đặt tự động, dùng `/VERYSILENT /SP- /NORESTART /LOG="C:\path\kokoro-install.log"`. Nếu thiếu runtime, Setup thoát mã 1 và ghi từng tên DLL còn thiếu cùng link Microsoft vào log. Chuẩn bị runtime x64 trước khi chạy lại bộ cài. [Tham số Inno Setup](https://jrsoftware.org/inno-setup/documentation/topic_setupcmdline.htm)

## Nghiệm thu bản đóng gói

- Cài bằng tài khoản Windows thông thường trên máy sạch. Mở từ Start menu và xác nhận giao diện Desktop hiện trực tiếp.
- Đối chiếu từng tệp `ThirdPartyNotices` sau khi cài với bản portable cùng lượt build. Sau khi gỡ, thư mục này biến mất cùng thư mục ứng dụng.
- Tạo một đoạn không nhãn với một vai và hội thoại 2, 3, 4 vai. Nghe giọng US/UK, thứ tự, khoảng nghỉ và các từ ít gặp. So sánh lần đầu có mạng với lần chạy offline sau khi cache đầy đủ.
- Phát, tạm dừng, dừng, tua và tạo lại. Thử nhập sai, lỗi tải giọng và đóng khi đang chạy tác vụ. Xác nhận có thông báo và giao diện phục hồi.
- Lưu WAV và MP3 vào thư mục có tên tiếng Việt. Với tệp đã có, từ chối xác nhận ghi đè một lần và kiểm tra hash của tệp cũ. Sau đó đồng ý và đối chiếu nội dung tệp mới. Thử hủy hộp thoại lưu, mở kết quả bằng trình phát ngoài và kiểm tra tệp sau khi thoát.
- Sau khi lưu, tạo một bài mới rồi thử tạo với văn bản rỗng. Kiểm tra bản xem trước chuyển sang bài mới sau lần tạo thành công và vẫn mở được sau lần báo lỗi. Đối chiếu SHA-256 của hai tệp đã lưu sau khi đóng ứng dụng.
- Để thử nâng cấp tại chỗ, cài bản trước bằng tài khoản thử, tạo WAV và MP3 rồi ghi SHA-256. Đóng ứng dụng và chạy bộ cài bản mới dưới cùng tài khoản, vào cùng thư mục cài. Kiểm tra phiên bản trong danh sách ứng dụng cài đặt, mở từ Start menu, tạo lại bài nghe offline bằng cache cũ và đối chiếu SHA-256 của các tệp đã xuất.
- Từ 0.1.5, quy tắc dọn tệp nâng cấp dựa trên danh sách đường dẫn và SHA-256. Danh sách hiện gồm tệp còn sót từ 0.1.3 và các bản sao CRT có tên chuẩn từ 0.1.5. Build loại khỏi danh sách dọn mọi tệp có trong gói mới. Khi nâng cấp vào đúng thư mục đã đăng ký, Setup xử lý từng tệp khớp sau khi cài xong. Tệp đã sửa và đường dẫn liên kết được giữ lại.
- Thoát bình thường, kiểm tra dọn phiên âm thanh. Gỡ cài đặt rồi cài lại. Nếu có lỗi, ghi phiên bản Windows và phần log liên quan trong `%LOCALAPPDATA%\KokoroListeningStudio\logs\`.

Bản đóng gói chứa runtime Python, thư viện native và mô hình spaCy tiếng Anh. Kokoro tải trọng số và voice vào cache người dùng ở lần dùng đầu. Xem [lộ trình phát hành](docs/RELEASING.md) và [chính sách ký số](docs/SIGNING_WINDOWS.md) trước khi công khai một bản nhị phân.

### Thu bằng chứng cho bộ cài 0.1.5 trên Windows sạch

Dùng nguyên trạng bộ cài 0.1.5 để ghi kết quả lần đầu. Trên VM Windows sạch đã thử, PyTorch cần `VCRUNTIME140_THREADS.dll` từ Visual C++ v14 Redistributable x64. Ghi bản Windows và phiên bản Redistributable khi thử lại sau khi cài runtime. [Kết quả trên Windows sạch](docs/WINDOWS_ACCEPTANCE.md#trên-máy-ảo-windows-sạch)

Dùng tài khoản Windows thường trong máy thử. Chép bộ cài 0.1.5 và [script thu bằng chứng](scripts/windows_acceptance.ps1) vào cùng thư mục. Chạy các lệnh trong một phiên Windows PowerShell. Nếu chính sách mặc định chặn script, mở phiên riêng bằng `powershell.exe -NoProfile -ExecutionPolicy Bypass` sau khi xác minh nội dung script. Tuỳ chọn này chỉ áp dụng cho phiên đó.

1. Kiểm tra SHA-256 và tạo cache thử trống trước khi cài. Dùng một thư mục bằng chứng mới cho mỗi lượt.

   ```powershell
   $evidence = Join-Path $env:TEMP ('KLS-QA-015-' + [guid]::NewGuid().ToString('N'))
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -InstallerPath .\KokoroListeningStudio-Setup.exe
   $env:HF_HUB_CACHE = Join-Path $evidence 'hub'
   $env:HF_HUB_DISABLE_IMPLICIT_TOKEN = '1'
   Remove-Item Env:\HF_HUB_OFFLINE -ErrorAction SilentlyContinue
   ```

2. Cài theo người dùng và kiểm tra shortcut Start menu. Mở EXE đã cài từ cùng phiên PowerShell để ứng dụng nhận cache thử. Với thư mục cài mặc định, chạy `& "$env:LOCALAPPDATA\Programs\KokoroListeningStudio\KokoroListeningStudio.exe"`. Tạo hội thoại bằng Heart và Bella. Lưu hai tệp dưới thư mục có tên tiếng Việt ở ngoài thư mục cài. Đóng ứng dụng rồi ghi mốc online.

   ```powershell
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -WavPath 'C:\Bài nghe QA\Mẫu.wav' -Mp3Path 'C:\Bài nghe QA\Mẫu.mp3'
   ```

   Thay hai đường dẫn ví dụ bằng các tệp đã lưu. Mốc online ghi hash của tham chiếu revision, cấu hình, model, hai giọng và hai tệp xuất.

3. Ngắt card mạng của VM. Mở lại cùng EXE từ phiên PowerShell đó và thử tạo âm thanh với cả hai giọng. Giữ hai bản xuất online để đối chiếu. Sau khi đóng ứng dụng, chạy lệnh đối chiếu offline. Gỡ cài đặt theo người dùng rồi chạy lệnh đối chiếu sau gỡ.

   ```powershell
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -After Offline
   # Gỡ cài đặt trước khi chạy lệnh tiếp theo.
   .\windows_acceptance.ps1 -EvidenceDirectory $evidence -After Uninstalled
   ```

Giữ `preflight.json`, `online.json`, `offline.json` và `uninstalled.json` trong thư mục bằng chứng. Script báo lỗi nếu thiếu tệp hoặc hash thay đổi. Ghi riêng kết quả nghe thử, thời điểm ngắt mạng và trạng thái shortcut, thư mục cài và mục gỡ cài đặt. Các báo cáo JSON chứa đường dẫn cục bộ, nên rà trước khi chia sẻ.
