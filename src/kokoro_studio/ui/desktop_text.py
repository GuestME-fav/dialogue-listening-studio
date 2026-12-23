"""English and Vietnamese text for the desktop workspace."""

from collections.abc import Callable


def voice_caption(label: str, translate: Callable[[str], str]) -> str:
    category, separator, name = label.partition(' · ')
    return translate(category) + separator + name


VI = {
    'Studio': 'Phòng thu',
    'Projects': 'Dự án',
    'Voices': 'Giọng nói',
    'Voice status': 'Trạng thái',
    'Voice mode': 'Kiểu giọng',
    'Standard voices': 'Giọng thường',
    'Expressive voices (preview)': 'Giọng biểu cảm (thử nghiệm)',
    'Character name': 'Tên nhân vật',
    'These four voices share one expressive model. Choose the voice mode in Studio and assign a voice to each character. Character names stay the same.': 'Bốn giọng này dùng chung một mô hình biểu cảm. Chọn kiểu giọng trong Phòng thu rồi gán giọng cho từng nhân vật. Tên nhân vật sẽ giữ nguyên.',
    'Set up expressive voices': 'Cài đặt giọng biểu cảm',
    'Expressive voices are unavailable on this build.': 'Bản này chưa hỗ trợ giọng biểu cảm.',
    'Both files are selected. DLS checks them when you generate.': 'Đã chọn hai tệp. DLS sẽ kiểm tra khi tạo âm thanh.',
    'Downloaded': 'Đã tải',
    'Available to download': 'Có thể tải',
    'Checking voice files…': 'Đang kiểm tra các tệp giọng…',
    'Download voice': 'Tải giọng',
    'Remove download': 'Xóa bản tải về',
    'Kokoro downloads missing voices when you generate audio. Download a voice here to prepare it for offline use.': 'Kokoro tự tải giọng còn thiếu khi bạn tạo âm thanh. Tải giọng tại đây để chuẩn bị dùng ngoại tuyến.',
    'Downloads are off. Allow model downloads in Settings to add a voice.': 'Tải xuống đang tắt. Cho phép tải mô hình trong Cài đặt để thêm giọng.',
    'Voice list updated.': 'Đã cập nhật danh sách giọng.',
    'Downloading {voice} and saving it on this computer…': 'Đang tải và lưu giọng {voice} trên máy…',
    '{voice} is ready. Generating audio…': 'Giọng {voice} đã sẵn sàng. Đang tạo âm thanh…',
    '{voice} is ready to use.': 'Giọng {voice} đã sẵn sàng.',
    'Removing the download for {voice}…': 'Đang xóa bản tải về của giọng {voice}…',
    'Removed the download for {voice}.': 'Đã xóa bản tải về của giọng {voice}.',
    'Remove the downloaded copy of {voice}? Your saved projects and audio will be kept.': 'Xóa bản tải về của giọng {voice}? Dự án và âm thanh đã lưu vẫn được giữ.',
    'The voice download changed in another window. Refresh and try again.': 'Bản tải về của giọng đã thay đổi ở cửa sổ khác. Hãy làm mới rồi thử lại.',
    'The downloaded voice failed its integrity check.': 'Tệp giọng vừa tải không qua kiểm tra tính toàn vẹn.',
    'Could not download this voice. Check your connection and download settings.': 'Không tải được giọng này. Hãy kiểm tra kết nối và cài đặt tải xuống.',
    'New project': 'Tạo dự án',
    'Settings': 'Cài đặt',
    'Help': 'Trợ giúp',
    'Project name': 'Tên dự án',
    'Untitled exercise': 'Bài nghe chưa đặt tên',
    'Your listening script': 'Kịch bản bài nghe',
    'Characters': 'Nhân vật',
    'Character to edit': 'Nhân vật cần chỉnh',
    'Close panel': 'Đóng bảng',
    'Dialogue timing': 'Nhịp hội thoại',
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
    'Balance speaker volume': 'Cân bằng âm lượng nhân vật',
    'Expressive speech (preview)': 'Giọng biểu cảm (thử nghiệm)',
    'Expressive voice': 'Giọng biểu cảm',
    'Personality': 'Tính cách',
    'Emotion': 'Cảm xúc',
    'Intensity': 'Cường độ',
    'Script cue': 'Nhãn lời thoại',
    'Short pause': 'Ngắt nhẹ',
    'Insert cue': 'Chèn nhãn',
    'Natural': 'Tự nhiên',
    'Warm': 'Ấm áp',
    'Measured': 'Điềm đạm',
    'Lively': 'Sôi nổi',
    'Reserved': 'Kín đáo',
    'Neutral': 'Trung tính',
    'Happy': 'Vui vẻ',
    'Calm': 'Bình tĩnh',
    'Angry': 'Giận dữ',
    'Sad': 'Buồn',
    'Laugh': 'Cười nhẹ',
    'Sob': 'Nghẹn ngào',
    'Subtle': 'Nhẹ',
    'Moderate': 'Vừa',
    'Strong': 'Mạnh',
    'The expressive model sets speech speed.': 'Mô hình biểu cảm tự điều chỉnh tốc độ nói.',
    'Try [angry=strong], [laugh], [sob] or [pause=0.5]. Emotion cues change the delivery of the following words.': 'Thử [angry=strong], [laugh], [sob] hoặc [pause=0.5]. Nhãn cảm xúc đổi cách đọc phần lời phía sau.',
    'Expressive voices read English scripts. Download the runtime ZIP and Qwen3-TTS model once using the user guide. Select both files to use all four voices offline.': 'Giọng biểu cảm đọc kịch bản tiếng Anh. Tải tệp ZIP bộ chạy và mô hình Qwen3-TTS một lần theo hướng dẫn sử dụng. Chọn cả hai tệp để dùng bốn giọng ngoại tuyến.',
    'Runtime ZIP': 'Tệp ZIP bộ chạy',
    'Expressive model': 'Mô hình biểu cảm',
    'Browse…': 'Chọn tệp…',
    'All four voices share a one-time download of about 1.35 GB. Once ready, they generate audio offline.': 'Bốn giọng dùng chung một gói tải khoảng 1,35 GB. Khi đã tải xong, app tạo âm thanh ngoại tuyến.',
    'Download voice files': 'Tải tệp giọng nói',
    'Verify voice files': 'Kiểm tra tệp giọng nói',
    'Set up voices…': 'Thiết lập giọng nói…',
    'Cancel download': 'Hủy tải',
    'Download the voice files to generate audio.': 'Tải tệp giọng nói để bắt đầu tạo âm thanh.',
    'Downloading voice files… {percent}%': 'Đang tải tệp giọng nói… {percent}%',
    'Stopping the voice download…': 'Đang dừng tải tệp giọng nói…',
    'Voice download cancelled.': 'Đã hủy tải tệp giọng nói.',
    'Voice files are ready. Generate audio in Studio.': 'Tệp giọng nói đã sẵn sàng. Bạn có thể tạo âm thanh trong Studio.',
    'Download the voice files in Voices. If you already have both files, select them here.': 'Tải tệp giọng nói trong mục Giọng nói. Nếu đã có cả hai tệp, bạn có thể chọn tại đây.',
    'Free up disk space before downloading expressive voices.': 'Hãy giải phóng dung lượng ổ đĩa trước khi tải giọng biểu cảm.',
    'The voice download was interrupted. Check your connection and try again.': 'Quá trình tải giọng nói bị gián đoạn. Hãy kiểm tra kết nối và thử lại.',
    'The downloaded voice file did not pass verification. Try again.': 'Tệp giọng nói tải về không vượt qua bước kiểm tra. Hãy thử lại.',
    'Add spoken text after each emotion cue.': 'Thêm lời thoại sau mỗi nhãn cảm xúc.',
    'Use subtle, moderate or strong after an emotion cue.': 'Dùng subtle, moderate hoặc strong sau nhãn cảm xúc.',
    'Select a supported character direction.': 'Chọn thiết lập giọng phù hợp cho nhân vật.',
    'Select the runtime ZIP and model file in Settings.': 'Chọn tệp ZIP bộ chạy và mô hình trong Cài đặt.',
    'Select expressive speech assets on a local drive.': 'Chọn tệp cho giọng biểu cảm trên ổ đĩa cục bộ.',
    'Expressive speech requires Windows x64 or macOS 15 on Apple silicon.': 'Giọng biểu cảm cần Windows x64 hoặc macOS 15 trở lên trên Apple silicon.',
    'Expressive speech requires Windows x64, macOS 15 on Apple silicon, or Linux x86-64 with AVX2, FMA and F16C.': 'Giọng biểu cảm cần Windows x64, macOS 15 trở lên trên Apple silicon hoặc Linux x86-64 hỗ trợ AVX2, FMA và F16C.',
    'The expressive runtime ZIP does not match the approved SHA-256.': 'Tệp ZIP bộ chạy có SHA-256 khác bản đã kiểm tra.',
    'The expressive model does not match the approved SHA-256.': 'Tệp mô hình có SHA-256 khác bản đã kiểm tra.',
    'The local expressive engine could not finish a line.': 'Bộ chạy giọng biểu cảm không hoàn thành được một dòng thoại.',
    'The local expressive engine could not load the model.': 'Bộ chạy giọng biểu cảm không nạp được mô hình.',
    'The local expressive engine timed out while loading the model.': 'Bộ chạy giọng biểu cảm quá thời gian nạp mô hình.',
    'The local expressive engine returned unsupported audio.': 'Bộ chạy giọng biểu cảm trả về định dạng âm thanh chưa hỗ trợ.',
    'The local expressive engine timed out on a line.': 'Bộ chạy giọng biểu cảm quá thời gian xử lý một dòng thoại.',
    'An inline pause must be between 0 and 3 seconds.': 'Khoảng nghỉ trong câu phải từ 0 đến 3 giây.',
    'Add spoken text to each line that uses a pause cue.': 'Thêm lời thoại vào mỗi dòng có nhãn ngắt nghỉ.',
    ' semitones': ' bán âm',
    'Generate audio': 'Tạo âm thanh',
    'Stop generating': 'Dừng tạo âm thanh',
    'Stopping audio generation…': 'Đang dừng tạo âm thanh…',
    'Saving the completed audio…': 'Đang lưu âm thanh đã tạo…',
    'Audio generation stopped.': 'Đã dừng tạo âm thanh.',
    'Kokoro model': 'Mô hình Kokoro',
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
    'Use downloaded Kokoro assets only': 'Chỉ dùng model và giọng Kokoro đã tải',
    'A required Kokoro asset is missing. Use a downloaded voice or allow model downloads in Settings.': 'Thiếu tệp Kokoro cần thiết. Chọn giọng đã tải hoặc cho phép tải model trong Cài đặt.',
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
    'Save project changes?': 'Lưu thay đổi của dự án?',
    'This project has unsaved changes.': 'Dự án này có thay đổi chưa lưu.',
    "Don't save": 'Không lưu',
    'Cancel': 'Hủy',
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
<li>Mở mục Nhân vật trong Phòng thu để chọn giọng và cao độ riêng cho từng người nói.
Chọn Đóng bảng hoặc nhấn Esc để mở rộng ô kịch bản. Mức 0 giữ nguyên cao độ.
Chỉnh khoảng nghỉ giữa các lượt trong mục Nhịp hội thoại.</li>
<li>Trong ứng dụng desktop, mở mục Giọng nói và chọn Tải tệp giọng nói để chuẩn bị cả bốn
giọng cùng lúc. Sau đó chọn Tạo âm thanh để nghe thử. Bản có giọng thường sẽ tải
tệp Kokoro khi cần. Chọn Dừng tạo âm thanh để hủy lượt tạo và giữ bản nghe trước.</li>
<li>Lưu dự án để giữ kịch bản và thiết lập. Lượt tạo thành công lưu bản WAV mới nhất.
Chọn Lưu WAV hoặc Lưu MP3 để xuất tệp ra ngoài dự án. MP3 cần FFmpeg cục bộ
với libmp3lame trên PATH.</li>
<li>Mở mục Dự án để xem dung lượng, mở lại hoặc xóa dự án. Tệp đã xuất và bộ nhớ
đệm giọng được giữ riêng. Cài đặt đổi ngôn ngữ giao diện.</li></ol>
<h2>Quyền riêng tư và giấy phép</h2>
<p>Văn bản và âm thanh được xử lý trên máy. Ứng dụng dùng HTTPS để tải tệp mô
hình hoặc bộ chạy đã được chỉ định từ Hugging Face và GitHub.</p>
<p>Mã dự án phát hành theo giấy phép MIT. Các thư viện và tài nguyên mô hình
có giấy phép riêng. Dùng các nút bên dưới để đọc tài liệu trên máy.</p>""",
    'Project license': 'Giấy phép dự án',
    'Detailed user guide': 'Hướng dẫn chi tiết',
    'This help document is missing from this installation.': 'Bản cài này thiếu tệp trợ giúp.',
    'Dependency licenses': 'Giấy phép thư viện',
    'Privacy policy': 'Chính sách quyền riêng tư',
    'Code signing policy': 'Chính sách ký số',
}

GUIDE = """<h2>User guide</h2>
<ol><li>Choose New project, name the project and enter English prose or dialogue.
Use <b>Name: Text</b> for a dialogue with more than one speaker.</li>
<li>Open Characters in Studio to choose a voice and pitch for each speaker.
Choose Close panel or press Esc to give the script more room. Zero keeps the original pitch.
Set the gap between turns under Dialogue timing. Use <b>[pause]</b>
for a short pause within a line or <b>[pause=0.5]</b> for half a second.
Enable Balance speaker volume to bring quieter and louder voices closer together.
</li>
<li>In the desktop app, open Voices and choose Download voice files to prepare all four
voices together. Select Generate audio to preview them. Builds with standard
voices download Kokoro assets as needed. Choose Stop generating to cancel a
generation and keep the previous preview.</li>
<li>Save the project to keep the script and settings. Each successful generation
saves the latest WAV in the project. Use Save WAV or Save MP3 to export a separate
file. MP3 requires local FFmpeg with libmp3lame on PATH.</li>
<li>Use Projects to see sizes, reopen projects or delete them. Exports and the model
cache are stored separately. Use Settings to change the interface language.</li></ol>
<h2>Privacy and licensing</h2>
<p>Text and audio are processed on your computer. The app downloads approved
model or runtime files from Hugging Face and GitHub over HTTPS.</p>
<p>The project is MIT licensed. Libraries and model assets have their own terms.
Use the buttons below to read the guide and notices offline.</p>"""

DOCUMENTS = (
    ('Detailed user guide', 'docs/USER_GUIDE.md'),
    ('Project license', 'LICENSE'),
    ('Dependency licenses', 'docs/PUBLIC_DEPENDENCIES.md'),
    ('Privacy policy', 'docs/PRIVACY.md'),
    ('Code signing policy', 'docs/SIGNING_WINDOWS.md'),
)
