"""Assemble Kokoro's 24 kHz float audio into playable files."""
from pathlib import Path
import shutil
import subprocess
import threading
import uuid
import numpy as np
import soundfile as sf

SAMPLE_RATE = 24000
_MP3_LOCK = threading.Lock()


def join_turns(segments: list[np.ndarray], pause_seconds: float) -> np.ndarray:
    if not segments:
        raise ValueError('Không có đoạn âm thanh để ghép.')
    if not 0 <= pause_seconds <= 5:
        raise ValueError('Khoảng nghỉ phải từ 0 đến 5 giây.')
    silence = np.zeros(round(pause_seconds * SAMPLE_RATE), dtype=np.float32)
    parts = []
    for idx, segment in enumerate(segments):
        data = np.asarray(segment, dtype=np.float32).reshape(-1)
        if data.size == 0:
            raise ValueError(f'Đoạn âm thanh {idx+1} rỗng.')
        if idx:
            parts.append(silence)
        parts.append(data)
    return np.concatenate(parts)


def export_audio(audio: np.ndarray, output_dir: Path) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    name = f'Listening_Dialogue_{uuid.uuid4().hex}'
    wav = output_dir / f'{name}.wav'
    partial = output_dir / f'.{name}.partial.wav'
    try:
        sf.write(str(partial), audio, SAMPLE_RATE, subtype='PCM_16', format='WAV')
        partial.replace(wav)
    finally:
        partial.unlink(missing_ok=True)
    return str(wav)


def export_mp3(wav_path: str | Path) -> str:
    wav = Path(wav_path)
    if not wav.is_file():
        raise FileNotFoundError(f'Không tìm thấy bản WAV để chuyển đổi: {wav}')
    mp3 = wav.with_suffix('.mp3')
    with _MP3_LOCK:
        if mp3.is_file():
            return str(mp3)
        ffmpeg = shutil.which('ffmpeg')
        if ffmpeg is None:
            raise RuntimeError('Không tìm thấy FFmpeg. Cài FFmpeg để tải MP3; bản WAV vẫn được giữ nguyên.')
        partial = wav.with_name(f'.{wav.stem}.partial.mp3')
        try:
            subprocess.run(
                [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
                 '-i', str(wav), '-codec:a', 'libmp3lame', '-b:a', '192k', str(partial)],
                check=True, capture_output=True, text=True,
            )
            partial.replace(mp3)
        except subprocess.CalledProcessError as exc:
            detail = exc.stderr.strip() or str(exc)
            raise RuntimeError(f'FFmpeg không thể tạo MP3: {detail}') from exc
        except OSError as exc:
            raise RuntimeError(f'Không thể chạy FFmpeg: {exc}') from exc
        finally:
            partial.unlink(missing_ok=True)
        return str(mp3)
