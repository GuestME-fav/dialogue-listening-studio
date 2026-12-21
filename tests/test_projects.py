import numpy as np
import pytest

from kokoro_studio.core.pitch import shift_pitch
from kokoro_studio.runtime.projects import Draft, ProjectConflict, ProjectStore


def test_project_storage_reclaims_deleted_audio_and_preserves_exports(tmp_path):
    draft = Draft('Bài nghe', 'Hello!', [['Rosy', 'US female · Heart']], 0.9, 0.6, 3)
    database = tmp_path / 'projects.sqlite3'
    store = ProjectStore(database)
    wav = tmp_path / 'user-export.wav'
    wav.write_bytes(b'local audio' * 100_000)
    saved = store.save(draft, wav=wav)
    occupied = database.stat().st_size
    second = ProjectStore(database)
    opened, restored, preview = second.open(saved.id, tmp_path)
    assert restored == draft
    assert preview and (tmp_path / preview).read_bytes() == wav.read_bytes()

    revised = second.save(draft, opened)
    with pytest.raises(ProjectConflict, match='project changed'):
        store.delete(saved)
    store.delete(revised)
    assert store.list() == []
    assert database.stat().st_size < occupied
    assert wav.stat().st_size > 1_000_000


@pytest.mark.parametrize('semitones', [-5, 5])
def test_pitch_shifts_frequency_with_constant_sample_count(semitones):
    rate = 24000
    tone = np.sin(2 * np.pi * 440 * np.arange(rate) / rate).astype(np.float32)
    result = shift_pitch(tone, semitones)
    middle = result[2400:-2400]
    peak = np.abs(np.fft.rfft(middle * np.hanning(middle.size))).argmax()
    frequency = peak * rate / middle.size
    assert result.shape == tone.shape
    assert np.isfinite(result).all()
    assert frequency == pytest.approx(440 * 2 ** (semitones / 12), abs=3)
