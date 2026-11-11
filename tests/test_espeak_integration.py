import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import soundfile as sf

from audio_processor import SAMPLE_RATE, export_audio
from tts_engine import _ensure_espeak_data, get_pipeline, synthesize


def test_real_espeak_phonemization_and_kokoro_wav(tmp_path):
    data_dir = _ensure_espeak_data()
    assert str(data_dir).isascii()
    assert (data_dir / 'phontab').is_file()
    assert _ensure_espeak_data() == data_dir

    manifest = json.loads((data_dir.parent / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest['loader_version']
    assert manifest['files']
    assert all(
        record['path'] and record['size'] > 0 and len(record['sha256']) == 64
        for record in manifest['files']
    )

    pipeline = get_pipeline('a')
    phonemes = pipeline.g2p.fallback.backend.phonemize(['Hello, world.'])
    assert phonemes and phonemes[0].strip()

    audio = synthesize('Hello, world.', 'af_heart', 1.0)
    assert audio.size > 0
    assert np.isfinite(audio).all()
    assert np.max(np.abs(audio)) > 1e-3
    assert np.sqrt(np.mean(np.square(audio))) > 1e-4

    unicode_audio_dir = tmp_path / 'âm thanh'
    wav_path = Path(export_audio(audio, unicode_audio_dir))
    decoded, sample_rate = sf.read(wav_path)
    assert sample_rate == SAMPLE_RATE == 24_000
    assert decoded.size > 0
    assert np.isfinite(decoded).all()
    assert np.max(np.abs(decoded)) > 1e-3
