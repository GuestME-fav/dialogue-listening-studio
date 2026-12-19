"""Assemble Kokoro's 24 kHz float audio into playable files."""

import uuid
import wave
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np

SAMPLE_RATE = 24000


def _silence(pause_seconds: float) -> np.ndarray:
    if not 0 <= pause_seconds <= 5:
        raise ValueError('Pauses must be between 0 and 5 seconds.')
    return np.zeros(round(pause_seconds * SAMPLE_RATE), dtype=np.float32)


def join_turns(segments: list[np.ndarray], pause_seconds: float) -> np.ndarray:
    if not segments:
        raise ValueError('There are no audio clips to join.')
    silence = _silence(pause_seconds)
    parts = []
    for idx, segment in enumerate(segments):
        data = np.asarray(segment, dtype=np.float32).reshape(-1)
        if data.size == 0:
            raise ValueError(f'Audio clip {idx + 1} is empty.')
        if idx:
            parts.append(silence)
        parts.append(data)
    return np.concatenate(parts)


@contextmanager
def _stage_wav(output_dir: Path) -> Iterator[tuple[Path, Path]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    name = f'Listening_Dialogue_{uuid.uuid4().hex}'
    wav = output_dir / f'{name}.wav'
    partial = output_dir / f'.{name}.partial.wav'
    try:
        yield partial, wav
        partial.replace(wav)
    finally:
        partial.unlink(missing_ok=True)


def export_audio(audio: np.ndarray, output_dir: Path) -> str:
    data = np.asarray(audio)
    if data.ndim not in (1, 2):
        raise ValueError(
            'Audio must be a one-dimensional sample array or a two-dimensional samples-by-channels array.'
        )
    channels = data.shape[1] if data.ndim == 2 else 1
    with _stage_wav(output_dir) as (partial, wav):
        with wave.open(str(partial), 'wb') as writer:
            writer.setparams((channels, 2, SAMPLE_RATE, 0, 'NONE', 'not compressed'))
            _write_pcm(writer, data)
    return str(wav)


def _write_pcm(writer: wave.Wave_write, audio: np.ndarray) -> None:
    if audio.dtype.kind == 'f':
        if not np.isfinite(audio).all():
            raise ValueError('Audio contains invalid sample values.')
        audio = np.floor(np.clip(audio, -1, 32767 / 32768) * 32768)
    elif audio.dtype.kind == 'i' and audio.dtype.itemsize == 4:
        audio = audio >> 16
    elif audio.dtype.kind != 'i' or audio.dtype.itemsize != 2:
        raise ValueError('Unsupported audio sample format.')
    writer.writeframesraw(audio.astype(np.int16, copy=False).tobytes())


def export_turns(
    segments: Iterable[np.ndarray], pause_seconds: float, output_dir: Path
) -> tuple[str, int]:
    """Write validated mono clips as they arrive and publish a complete WAV."""
    silence = _silence(pause_seconds)
    with _stage_wav(output_dir) as (partial, wav):
        with wave.open(str(partial), 'wb') as writer:
            writer.setparams((1, 2, SAMPLE_RATE, 0, 'NONE', 'not compressed'))
            for index, clip in enumerate(segments):
                if index and silence.size:
                    _write_pcm(writer, silence)
                _write_pcm(writer, clip)
            frames = writer.getnframes()
            if not frames:
                raise ValueError('There are no audio clips to join.')
    return str(wav), frames
