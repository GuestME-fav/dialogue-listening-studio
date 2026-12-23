"""Reduce large timing swings in expressive speech without changing pitch."""

import re

import numpy as np

from .audio import SAMPLE_RATE
from .cancellation import GenerationControl

_WORD = re.compile(r"\b[^\W_]+(?:['’\-][^\W_]+)*\b")


def _stretch(
    samples: np.ndarray, rate: float, control: GenerationControl | None
) -> np.ndarray:
    hop = SAMPLE_RATE // 50
    # Align overlapping speech frames before blending. Resampling the entire
    # waveform would raise or lower the character's pitch with the speed.
    search = hop // 2
    stride = 4
    length = round(samples.size / rate)
    source = np.pad(samples, (search, 3 * hop))
    output = np.empty(length + 2 * hop, dtype=np.float32)
    output[: 2 * hop] = source[search : search + 2 * hop]
    blend = np.linspace(0, 1, hop, dtype=np.float32)
    for offset in range(hop, length, hop):
        if control is not None:
            control.check()
        center = round(offset * rate) + search
        tail = output[offset : offset + hop]
        reference = tail[::stride]
        block = source[center - search : center + search + hop : stride]
        if np.any(reference):
            scores = np.correlate(block, reference)
            energy = np.correlate(block**2, np.ones(reference.size, np.float32))
            shift = stride * int(np.argmax(scores / np.sqrt(energy + 1e-8))) - search
        else:
            shift = 0
        start = center + shift
        frame = source[start : start + 2 * hop]
        tail[:] = tail * (1 - blend) + frame[:hop] * blend
        output[offset + hop : offset + 2 * hop] = frame[hop:]
    return output[:length]


def steady_pace(
    samples: np.ndarray, text: str, control: GenerationControl | None = None
) -> np.ndarray:
    """Shorten long edge gaps and adjust only unusually fast or slow phrases."""
    window = SAMPLE_RATE // 100
    blocks = samples.size // window
    if blocks < 20:
        return samples
    envelope = np.abs(samples[: blocks * window]).reshape(blocks, window).max(axis=1)
    active = np.flatnonzero(envelope >= max(0.001, float(envelope.max()) * 0.01))
    if not active.size:
        return samples
    start = max(0, (int(active[0]) - 10) * window)
    end = min(samples.size, (int(active[-1]) + 15) * window)
    speech = samples[start:end]
    words = len(_WORD.findall(text))
    if words < 5 or speech.size < SAMPLE_RATE // 2:
        return speech
    words_per_minute = 60 * words * SAMPLE_RATE / speech.size
    rate = max(0.88, min(1.25, max(105, min(185, words_per_minute)) / words_per_minute))
    if control is not None:
        control.check()
    return speech if rate == 1 else _stretch(speech, rate, control)
