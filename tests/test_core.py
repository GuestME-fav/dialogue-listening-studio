from pathlib import Path

import numpy as np
import pytest

from kokoro_studio.core.audio import SAMPLE_RATE, export_audio, join_turns
from kokoro_studio.core.dialogue import parse_dialogue, validate_speakers


def test_markdown_and_multiline():
    turns = parse_dialogue('**Rosy:** Hello!\nMore text.\n**Emily:** Hi!')
    assert [(t.speaker, t.text) for t in turns] == [
        ('Rosy', 'Hello! More text.'),
        ('Emily', 'Hi!'),
    ]


def test_unmapped_speaker():
    with pytest.raises(ValueError, match='Emily'):
        validate_speakers(
            parse_dialogue('Rosy: Hello\nEmily: Hi'), {'Rosy': 'af_heart'}
        )


def test_pause_samples_and_export(tmp_path):
    clips = [np.ones(100, np.float32) * 0.1, np.ones(200, np.float32) * 0.2]
    audio = join_turns(clips, 0.6)
    assert len(audio) == 300 + round(0.6 * SAMPLE_RATE)
    assert np.all(audio[100 : 100 + round(0.6 * SAMPLE_RATE)] == 0)
    wav = export_audio(audio, tmp_path)
    assert Path(wav).exists()


def test_invalid_start():
    with pytest.raises(ValueError):
        parse_dialogue('An unlabeled line')
