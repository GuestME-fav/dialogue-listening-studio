"""English and Vietnamese text for the desktop workspace."""

VI = {
    'Studio': 'Phòng thu',
    'Projects': 'Dự án',
    'New project': 'Tạo dự án',
    'Settings': 'Cài đặt',
    'Help': 'Trợ giúp',
    'Project name': 'Tên dự án',
    'Untitled exercise': 'Bài nghe chưa đặt tên',
    'Your listening script': 'Kịch bản bài nghe',
    'Speaker': 'Người nói',
    'Name': 'Tên',
    'Voice': 'Giọng',
    'Pitch': 'Cao độ',
    'Speaker {number}': 'Người nói {number}',
    'Voice for speaker {number}': 'Giọng cho người nói {number}',
    'Pitch for speaker {number}': 'Cao độ cho người nói {number}',
    'Zero keeps the original pitch.': 'Mức 0 giữ nguyên cao độ.',
    'US female': 'Nữ Anh-Mỹ',
    'US male': 'Nam Anh-Mỹ',
    'UK female': 'Nữ Anh-Anh',
    'UK male': 'Nam Anh-Anh',
    'Speech speed': 'Tốc độ nói',
    'Pause (seconds)': 'Ngắt nghỉ (giây)',
    ' semitones': ' bán âm',
    'Generate audio': 'Tạo âm thanh',
    'Save project': 'Lưu dự án',
    'Play': 'Phát',
    'Pause': 'Tạm dừng',
    'Stop': 'Dừng',
    'Save WAV': 'Lưu WAV',
    'Save MP3': 'Lưu MP3',
    'Open project': 'Mở dự án',
    'Delete project': 'Xóa dự án',
    'Refresh': 'Làm mới',
    'Last saved': 'Lưu lần cuối',
    'Local size': 'Dung lượng',
    'Local storage: {path}': 'Thư mục lưu cục bộ: {path}',
    'Display language': 'Ngôn ngữ giao diện',
    'Ready': 'Sẵn sàng',
    'Project saved.': 'Đã lưu dự án.',
    'Project opened.': 'Đã mở dự án.',
    'Project deleted.': 'Đã xóa dự án.',
    'Saving project…': 'Đang lưu dự án…',
    'Opening project…': 'Đang mở dự án…',
    'Deleting project…': 'Đang xóa dự án…',
    'Preparing the model…': 'Đang chuẩn bị mô hình…',
    'Generating turn {index} of {total}…': 'Đang tạo lượt thoại {index}/{total}…',
    'Generated {duration:.1f} seconds of audio.': 'Đã tạo {duration:.1f} giây âm thanh.',
    'Saving audio…': 'Đang lưu âm thanh…',
    'Saved to {target}': 'Đã lưu vào {target}',
    'Save audio': 'Lưu âm thanh',
    'Choose a file with the .{extension} extension.': 'Chọn tệp có phần mở rộng .{extension}.',
    'Replace existing file': 'Thay thế tệp hiện có',
    'A file named “{name}” already exists. Replace it?': 'Tệp “{name}” đã tồn tại. Bạn muốn thay thế tệp này?',
    'Task in progress': 'Đang thực hiện tác vụ',
    'Wait for the task to finish before closing the app.': 'Hãy chờ tác vụ hoàn tất rồi đóng ứng dụng.',
    'Enter some text.': 'Hãy nhập văn bản.',
    'Enter a project name.': 'Hãy nhập tên dự án.',
    'Enter one to four distinct speaker names.': 'Nhập từ một đến bốn tên người nói khác nhau.',
    'An unsupported voice was selected.': 'Giọng đã chọn chưa được hỗ trợ.',
    'Pitch must be between -6 and 6 semitones.': 'Cao độ phải từ -6 đến 6 bán âm.',
    'The project changed. Open it again before saving.': 'Dự án đã thay đổi. Mở lại dự án trước khi lưu.',
    'The project changed. Refresh the project list.': 'Dự án đã thay đổi. Hãy làm mới danh sách.',
    'The project was deleted.': 'Dự án đã bị xóa.',
    'Discard unsaved edits?': 'Bỏ các chỉnh sửa chưa lưu?',
    'Save the project first to keep your edits.': 'Hãy lưu dự án trước nếu muốn giữ các chỉnh sửa.',
    'Delete “{name}” and its stored audio? Exported files will be kept.': 'Xóa dự án “{name}” và âm thanh đã lưu trong dự án? Các tệp đã xuất vẫn được giữ.',
    'Playback failed. {message}': 'Không phát được âm thanh. {message}',
    'Error: {message}': 'Lỗi: {message}',
    'Yes': 'Có',
    'No': 'Không',
    'You can use a single passage or enter dialogue with one to four named speakers.': 'Bạn có thể nhập một đoạn văn hoặc hội thoại với một đến bốn người nói có tên.',
    'Local voice synthesis': 'Tổng hợp giọng nói cục bộ',
    'guide': """<h2>Hướng dẫn sử dụng</h2>
<ol><li>Chọn Tạo dự án, đặt tên và nhập đoạn văn hoặc hội thoại tiếng Anh.
Dùng dạng <b>Tên: Nội dung</b> khi có nhiều người nói.</li>
<li>Chọn giọng và cao độ riêng cho từng người nói. Mức 0 giữ nguyên cao độ.
Tốc độ và khoảng ngắt áp dụng cho cả kịch bản.
Tạo âm thanh để nghe thử. Lần đầu cần tải mô hình và các giọng được chọn.</li>
<li>Lưu dự án để giữ kịch bản và thiết lập. Lượt tạo thành công lưu bản WAV mới nhất.
Chọn Lưu WAV hoặc Lưu MP3 để xuất tệp ra ngoài dự án. MP3 cần FFmpeg cục bộ
với libmp3lame trên PATH.</li>
<li>Mở mục Dự án để xem dung lượng, mở lại hoặc xóa dự án. Tệp đã xuất và bộ nhớ
đệm giọng được giữ riêng. Cài đặt đổi ngôn ngữ giao diện.</li></ol>
<h2>Quyền riêng tư và giấy phép</h2>
<p>Văn bản và âm thanh được xử lý trên máy. Khi thiếu tài nguyên, ứng dụng dùng
HTTPS để tải mô hình và giọng đã chọn từ Hugging Face.</p>
<p>Mã dự án phát hành theo giấy phép MIT. Các thư viện và tài nguyên mô hình
có giấy phép riêng. Xem toàn văn ở các liên kết bên dưới.</p>""",
    'Project license': 'Giấy phép dự án',
    'Detailed user guide': 'Hướng dẫn chi tiết',
    'Dependency licenses': 'Giấy phép thư viện',
    'Privacy policy': 'Chính sách quyền riêng tư',
    'Code signing policy': 'Chính sách ký số',
}

GUIDE = """<h2>User guide</h2>
<ol><li>Choose New project, name the project and enter English prose or dialogue.
Use <b>Name: Text</b> for a dialogue with more than one speaker.</li>
<li>Choose a voice and pitch for each speaker. Zero keeps the original pitch.
Speech speed and pauses apply to the whole script.
Generate audio to preview it. First use downloads the model and selected voices.</li>
<li>Save the project to keep the script and settings. Each successful generation
saves the latest WAV in the project. Use Save WAV or Save MP3 to export a separate
file. MP3 requires local FFmpeg with libmp3lame on PATH.</li>
<li>Use Projects to see sizes, reopen projects or delete them. Exports and the model
cache are stored separately. Use Settings to change the interface language.</li></ol>
<h2>Privacy and licensing</h2>
<p>Text and audio are processed on your computer. When assets are missing, the app
downloads the selected Kokoro assets from Hugging Face over HTTPS.</p>
<p>The project is MIT licensed. Libraries and model assets have their own terms.
Follow the links below for the full texts.</p>"""

DOCUMENTS = (
    ('Detailed user guide', 'docs/USER_GUIDE.md'),
    ('Project license', 'LICENSE'),
    ('Dependency licenses', 'docs/PUBLIC_DEPENDENCIES.md'),
    ('Privacy policy', 'docs/PRIVACY.md'),
    ('Code signing policy', 'docs/SIGNING_WINDOWS.md'),
)
