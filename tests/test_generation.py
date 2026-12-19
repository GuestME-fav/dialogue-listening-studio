from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from kokoro_studio.core.generation import generate_audio


def test_four_speakers(tmp_path):
    calls = []

    def engine(text, voice, speed):
        calls.append((text, voice))
        return np.ones(100, dtype=np.float32) * 0.1

    roles = list(
        zip(
            'ABCD',
            [
                'US female · Heart',
                'US female · Bella',
                'US male · Adam',
                'UK male · George',
            ],
        )
    )
    result = generate_audio(
        'A: Hi\nB: Hey\nC: Hello\nD: Good morning',
        roles,
        0.9,
        0.1,
        tmp_path,
        engine=engine,
    )
    assert len(calls) == 4 and len(set(v for _, v in calls)) == 4
    data, sr = sf.read(result.wav_path)
    assert len(data) == 7600 and sr == 24000
    assert result.duration == len(data) / sr
    assert result.turn_count == result.speaker_count == 4


def test_single(tmp_path):
    result = generate_audio(
        'Meet at 4:00.',
        [('A', 'US female · Heart')],
        1,
        0,
        tmp_path,
        engine=lambda *_: np.ones(20),
    )
    assert Path(result.wav_path).exists()


def test_invalid(tmp_path):
    with pytest.raises(ValueError):
        generate_audio(
            'B: Hello',
            [('A', 'US female · Heart'), ('C', 'US female · Bella')],
            1,
            0,
            tmp_path,
            engine=lambda *_: np.ones(20),
        )
    assert not list(tmp_path.iterdir())


def test_single_speaker_with_spaces_in_the_label(tmp_path):
    scripts = []

    def engine(text, _voice, _speed):
        scripts.append(text)
        return np.ones(20)

    result = generate_audio(
        'A : Hello\n**A :** Goodbye',
        [('A', 'US female · Heart')],
        1,
        0,
        tmp_path,
        engine=engine,
    )
    assert scripts == ['Hello', 'Goodbye']
    assert result.turn_count == 2


def test_unknown_voice_reports_validation_error(tmp_path):
    with pytest.raises(ValueError, match='unsupported voice'):
        generate_audio(
            'A: Hello',
            [('A', 'unknown')],
            1,
            0,
            tmp_path,
            engine=lambda *_: pytest.fail('Invalid voice reached the engine'),
        )
    assert not list(tmp_path.iterdir())


def test_failed_later_turn_removes_partial_wav_and_keeps_previous_result(tmp_path):
    roles = [('A', 'US female · Heart')]
    previous = Path(
        generate_audio(
            'Hello.', roles, 1, 0, tmp_path, engine=lambda *_: np.ones(20)
        ).wav_path
    )
    saved_audio = previous.read_bytes()

    def engine(text, _voice, _speed):
        if text == 'Second.':
            assert len(list(tmp_path.glob('*.partial.wav'))) == 1
            raise RuntimeError('Second turn failed')
        return np.ones(100)

    with pytest.raises(RuntimeError, match='Second turn failed'):
        generate_audio('A: First.\nA: Second.', roles, 1, 0.3, tmp_path, engine=engine)

    assert list(tmp_path.iterdir()) == [previous]
    assert previous.read_bytes() == saved_audio
