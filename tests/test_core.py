import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pytest
from dialogue_parser import parse_dialogue, validate_speakers
from audio_processor import join_turns, SAMPLE_RATE, export_audio


def test_markdown_and_multiline():
    turns = parse_dialogue('**Rosy:** Hello!\nMore text.\n**Emily:** Hi!')
    assert [(t.speaker, t.text) for t in turns] == [('Rosy', 'Hello! More text.'), ('Emily', 'Hi!')]


def test_unmapped_speaker():
    with pytest.raises(ValueError, match='Emily'):
        validate_speakers(parse_dialogue('Rosy: Hello\nEmily: Hi'), {'Rosy':'af_heart'})


def test_pause_samples_and_export(tmp_path):
    clips = [np.ones(100, np.float32)*0.1, np.ones(200, np.float32)*0.2]
    audio = join_turns(clips, 0.6)
    assert len(audio) == 300 + round(.6 * SAMPLE_RATE)
    assert np.all(audio[100:100+round(.6 * SAMPLE_RATE)] == 0)
    wav = export_audio(audio, tmp_path)
    assert Path(wav).exists()


def test_invalid_start():
    with pytest.raises(ValueError):
        parse_dialogue('An unlabeled line')
