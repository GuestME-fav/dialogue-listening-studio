import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pytest
import soundfile as sf

import audio_processor
from audio_processor import export_audio, export_mp3
from audio_session import AudioSession


def test_generate_keeps_playback_temporary_until_explicit_download(tmp_path, monkeypatch):
    import app

    session = AudioSession(tmp_path / 'managed')
    monkeypatch.setattr(app, 'AUDIO_SESSION', session)
    synthesized = iter([
        np.array([0.1, 0.2], dtype=np.float32),
        np.array([0.3, 0.4], dtype=np.float32),
        np.array([0.1, 0.2], dtype=np.float32),
        np.array([0.3, 0.4], dtype=np.float32),
    ])
    monkeypatch.setattr(app, 'synthesize', lambda *args: next(synthesized))
    args = (
        'Rosy: Hi\nEmily: Hello',
        'Rosy', 'Nữ Mỹ · Heart', 'Emily', 'Nữ Mỹ · Bella',
        '', 'Nữ Mỹ · Nicole', '', 'Nữ Mỹ · Sarah', 0.9, 0.1,
    )

    playback, first_wav, _ = app.generate(*args)
    playback2, second_wav, _ = app.generate(*args)
    decoded, sample_rate = sf.read(playback)

    assert playback == first_wav
    assert playback2 == second_wav
    assert playback != playback2
    assert Path(playback).parent == session.path
    assert sample_rate == audio_processor.SAMPLE_RATE
    assert len(decoded) == 2 * 2 + round(0.1 * sample_rate)
    assert decoded[0] == pytest.approx(0.1, abs=1 / 32768)
    assert np.all(decoded[2:2 + round(0.1 * sample_rate)] == 0)
    assert decoded[2 + round(0.1 * sample_rate)] == pytest.approx(0.3, abs=1 / 32768)
    assert not list(session.path.glob('*.mp3'))
    session.close()


def test_gradio_631_registers_generation_and_download_click_events():
    import app

    events = {event['api_name']: event for event in app.demo.config['dependencies']}

    assert app.gr.__version__ == '6.31.0'
    assert events['generate']['targets'] == [(app.button._id, 'click')]
    assert events['generate']['outputs'] == [
        app.playback._id, app.wav_path._id, app.status._id
    ]
    assert events['download_wav']['targets'] == [(app.wav_file._id, 'click')]
    assert events['download_wav']['inputs'] == [app.wav_path._id]
    assert events['download_wav']['outputs'] == [app.wav_file._id]
    assert events['download_mp3']['targets'] == [(app.mp3_file._id, 'click')]
    assert events['download_mp3']['inputs'] == [app.wav_path._id]
    assert events['download_mp3']['outputs'] == [app.mp3_file._id]


def test_interrupted_generation_does_not_leave_audio_files(tmp_path, monkeypatch):
    import app

    session = AudioSession(tmp_path / 'managed')
    monkeypatch.setattr(app, 'AUDIO_SESSION', session)
    monkeypatch.setattr(
        app, 'synthesize', lambda *args: (_ for _ in ()).throw(RuntimeError('stopped'))
    )
    args = (
        'Rosy: Hi', 'Rosy', 'Nữ Mỹ · Heart', 'Emily', 'Nữ Mỹ · Bella',
        '', 'Nữ Mỹ · Nicole', '', 'Nữ Mỹ · Sarah', 0.9, 0.1,
    )

    with pytest.raises(Exception, match='stopped'):
        app.generate(*args)

    assert list(session.path.iterdir()) == [session.path / '.session-lock']
    session.close()


def test_audio_exports_have_unique_names_and_playable_wav(tmp_path):
    audio = np.array([0.1, -0.1, 0.25], dtype=np.float32)

    first = Path(export_audio(audio, tmp_path))
    second = Path(export_audio(audio, tmp_path))
    decoded, sample_rate = sf.read(first)

    assert first != second
    assert first.is_file() and second.is_file()
    assert sample_rate == audio_processor.SAMPLE_RATE
    assert decoded.shape == audio.shape


def test_mp3_conversion_is_on_demand_and_cached(tmp_path, monkeypatch):
    wav = Path(export_audio(np.ones(32, dtype=np.float32), tmp_path))
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        Path(command[-1]).write_bytes(b'mock mp3')

    monkeypatch.setattr(audio_processor.shutil, 'which', lambda _: 'ffmpeg')
    monkeypatch.setattr(audio_processor.subprocess, 'run', fake_run)

    mp3 = Path(export_mp3(wav))
    assert mp3.read_bytes() == b'mock mp3'
    assert Path(export_mp3(wav)) == mp3
    assert len(calls) == 1
    assert wav.is_file()


def test_missing_ffmpeg_preserves_wav(tmp_path, monkeypatch):
    wav = Path(export_audio(np.ones(32, dtype=np.float32), tmp_path))
    monkeypatch.setattr(audio_processor.shutil, 'which', lambda _: None)

    with pytest.raises(RuntimeError, match='Không tìm thấy FFmpeg'):
        export_mp3(wav)

    assert wav.is_file()
    assert not wav.with_suffix('.mp3').exists()


def test_failed_mp3_conversion_leaves_wav_and_no_partial(tmp_path, monkeypatch):
    wav = Path(export_audio(np.ones(32, dtype=np.float32), tmp_path))
    monkeypatch.setattr(audio_processor.shutil, 'which', lambda _: 'ffmpeg')

    def fail_run(*args, **kwargs):
        raise audio_processor.subprocess.CalledProcessError(
            1, args[0], stderr='conversion failed'
        )

    monkeypatch.setattr(audio_processor.subprocess, 'run', fail_run)
    with pytest.raises(RuntimeError, match='conversion failed'):
        export_mp3(wav)

    assert wav.is_file()
    assert not wav.with_suffix('.mp3').exists()
    assert not list(tmp_path.glob('*.partial.mp3'))


def test_session_cleanup_removes_stale_only_and_preserves_user_download(tmp_path):
    root = tmp_path / 'managed'
    stale = root / 'session-old'
    stale.mkdir(parents=True)
    (stale / '.session-lock').write_bytes(b'\0')
    (stale / 'old.wav').write_bytes(b'temporary')
    user_download = tmp_path / 'downloaded.wav'
    user_download.write_bytes(b'user file')

    session = AudioSession(root)
    session_audio = session.path / 'current.wav'
    session_audio.write_bytes(b'temporary')
    assert not stale.exists()
    assert session.path.exists()
    session.close()

    assert not session.path.exists()
    assert user_download.read_bytes() == b'user file'


def test_startup_does_not_remove_another_active_session(tmp_path):
    root = tmp_path / 'managed'
    active = AudioSession(root)
    active_audio = active.path / 'still-in-use.wav'
    active_audio.write_bytes(b'active')

    second = AudioSession(root)
    assert active_audio.is_file()

    second.close()
    active.close()


def test_interrupted_wav_write_leaves_no_partial_file(tmp_path, monkeypatch):
    def fail_write(*args, **kwargs):
        raise RuntimeError('interrupted')

    monkeypatch.setattr(audio_processor.sf, 'write', fail_write)
    with pytest.raises(RuntimeError, match='interrupted'):
        export_audio(np.ones(8, dtype=np.float32), tmp_path)

    assert list(tmp_path.iterdir()) == []
