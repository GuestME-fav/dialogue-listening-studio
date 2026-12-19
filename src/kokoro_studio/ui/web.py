"""Local multi-speaker English listening studio. Run: python app.py"""

import atexit
from base64 import b64encode
from pathlib import Path

import gradio as gr

from kokoro_studio.branding import APP_NAME, LOGO_PATH
from kokoro_studio.core.generation import generate_audio
from kokoro_studio.core.voices import VOICES
from kokoro_studio.runtime.export import export_mp3
from kokoro_studio.runtime.kokoro import synthesize
from kokoro_studio.runtime.session import AudioSession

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


def generate(
    dialogue,
    speaker1,
    voice1,
    speaker2,
    voice2,
    speaker3,
    voice3,
    speaker4,
    voice4,
    speed,
    pause,
):
    try:
        assignments = [
            (speaker1, voice1),
            (speaker2, voice2),
            (speaker3, voice3),
            (speaker4, voice4),
        ]
        result = generate_audio(
            dialogue,
            assignments,
            float(speed),
            float(pause),
            AUDIO_SESSION.path,
            engine=synthesize,
            allow_unlabeled=False,
        )
        message = (
            f'Đã tạo {result.turn_count} lượt thoại · {result.duration:.1f} giây · '
            f'{result.speaker_count} nhân vật. '
        )
        message += 'Bản WAV tạm đã sẵn sàng; bấm nút tải tương ứng để tải WAV hoặc MP3.'
        path = Path(result.wav_path)
        playback_file = gr.FileData(
            path=str(path), orig_name=path.name, mime_type='audio/wav'
        )
        return playback_file.model_dump(), result.wav_path, message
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


with gr.Blocks(title=APP_NAME, analytics_enabled=False) as demo:
    logo = b64encode(LOGO_PATH.read_bytes()).decode('ascii')
    gr.HTML(
        '<header style="display:flex;gap:12px;align-items:center">'
        f'<img src="data:image/png;base64,{logo}" width="44" height="44" alt="">'
        f'<h1 style="margin:0">{APP_NAME}</h1></header>'
    )
    gr.Markdown('Tạo bài nghe tiếng Anh nhiều nhân vật, chạy trên máy của bạn.')
    dialogue = gr.Textbox(
        label='Kịch bản hội thoại (Tên: Lời thoại)', lines=15, value=SAMPLE
    )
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
        speed = gr.Slider(
            minimum=0.7,
            maximum=1.2,
            value=0.9,
            step=0.05,
            label='Tốc độ đọc · 0.90 phù hợp thử nghiệm A2',
        )
        pause = gr.Slider(
            minimum=0,
            maximum=3,
            value=0.6,
            step=0.1,
            label='Khoảng nghỉ giữa các lượt thoại (giây)',
        )
    button = gr.Button('Tạo hội thoại', variant='primary')
    status = gr.Textbox(label='Trạng thái', interactive=False)
    playback = gr.Audio(label='Nghe thử bản WAV', type='filepath')
    wav_path = gr.State()
    with gr.Row():
        wav_file = gr.DownloadButton('Tải WAV')
        mp3_file = gr.DownloadButton('Tải MP3')
    button.click(
        generate,
        inputs=[
            dialogue,
            speaker1,
            voice1,
            speaker2,
            voice2,
            speaker3,
            voice3,
            speaker4,
            voice4,
            speed,
            pause,
        ],
        outputs=[playback, wav_path, status],
        # Generated PCM WAV is already playable, even when only ffmpeg is present.
        postprocess=False,
        concurrency_limit=1,
    )
    wav_file.click(download_wav, inputs=wav_path, outputs=wav_file)
    mp3_file.click(download_mp3, inputs=wav_path, outputs=mp3_file)


def main():
    demo.launch(
        server_name='127.0.0.1',
        server_port=7860,
        inbrowser=True,
        share=False,
        enable_monitoring=False,
        run_history=False,
        mcp_server=False,
        pwa=False,
        ssr_mode=False,
        footer_links=[],
        favicon_path=str(LOGO_PATH),
        theme=gr.themes.Default(
            font=['system-ui', 'sans-serif'], font_mono=['monospace']
        ),
    )
