# Hướng dẫn làm việc trong repo

## Đọc trước khi thao tác

1. Đọc sáu dòng đầu của [CHECKPOINT.md](CHECKPOINT.md) để nhận việc và biết trạng thái kiểm thử. Mở [lịch sử kỹ thuật](docs/HISTORY.md) khi cần truy nguyên một kết quả hoặc quyết định.
2. Đọc phần liên quan trong [hướng dẫn phát triển](docs/DEVELOPMENT.md). Với thay đổi runtime TTS, đọc hợp đồng âm thanh và hướng dẫn kiểm thử tích hợp. Với build, đọc [BUILD_DESKTOP.md](BUILD_DESKTOP.md). Với phát hành, đọc [lộ trình phát hành](docs/RELEASING.md).
3. Xem trạng thái Git nếu có và đọc các file liên quan. Giữ công việc có sẵn của người dùng.

## Goal và checkpoint

- Trước mỗi nhóm có đầu ra độc lập, tạo Goal nếu phiên có công cụ Goal. Ghi **đầu ra**, **tiêu chí đạt kiểm chứng được**, **tài liệu phải đọc** và **phạm vi**. Nếu công cụ chỉ giữ một Goal hoạt động, hoàn thành nhóm hiện tại rồi tạo Goal nhóm kế. Nếu phiên thiếu công cụ, ghi cùng nội dung ở dòng Goal của checkpoint và tiếp tục.
- Goal sửa lỗi xuất tệp có thể ghi “Sửa lỗi lưu WAV/MP3 trên Windows. Đọc docs/DEVELOPMENT.md và BUILD_DESKTOP.md. Đạt khi xuất Unicode thành công, bản đang có còn nguyên nếu sao chép lỗi, test offline và Qt/FFmpeg qua.”
- Sau mỗi nhóm, cập nhật sáu dòng đầu của `CHECKPOINT.md` theo thứ tự dưới đây. Ghi lệnh kiểm thử hoặc số lượng bài và phần còn chờ xác minh. Cập nhật `docs/HISTORY.md` khi có lỗi, kết quả hoặc quyết định ảnh hưởng đến lần làm sau.
  1. `# Checkpoint`
  2. `Đã làm · …`
  3. `Kết quả · …`
  4. `Tiếp theo · …`
  5. `Goal · …`
  6. `Lịch sử · …`
- Đánh dấu Goal hoàn thành khi đạt tiêu chí và đã lưu bằng chứng. Nếu bị chặn, ghi điều kiện bị chặn và tiếp tục các bước độc lập.

## Phạm vi tự chủ

- Dùng đường chạy cục bộ và các thành phần không yêu cầu trả phí. Giữ bộ cài, gói bàn giao, cache và dữ liệu kiểm thử ngoài Git. Xem [lộ trình phát hành](docs/RELEASING.md#dung-lượng-repo-và-tệp-phát-hành) khi chuẩn bị tải tệp lên GitHub.
- Trong yêu cầu đã giao, tự đọc, sửa file dự án, tạo test hồi quy cần thiết, chạy lint/test và thử lại lỗi có thể khôi phục. Tự cài phụ thuộc đã khai báo vào môi trường cục bộ, tải dữ liệu kiểm thử cần thiết và tạo sản phẩm build trong thư mục của dự án hoặc thư mục tạm, theo quyền của phiên. Tự quyết các lựa chọn triển khai thông thường và có thể đảo ngược.
- Xin phép khi cần mở rộng phạm vi đáng kể, ghi hay cài đặt cấp hệ thống, xóa dữ liệu người dùng hoặc sản phẩm lưu lâu dài, thao tác phá hủy lịch sử Git, công khai mã, gửi nội dung ra ngoài, hoặc chọn giấy phép thay chủ dự án. Khi sandbox yêu cầu quyền, nêu thao tác cụ thể và tác động, rồi tiếp tục các phần độc lập.
- Báo giả định ảnh hưởng đến hành vi, kết quả và giới hạn xác minh. Dùng file và dòng cụ thể khi nêu lỗi.

## Chỉnh sửa và kiểm tra

- Giữ hai điểm vào Desktop và Gradio cùng sử dụng dịch vụ sinh âm thanh. Tuân thủ ranh giới `core`, `runtime`, `ui` trong tài liệu phát triển.
- Comment giải thích lý do, giới hạn nền tảng hoặc quy tắc cần giữ. Đặt comment ngay phần mã chịu ràng buộc. Dùng docstring cho API cần mô tả đầu vào, hiệu ứng phụ hoặc lỗi. Xem [quy tắc comment](docs/DEVELOPMENT.md#comment-và-review).
- Trước khi bàn giao, chạy `python scripts/check.py` và các nhóm kiểm thử tương ứng với thay đổi. Báo riêng những bước dùng dữ liệu thật và những bước dùng giả lập.
