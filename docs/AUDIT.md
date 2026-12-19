# Audit kỹ thuật

## Phạm vi và dữ liệu gốc

Rà soát hai điểm vào Python, bộ tổng hợp Kokoro/Misaki, parser, luồng xuất và dọn âm thanh, bốn file test gốc, các manifest phụ thuộc, PyInstaller, Inno Setup và workflow Windows. Bản giải nén có môi trường ảo, các tệp sao lưu và sản phẩm build. SHA-256 của bộ cài có sẵn khớp giá trị trong báo cáo kèm theo. Kiểm tra hash xác nhận tính toàn vẹn với báo cáo đó, còn hành vi của bộ cài cần kiểm thử riêng. Bản sao làm việc này thiếu metadata Git.

| Mức | Phát hiện ở bản gốc | Thay đổi hoặc bước xác minh |
| --- | --- | --- |
| Cao | Lưu Desktop bằng `shutil.copyfile` trực tiếp có thể làm hỏng đích khi lỗi giữa chừng. Nối đuôi tệp sau hộp thoại cũng có thể đổi đích sau bước xác nhận ghi đè. | Lưu qua file tạm cùng thư mục rồi thay thế nguyên tử. Đặt phần mở rộng mặc định trong hộp thoại. |
| Cao | Nếu xóa tệp phiên thất bại do còn bị giữ, phiên đã nhả khóa nhưng trạng thái vẫn mở. Dọn dẹp một phiên cũ bị lỗi có thể làm phiên mới không khởi động. | Nhả khóa đúng một lần, dọn phiên cũ theo khả năng và để lần khởi động sau thử lại. |
| Cao | Kokoro có thể bỏ qua từ ngoài từ điển khi fallback eSpeak thất bại. Pipeline Anh–Mỹ và Anh–Anh còn tải hai bản model CPU. | Khởi tạo và xác minh fallback, chia sẻ model CPU, chạy kiểm thử phát âm riêng với dữ liệu thật. |
| Trung bình | Desktop và Gradio xử lý cùng luồng bằng hai bộ quy tắc. Desktop nhận diện nhãn một vai bằng tiền tố riêng, gây khác biệt với parser. | Dùng chung dịch vụ tạo âm thanh và quy tắc nhãn. Giữ lựa chọn văn bản không nhãn của Desktop. |
| Trung bình | FFmpeg không có giới hạn thời gian. Progress Desktop có thể chạy vô hạn sau lỗi. | Giới hạn thời gian chuyển đổi, kết thúc trạng thái progress khi tác vụ thất bại. |
| Trung bình | Quy trình đóng gói chỉ chạy một phần test. `.venv` chép từ máy khác không khởi chạy. Bản ghi freeze gồm cả Gradio và quy trình build không dùng nó. | Cài qua metadata dự án, chạy kiểm tra theo lớp, áp ràng buộc Windows vào build và ghi freeze thực tế sau build. |
| Trung bình | Kiểm thử Gradio buộc đúng phiên bản 6.31.0 trong khi snapshot có 6.32.0. Bộ test mặc định còn phụ thuộc model hoặc mạng. | Kiểm tra hợp đồng sự kiện của Gradio. Chạy bài offline mặc định và bật riêng bài Gradio, Qt và Kokoro thật. |
| Trung bình | File log khởi động phụ thuộc `LOCALAPPDATA` hoặc home. Bộ đóng gói là Windows x64. | Tách đường dẫn và trợ giúp runtime khỏi giao diện. Giữ bản Windows làm mục tiêu phát hành trước. |
| Thấp | README ưu tiên Gradio và ghi trạng thái đóng gói đã cũ. Bản nguồn có kèm build, cache và backup. | Hướng tài liệu theo Desktop. Loại sản phẩm build, môi trường ảo và backup khỏi lần nhập Git sau. |

## Việc còn phải xác minh ở các mốc phát hành

- Dùng Windows x64 sạch để build lại, cài, chạy, phát thử, xuất vào đường dẫn Unicode và gỡ cài đặt. Hash của bộ cài cũ không xác nhận mã nguồn hiện tại.
- Thử nhiều giọng US/UK, kịch bản dài và lần chạy offline sau khi cache đầy đủ. Thu thập thời gian và bộ nhớ trước khi đặt giới hạn hoặc thiết kế xử lý theo luồng.
- Xác minh wheel và native binaries arm64 trên máy Mac Apple Silicon trước khi tạo cấu hình đóng gói macOS. Tiêu chí theo [hướng dẫn phát triển](DEVELOPMENT.md#macos-apple-silicon).
- Hoàn tất việc kiểm tra giấy phép mã dự án và thành phần phân phối với chủ dự án trước lần công khai. Xem [lộ trình phát hành](RELEASING.md).

## Kết quả xác minh sau chuẩn hóa

Trên Windows x64, 20 bài offline, 5 bài Qt/FFmpeg và Gradio, và 2 bài Kokoro/eSpeak thật đều đạt. Hai bài tích hợp chạy lại thành công với cache Hugging Face ở chế độ offline. Wheel Python và bản portable Windows được tạo thành công. Bản portable tạo WAV khoảng 5 giây từ hội thoại mặc định ở chế độ offline khi cả hai giọng đã có trong cache. [Lịch sử kỹ thuật](HISTORY.md)
