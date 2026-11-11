"""Local multi-speaker English listening studio. Run: python app.py"""
import atexit
import threading
import gradio as gr

from dialogue_parser import parse_dialogue, validate_speakers
from tts_engine import VOICES, synthesize
from audio_processor import join_turns, export_audio, export_mp3, SAMPLE_RATE
from audio_session import AudioSession

LOCK = threading.Lock()
AUDIO_SESSION = AudioSession()
atexit.register(AUDIO_SESSION.close)

SAMPLE = """Rosy: Hey Emily! How was your trip to the mall yesterday? Did your mother or sister go with you?

Emily: My mother was busy at work and my sister had to study, so I actually went with my best friend, Sarah.

Rosy: Oh, nice! Did you two end up buying any new clothes? I know you were looking for a jacket.

Emily: We spent over an hour browsing through different clothing shops, but everything was far too expensive, so we didn't get any clothes.

Rosy: That's a pity. Did you leave empty-handed then?

Emily: Not completely! I picked up a lovely blue shoulder bag that was on sale.

Rosy: Great find! How was the restaurant you wanted to try for lunch?

Emily: Well, the food was tasty and the atmosphere wasn't noisy, but the problem was the service. We had to wait a long time just to get a table and receive our meals.

Rosy: Oh no! Did you still have time to watch that movie afterwards?

Emily: Yes! We got to the cinema just in time for the 2:00 p.m. showing. The film lasted two hours, so it ended right at 4:00 p.m."""


def generate(dialogue, speaker1, voice1, speaker2, voice2, speaker3, voice3,
             speaker4, voice4, speed, pause):
    try:
        turns = parse_dialogue(dialogue)
        names_and_voices = [(str(n).strip(), VOICES[v]) for n, v in [
            (speaker1, voice1), (speaker2, voice2), (speaker3, voice3), (speaker4, voice4)
        ] if str(n).strip()]
        name_list = [n for n, _ in names_and_voices]
        if len(set(name_list)) != len(name_list):
            raise ValueError('Tên nhân vật bị trùng nhau trong phần cấu hình giọng.')
        voice_map = dict(names_and_voices)
        validate_speakers(turns, voice_map)
        # Prevent concurrent requests from overwriting the same output files.
        with LOCK:
            segments = [synthesize(t.text, voice_map[t.speaker], float(speed)) for t in turns]
            audio = join_turns(segments, float(pause))
            wav = export_audio(audio, AUDIO_SESSION.path)
        duration = len(audio) / SAMPLE_RATE
        message = (f'Đã tạo {len(turns)} lượt thoại · {duration:.1f} giây · '
                   f'{len(set(t.speaker for t in turns))} nhân vật. ')
        message += 'Bản WAV tạm đã sẵn sàng; bấm nút tải tương ứng để tải WAV hoặc MP3.'
        return wav, wav, message
    except Exception as exc:
        raise gr.Error(str(exc)) from exc


def download_mp3(wav_path):
    if not wav_path:
        raise gr.Error('Hãy tạo hội thoại trước khi tải MP3.')
    try:
        return export_mp3(wav_path)
    except Exception as exc:
        raise gr.Error(str(exc)) from exc


def download_wav(wav_path):
    if not wav_path:
        raise gr.Error('Hãy tạo hội thoại trước khi tải WAV.')
    return wav_path


with gr.Blocks(title='Kokoro Listening Studio') as demo:
    gr.Markdown('# Kokoro Listening Studio\nTạo bài nghe tiếng Anh nhiều nhân vật, chạy trên máy của bạn.')
    dialogue = gr.Textbox(label='Kịch bản hội thoại (Tên: Lời thoại)', lines=15, value=SAMPLE)
    gr.Markdown('### Phân vai — để trống tên nhân vật không sử dụng')
    labels = list(VOICES)
    with gr.Row():
        speaker1 = gr.Textbox(label='Nhân vật 1', value='Rosy')
        voice1 = gr.Dropdown(labels, label='Giọng nhân vật 1', value='Nữ Mỹ · Heart')
        speaker2 = gr.Textbox(label='Nhân vật 2', value='Emily')
        voice2 = gr.Dropdown(labels, label='Giọng nhân vật 2', value='Nữ Mỹ · Bella')
    with gr.Row():
        speaker3 = gr.Textbox(label='Nhân vật 3 (tùy chọn)', value='')
        voice3 = gr.Dropdown(labels, label='Giọng nhân vật 3', value='Nữ Mỹ · Nicole')
        speaker4 = gr.Textbox(label='Nhân vật 4 (tùy chọn)', value='')
        voice4 = gr.Dropdown(labels, label='Giọng nhân vật 4', value='Nữ Mỹ · Sarah')
    with gr.Row():
        speed = gr.Slider(minimum=0.7, maximum=1.2, value=0.9, step=0.05,
                          label='Tốc độ đọc · 0.90 phù hợp thử nghiệm A2')
        pause = gr.Slider(minimum=0, maximum=3, value=0.6, step=0.1,
                          label='Khoảng nghỉ giữa các lượt thoại (giây)')
    button = gr.Button('Tạo hội thoại', variant='primary')
    status = gr.Textbox(label='Trạng thái', interactive=False)
    playback = gr.Audio(label='Nghe thử bản WAV', type='filepath')
    wav_path = gr.State()
    with gr.Row():
        wav_file = gr.DownloadButton('Tải WAV')
        mp3_file = gr.DownloadButton('Tải MP3')
    button.click(generate, inputs=[dialogue, speaker1, voice1, speaker2, voice2,
                                  speaker3, voice3, speaker4, voice4, speed, pause],
                 outputs=[playback, wav_path, status], concurrency_limit=1)
    wav_file.click(download_wav, inputs=wav_path, outputs=wav_file)
    mp3_file.click(download_mp3, inputs=wav_path, outputs=mp3_file)

if __name__ == '__main__':
    demo.launch(server_name='127.0.0.1', server_port=7860, inbrowser=True)
