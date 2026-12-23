import numpy as np
import pytest

from kokoro_studio.core.audio import SAMPLE_RATE
from kokoro_studio.core.pace import steady_pace


def tone(seconds):
    times = np.arange(round(seconds * SAMPLE_RATE)) / SAMPLE_RATE
    return (0.2 * np.sin(2 * np.pi * 220 * times)).astype(np.float32)


@pytest.mark.parametrize(('duration', 'expected'), [(1.5, 1.5 / 0.88), (8, 8 / 1.25)])
def test_steady_pace_changes_extremes_without_moving_pitch(duration, expected):
    phrase = 'Please read the next page after the short break.'
    paced = steady_pace(tone(duration), phrase)
    assert paced.size / SAMPLE_RATE == pytest.approx(expected, abs=0.002)
    middle = paced[SAMPLE_RATE // 4 : -SAMPLE_RATE // 4]
    spectrum = np.abs(np.fft.rfft(middle * np.hanning(middle.size)))
    pitch = np.argmax(spectrum) * SAMPLE_RATE / middle.size
    assert pitch == pytest.approx(220, abs=2)


def test_steady_pace_keeps_normal_timing_and_reduces_edge_gaps():
    natural = tone(4)
    phrase = 'Please read the next page after the short break.'
    assert np.array_equal(steady_pace(natural, phrase), natural)
    gap = np.zeros(SAMPLE_RATE, dtype=np.float32)
    padded = np.concatenate([gap, natural, gap])
    result = steady_pace(padded, phrase)
    assert 4 < result.size / SAMPLE_RATE < 4.3
