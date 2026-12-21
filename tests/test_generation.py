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


def test_pitch_follows_speaker_when_using_the_same_voice(tmp_path):
    rate = 24000
    source = 0.2 * np.sin(2 * np.pi * 440 * np.arange(rate) / rate)
    pitches = {'A': -6, 'B': 3, 'C': 0, 'D': 6}
    order = 'DABCDA'
    result = generate_audio(
        '\n'.join(f'{name}: Hello.' for name in order),
        [(f' {name} ', 'US female · Heart') for name in pitches],
        1,
        0,
        tmp_path,
        engine=lambda *_: source,
        speaker_pitches=pitches,
    )
    samples, sample_rate = sf.read(result.wav_path)
    assert sample_rate == rate and result.duration == len(order)
    for clip, name in zip(samples.reshape(-1, rate), order, strict=True):
        middle = clip[2400:-2400]
        peak = np.abs(np.fft.rfft(middle * np.hanning(middle.size))).argmax()
        assert peak * rate / middle.size == pytest.approx(
            440 * 2 ** (pitches[name] / 12), abs=3
        )


@pytest.mark.parametrize('invalid_pitch', [-7, 7, 0.5])
def test_invalid_speaker_pitch_never_reaches_engine(tmp_path, invalid_pitch):
    with pytest.raises(ValueError, match='Pitch must be between'):
        generate_audio(
            'Hello.',
            [('A', 'US female · Heart')],
            1,
            0,
            tmp_path,
            engine=lambda *_: pytest.fail('Invalid pitch reached the engine'),
            speaker_pitches={'A': invalid_pitch},
        )
    assert not list(tmp_path.iterdir())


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
