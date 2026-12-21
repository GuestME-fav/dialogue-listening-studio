from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf

from kokoro_studio.core import audio as audio_processor
from kokoro_studio.core.audio import export_audio
from kokoro_studio.runtime import export
from kokoro_studio.runtime.export import export_mp3, save_export
from kokoro_studio.runtime.session import AudioSession


def test_frozen_macos_finds_native_homebrew_ffmpeg_when_path_omits_it(monkeypatch):
    monkeypatch.setattr(export, 'sys', SimpleNamespace(platform='darwin', frozen=True))
    paths = {'/opt/homebrew/bin/ffmpeg': '/opt/homebrew/bin/ffmpeg'}
    monkeypatch.setattr(export.shutil, 'which', paths.get)
    assert export._find_ffmpeg() == paths['/opt/homebrew/bin/ffmpeg']
    paths['ffmpeg'] = '/usr/local/bin/ffmpeg'
    assert export._find_ffmpeg() == paths['ffmpeg']
    paths.clear()
    assert export._find_ffmpeg() is None


@pytest.mark.legacy
def test_generate_keeps_playback_temporary_until_explicit_download(
    tmp_path, monkeypatch
):
    from kokoro_studio.ui import web as app

    session = AudioSession(tmp_path / 'managed')
    monkeypatch.setattr(app, 'AUDIO_SESSION', session)
    synthesized = iter(
        [
            np.array([0.1, 0.2], dtype=np.float32),
            np.array([0.3, 0.4], dtype=np.float32),
            np.array([0.1, 0.2], dtype=np.float32),
            np.array([0.3, 0.4], dtype=np.float32),
        ]
    )
    monkeypatch.setattr(app, 'synthesize', lambda *args: next(synthesized))
    args = (
        'Rosy: Hi\nEmily: Hello',
        'Rosy',
        'US female · Heart',
        'Emily',
        'US female · Bella',
        '',
        'US female · Nicole',
        '',
        'US female · Sarah',
        0.9,
        0.1,
    )

    playback, first_wav, _ = app.generate(*args)
    playback2, second_wav, _ = app.generate(*args)
    decoded, sample_rate = sf.read(playback['path'])

    assert playback['path'] == first_wav
    assert playback2['path'] == second_wav
    assert playback['mime_type'] == 'audio/wav'
    assert playback != playback2
    assert Path(playback['path']).parent == session.path
    assert sample_rate == audio_processor.SAMPLE_RATE
    assert len(decoded) == 2 * 2 + round(0.1 * sample_rate)
    assert decoded[0] == pytest.approx(0.1, abs=1 / 32768)
    assert np.all(decoded[2 : 2 + round(0.1 * sample_rate)] == 0)
    assert decoded[2 + round(0.1 * sample_rate)] == pytest.approx(0.3, abs=1 / 32768)
    assert not list(session.path.glob('*.mp3'))
    session.close()


@pytest.mark.legacy
def test_gradio_registers_generation_and_download_click_events():
    from kokoro_studio.ui import web as app

    events = {event['api_name']: event for event in app.demo.config['dependencies']}

    assert events['generate']['targets'] == [(app.button._id, 'click')]
    assert not app.demo.fns[events['generate']['id']].postprocess
    assert events['generate']['outputs'] == [
        app.playback._id,
        app.wav_path._id,
        app.status._id,
    ]
    assert events['download_wav']['targets'] == [(app.wav_file._id, 'click')]
    assert events['download_wav']['inputs'] == [app.wav_path._id]
    assert events['download_wav']['outputs'] == [app.wav_file._id]
    assert events['download_mp3']['targets'] == [(app.mp3_file._id, 'click')]
    assert events['download_mp3']['inputs'] == [app.wav_path._id]
    assert events['download_mp3']['outputs'] == [app.mp3_file._id]


@pytest.mark.legacy
def test_gradio_keeps_launch_private(monkeypatch):
    from kokoro_studio.ui import web as app

    launches = []
    monkeypatch.setattr(app.demo, 'launch', lambda **kwargs: launches.append(kwargs))
    app.main()
    settings = launches[0]
    assert not app.demo.config['analytics_enabled']
    assert settings['server_name'] == '127.0.0.1'
    for option in (
        'share',
        'enable_monitoring',
        'run_history',
        'mcp_server',
        'ssr_mode',
    ):
        assert settings[option] is False
    assert not settings['footer_links']
    assert 'https://' not in settings['theme']._get_theme_css()


@pytest.mark.legacy
def test_interrupted_generation_does_not_leave_audio_files(tmp_path, monkeypatch):
    from kokoro_studio.ui import web as app

    session = AudioSession(tmp_path / 'managed')
    monkeypatch.setattr(app, 'AUDIO_SESSION', session)
    monkeypatch.setattr(
        app, 'synthesize', lambda *args: (_ for _ in ()).throw(RuntimeError('stopped'))
    )
    args = (
        'Rosy: Hi',
        'Rosy',
        'US female · Heart',
        'Emily',
        'US female · Bella',
        '',
        'US female · Nicole',
        '',
        'US female · Sarah',
        0.9,
        0.1,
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

    monkeypatch.setattr(export, '_find_ffmpeg', lambda: 'ffmpeg')
    monkeypatch.setattr(export.subprocess, 'run', fake_run)

    mp3 = Path(export_mp3(wav))
    assert mp3.read_bytes() == b'mock mp3'
    assert Path(export_mp3(wav)) == mp3
    assert len(calls) == 1
    assert wav.is_file()


def test_missing_ffmpeg_preserves_wav(tmp_path, monkeypatch):
    wav = Path(export_audio(np.ones(32, dtype=np.float32), tmp_path))
    monkeypatch.setattr(export, '_find_ffmpeg', lambda: None)

    with pytest.raises(RuntimeError, match='FFmpeg was not found'):
        export_mp3(wav)

    assert wav.is_file()
    assert not wav.with_suffix('.mp3').exists()


def test_failed_mp3_conversion_leaves_wav_and_no_partial(tmp_path, monkeypatch):
    wav = Path(export_audio(np.ones(32, dtype=np.float32), tmp_path))
    monkeypatch.setattr(export, '_find_ffmpeg', lambda: 'ffmpeg')

    def fail_run(*args, **kwargs):
        raise export.subprocess.CalledProcessError(
            1, args[0], stderr='conversion failed'
        )

    monkeypatch.setattr(export.subprocess, 'run', fail_run)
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

    monkeypatch.setattr(audio_processor.wave.Wave_write, 'writeframesraw', fail_write)
    with pytest.raises(RuntimeError, match='interrupted'):
        export_audio(np.ones(8, dtype=np.float32), tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_interrupted_export_preserves_existing_user_file(tmp_path, monkeypatch):
    source = tmp_path / 'session.wav'
    source.write_bytes(b'new audio')
    target = tmp_path / 'Listening – sample.wav'
    target.write_bytes(b'old audio')

    def interrupted_copy(_source, partial):
        Path(partial).write_bytes(b'partial audio')
        raise OSError('disk full')

    with monkeypatch.context() as patches:
        patches.setattr(export.shutil, 'copyfile', interrupted_copy)
        with pytest.raises(OSError, match='disk full'):
            save_export(source, target)

    assert target.read_bytes() == b'old audio'
    assert not list(tmp_path.glob('*.part'))
    save_export(source, target)
    assert target.read_bytes() == b'new audio'


def test_export_without_overwrite_keeps_file_created_during_copy(tmp_path, monkeypatch):
    source = tmp_path / 'session.wav'
    source.write_bytes(b'new audio')
    target = tmp_path / 'Listening – sample.wav'

    def concurrent_copy(_source, partial):
        Path(partial).write_bytes(source.read_bytes())
        target.write_bytes(b'other audio')

    monkeypatch.setattr(export.shutil, 'copyfile', concurrent_copy)
    with pytest.raises(FileExistsError, match='Choose a different filename'):
        save_export(source, target, replace_existing=False)

    assert target.read_bytes() == b'other audio'
    assert not list(tmp_path.glob('*.part'))


def test_locked_file_does_not_prevent_starting_a_new_session(tmp_path, monkeypatch):
    root = tmp_path / 'managed'
    session = AudioSession(root)
    old_audio = session.path / 'in-use.wav'
    old_audio.write_bytes(b'open audio')
    original_unlink = Path.unlink

    def unlink_if_released(self, *args, **kwargs):
        if self == old_audio:
            raise PermissionError('in use')
        return original_unlink(self, *args, **kwargs)

    with monkeypatch.context() as patches:
        patches.setattr(Path, 'unlink', unlink_if_released)
        session.close()
        session.close()
        new_session = AudioSession(root)
        try:
            assert old_audio.is_file()
            assert new_session.path.is_dir()
        finally:
            new_session.close()

    with_released_audio = AudioSession(root)
    try:
        assert not session.path.exists()
    finally:
        with_released_audio.close()


def test_timed_out_mp3_conversion_cleans_partial_file(tmp_path, monkeypatch):
    wav = Path(export_audio(np.ones(32, dtype=np.float32), tmp_path))

    def time_out(command, *, timeout, **kwargs):
        Path(command[-1]).write_bytes(b'incomplete mp3')
        raise export.subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(export, '_find_ffmpeg', lambda: 'ffmpeg')
    monkeypatch.setattr(export.subprocess, 'run', time_out)
    with pytest.raises(RuntimeError, match='timed out'):
        export_mp3(wav)
    assert list(tmp_path.iterdir()) == [wav]
