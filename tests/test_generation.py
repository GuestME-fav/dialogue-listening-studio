from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from kokoro_studio.core.cancellation import GenerationCancelled, GenerationControl
from kokoro_studio.core.direction import Direction
from kokoro_studio.core.generation import generate_audio
from kokoro_studio.core.voices import VOICES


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


def test_cancelling_later_turn_cleans_the_partial_wav(tmp_path):
    control = GenerationControl()
    earlier = tmp_path / 'earlier.wav'
    earlier.write_bytes(b'previous result')
    calls = []

    def engine(text, *_):
        calls.append(text)
        if len(calls) == 2:
            assert control.stop()
        return np.ones(100, dtype=np.float32)

    with pytest.raises(GenerationCancelled):
        generate_audio(
            'A: First.\nA: Second.\nA: Third.',
            [('A', 'US female · Heart')],
            1,
            0,
            tmp_path,
            engine=engine,
            control=control,
        )
    assert calls == ['First.', 'Second.']
    assert list(tmp_path.iterdir()) == [earlier]
    assert earlier.read_bytes() == b'previous result'
    with pytest.raises(GenerationCancelled):
        control.begin_save()
    new_control = GenerationControl()
    new_control.begin_save()
    assert not new_control.stop()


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


def test_inline_pauses_are_silent_and_keep_turn_order(tmp_path):
    spoken = []

    def engine(text, voice, _speed):
        spoken.append((text, voice))
        return np.full(24, 0.25, np.float32)

    result = generate_audio(
        'A: Hello. [pause] Stay. [ngừng nhẹ]\nB: Please wait. [pause=0.5] Thanks.',
        [('A', 'US female · Heart'), ('B', 'UK male · George')],
        1,
        0.1,
        tmp_path,
        engine=engine,
    )
    samples, sample_rate = sf.read(result.wav_path)
    assert spoken == [
        ('Hello.', 'af_heart'),
        ('Stay.', 'af_heart'),
        ('Please wait.', 'bm_george'),
        ('Thanks.', 'bm_george'),
    ]
    assert result.turn_count == result.speaker_count == 2
    assert len(samples) == 96 + int(1.1 * sample_rate)
    assert not np.any(samples[24 : 24 + sample_rate // 4])
    assert np.count_nonzero(samples) == 96


@pytest.mark.parametrize(
    'text', ['Hello. [pause=3.1]', 'Hello. [pause=nan]', '[pause]']
)
def test_invalid_pause_cue_fails_before_synthesis(tmp_path, text):
    with pytest.raises(ValueError, match='pause'):
        generate_audio(
            text,
            [('A', 'US female · Heart')],
            1,
            0,
            tmp_path,
            engine=lambda *_: pytest.fail('Invalid cue reached the engine'),
        )
    assert not list(tmp_path.iterdir())


def test_balance_applies_one_gain_per_speaker_with_peak_headroom(tmp_path):
    levels = {'Hello.': 0.08, 'Hello again.': 0.24, 'Quietly.': 0.04, 'Loudly.': 0.9}
    result = generate_audio(
        'A: Hello.\nB: Hello again.\nA: Quietly.\nA: Loudly.',
        [('A', 'US female · Heart'), ('B', 'UK male · George')],
        1,
        0,
        tmp_path,
        engine=lambda text, *_: np.full(24, levels[text], np.float32),
        balance_speakers=True,
    )
    samples, _ = sf.read(result.wav_path)
    assert samples.reshape(4, 24).mean(axis=1) == pytest.approx(
        [0.12, 0.12, 0.06, 0.89], abs=1 / 32768
    )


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


def test_inline_directions_keep_character_identity_and_reset_each_turn(tmp_path):
    calls = []

    def directed(text, direction):
        calls.append((text, direction))
        return np.full(48, 0.1, dtype=np.float32)

    alex = Direction('aiden', 'Warm', 'calm', 'Subtle')
    morgan = Direction('ryan', 'Measured')
    voice = next(iter(VOICES))
    result = generate_audio(
        'Alex: Hello. [angry=strong][pause=0.25]Wait. [neutral] All right.\n'
        'Morgan: [sob] It is fine.\nAlex: We can go.',
        [('Alex', voice), ('Morgan', voice)],
        1,
        0,
        tmp_path,
        engine=lambda *_: pytest.fail('unexpected Kokoro call'),
        directions={'Alex': alex, 'Morgan': morgan},
        directed_engine=directed,
    )
    assert calls == [
        ('Hello.', alex),
        ('Wait.', Direction('aiden', 'Warm', 'angry', 'Strong')),
        ('All right.', Direction('aiden', 'Warm', 'neutral', 'Subtle')),
        ('It is fine.', Direction('ryan', 'Measured', 'sob')),
        ('We can go.', alex),
    ]
    audio, rate = sf.read(result.wav_path)
    assert rate == 24000
    assert len(audio) == 48 * 5 + 6000
    assert not audio[48:6048].any()


def test_invalid_direction_on_later_turn_prevents_synthesis(tmp_path):
    speaker = 'Alex'
    for line in ('Hello [angry=maximum] there.', 'Hello [laugh]'):
        with pytest.raises(ValueError):
            generate_audio(
                f'Alex: Ready.\nAlex: {line}',
                [(speaker, next(iter(VOICES)))],
                1,
                0,
                tmp_path,
                engine=lambda *_: pytest.fail('unexpected Kokoro call'),
                directed_engine=lambda *_: pytest.fail('unexpected expressive call'),
                directions={speaker: Direction()},
            )
    assert not list(tmp_path.iterdir())
