# Kokoro Listening Studio

Công cụ **Python + Gradio + Kokoro TTS** chạy trên Windows 11 để tạo bài nghe tiếng Anh nhiều nhân vật. Ví dụ hội thoại Rosy/Emily đã được điền sẵn. Bạn có thể chạy bằng CPU; GPU cần cấu hình PyTorch/CUDA tương ứng và không được tự động đảm bảo chỉ vì máy có NVIDIA.

## Cài đặt (PowerShell trong VS Code)

1. Cài **Python 3.11 (64-bit)** từ python.org, nếu chưa có. Dùng Python 3.11 để giảm khả năng xung đột phụ thuộc.
2. Giải nén thư mục dự án, mở thư mục đó bằng VS Code. Mở terminal PowerShell và chạy **từng dòng**:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

3. Trình duyệt sẽ mở `http://127.0.0.1:7860` (nếu chưa mở, truy cập thủ công).
4. Bấm **Tạo hội thoại**. Lần đầu cần **Internet** để tải model/voices và phụ thuộc; các lần chạy sau có thể hoạt động offline nếu tài nguyên đã tải đủ. Không cần kết nối tới HeyGen.

## eSpeak NG cache

Trên Windows, ứng dụng sao chép dữ liệu eSpeak NG của `espeakng-loader` vào cache ASCII riêng trước khi tạo pipeline Kokoro. Thư mục gốc mặc định là `%LOCALAPPDATA%\KokoroListeningStudio`; nếu không phải đường dẫn ASCII có thể ghi, ứng dụng thử `%PROGRAMDATA%\KokoroListeningStudio`, rồi `%TEMP%\KokoroListeningStudio`. Ứng dụng chỉ chọn thư mục sau khi kiểm tra ASCII và thử ghi thực tế. Cache trong thư mục tạm có thể bị hệ điều hành dọn.

Có thể đặt `KOKORO_ESPEAK_DATA_DIR` thành **thư mục gốc quản lý cache**, không phải thư mục chứa `phontab`. Ví dụ:

```powershell
$env:KOKORO_ESPEAK_DATA_DIR = 'C:\KokoroCache'
```

Giá trị này là **thư mục gốc quản lý cache**, không phải thư mục chứa `phontab`; ứng dụng tạo `espeakng-cache\<phiên-bản-loader>\cache-<id>\espeak-ng-data` bên trong. Đường dẫn phải chỉ gồm ký tự ASCII và ứng dụng phải có quyền ghi. Cache được xác minh bằng manifest (phiên bản `espeakng-loader`, đường dẫn tương đối, kích thước và SHA-256); dữ liệu không hợp lệ sẽ được tái tạo qua staging. Cache mới được xuất bản vào thư mục riêng, bất biến; cache cũ hoặc cache có thể đang được tiến trình khác sử dụng không bị ghi đè hay xóa. Cache này độc lập với các tệp âm thanh tạm và không bị ứng dụng xóa khi đóng.

## Tải WAV và MP3

Sau khi tạo bài nghe, có thể phát thử WAV trong ứng dụng và bấm **Tải WAV** hoặc **Tải MP3** khi muốn lưu tệp. Ứng dụng không tự tải xuống hoặc lưu bản kết quả vào `outputs/`. Tệp WAV 24 kHz tạm thời được giữ trong phiên ứng dụng để phát lại và tải xuống. MP3 192 kbps chỉ được chuyển đổi khi bấm **Tải MP3**.

Để tải MP3, cài FFmpeg và đảm bảo lệnh `ffmpeg -version` chạy được trong PowerShell; đóng/mở lại terminal sau khi cập nhật PATH. Nếu thiếu FFmpeg hoặc chuyển đổi thất bại, ứng dụng báo lỗi và bản WAV vẫn được giữ nguyên.

## Định dạng văn bản

```text
Rosy: Hey Emily! How was your trip to the mall yesterday?
Emily: It was great!
Rosy: Did you buy anything?
Emily: Yes, a blue bag.
```

Hỗ trợ cả định dạng Markdown `**Rosy:** ...`; dòng tiếp theo không có nhãn nhân vật sẽ được nối vào câu trước. Tên nhân vật **phân biệt chữ hoa/chữ thường** và cần khớp với ô cấu hình. Tối đa 4 nhân vật.

## Đặc điểm và giới hạn

- Mỗi câu được sinh bằng giọng đã chọn, sau đó ghép tuần tự. Không chồng tiếng.
- `0.90` giảm tốc độ bằng tham số của Kokoro; khoảng nghỉ mặc định `0.6` giây.
- Kokoro tạo speech ở tần số mẫu **24.000 Hz**. Không dùng kỹ thuật giảm sample rate để làm chậm, tránh biến đổi cao độ.
- Các tệp âm thanh chỉ được lưu trong thư mục tạm riêng của tiến trình ứng dụng; mỗi bài nghe có tên duy nhất. Khi ứng dụng kết thúc bình thường, thư mục phiên được dọn. Tệp phiên còn sót có khóa phiên để tránh xóa dữ liệu của tiến trình ứng dụng khác.
- Đây là công cụ *tạo bài nghe*, không phải bản thử nghiệm đã được hiệu chuẩn tốc độ/độ khó CEFR A2; giáo viên cần nghe và kiểm tra chất lượng đầu ra.
- Phát sinh âm thanh local không có quota HeyGen, nhưng phụ thuộc tài nguyên máy. Lần đầu có thể chậm do tải mô hình.
- Nếu muốn làm `.exe`, cần bước đóng gói riêng, không được tạo sẵn trong dự án này.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Kiểm thử tích hợp `tests/test_espeak_integration.py` dùng Misaki/eSpeak NG và Kokoro thật, cần model/voice đã tải sẵn (hoặc Internet lần đầu). Kiểm thử xác minh WAV 24 kHz có dữ liệu âm thanh hữu hạn và không im lặng.
