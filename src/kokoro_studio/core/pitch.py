"""Shift PCM pitch in semitones without changing its sample count."""

import numpy as np


def shift_pitch(samples: np.ndarray, semitones: int) -> np.ndarray:
    if not -6 <= semitones <= 6:
        raise ValueError('Pitch must be between -6 and 6 semitones.')
    if not semitones or samples.size < 2:
        return samples

    # Stretch before resampling so pitch and dialogue timing stay independent.
    ratio = 2 ** (semitones / 12)
    frame_size = 1024
    hop = frame_size // 4
    pad = frame_size // 2
    window = np.hanning(frame_size)
    audio = np.pad(samples, (pad, frame_size + pad))
    stretched_length = int(np.ceil(samples.size * ratio)) + 1
    stretched_pad = round(pad * ratio)
    positions = (
        np.arange(int(np.ceil((stretched_length + stretched_pad) / hop))) / ratio
    )
    stretched = np.zeros(positions.size * hop + frame_size)
    weights = np.zeros_like(stretched)
    expected_phase = 2 * np.pi * hop * np.arange(frame_size // 2 + 1) / frame_size
    frame_index = -1

    for index, position in enumerate(positions):
        left = min(int(position), (audio.size - frame_size) // hop - 1)
        if left != frame_index:
            start = left * hop
            current = np.fft.rfft(audio[start : start + frame_size] * window)
            following = np.fft.rfft(
                audio[start + hop : start + hop + frame_size] * window
            )
            phase_delta = np.angle(following) - np.angle(current) - expected_phase
            phase_delta -= 2 * np.pi * np.round(phase_delta / (2 * np.pi))
            if frame_index < 0:
                phase = np.angle(current)
            frame_index = left
        blend = min(position - left, 1)
        magnitude = (1 - blend) * np.abs(current) + blend * np.abs(following)
        frame = np.fft.irfft(magnitude * np.exp(1j * phase), n=frame_size)
        span = slice(index * hop, index * hop + frame_size)
        stretched[span] += frame * window
        weights[span] += window * window
        phase += expected_phase + phase_delta

    useful = slice(stretched_pad, stretched_pad + stretched_length)
    shifted = stretched[useful] / np.maximum(weights[useful], 1e-8)
    result = np.interp(
        np.arange(samples.size) * ratio, np.arange(stretched_length), shifted
    )
    return result.astype(np.float32)
