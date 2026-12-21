import os
from pathlib import Path
from time import sleep

import numpy as np
import pytest

pytestmark = pytest.mark.gui


@pytest.fixture(scope='module')
def app():
    from PySide6.QtWidgets import QApplication

    with pytest.MonkeyPatch.context() as env:
        env.setenv('QT_QPA_PLATFORM', os.getenv('QT_QPA_PLATFORM', 'offscreen'))
        existing = QApplication.instance()
        if existing is not None:
            yield existing
        else:
            application = QApplication([])
            yield application
            # Release Qt before Python finalizes the native multimedia modules.
            application.shutdown()


def close_window(window, app):
    from PySide6.QtCore import QEvent

    window.close()
    window.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


@pytest.fixture(autouse=True)
def isolate_workspace(tmp_path, monkeypatch):
    from PySide6.QtCore import QSettings

    from kokoro_studio.ui import desktop

    monkeypatch.setattr(desktop, 'desktop_log_dir', lambda: tmp_path / 'logs')
    monkeypatch.setattr(
        desktop,
        'QSettings',
        lambda *_: QSettings(
            str(tmp_path / 'settings.ini'), QSettings.Format.IniFormat
        ),
    )


def test_window_generation_and_error(app, tmp_path, monkeypatch):
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(desktop, 'AudioSession', lambda: AudioSession(tmp_path))
    monkeypatch.setattr(desktop, 'synthesize', lambda *_: np.full(6000, 0.1))
    window = desktop.Window()
    session_path = window.session.path
    window.show()

    def wait_for_job():
        for _ in range(100):
            app.processEvents()
            if window.thread is None:
                return
            sleep(0.05)
        pytest.fail('Qt worker did not finish')

    try:
        window.generate.click()
        assert not window.generate.isEnabled()
        wait_for_job()
        wav = window.wav
        assert wav and Path(wav).is_file()
        assert window.progress.value() == window.progress.maximum() == 2

        target = tmp_path / 'Listening – sample.mp3'
        monkeypatch.setattr(desktop.QFileDialog, 'exec', lambda _dialog: 1)
        monkeypatch.setattr(
            desktop.QFileDialog, 'selectedFiles', lambda _dialog: [str(target)]
        )
        next(button for button in window.actions if button.text() == 'Save MP3').click()
        wait_for_job()
        original = Path(wav)
        cached_mp3 = original.with_suffix('.mp3')
        saved_audio = target.read_bytes()
        assert len(saved_audio) > 1000
        assert cached_mp3.read_bytes() == saved_audio

        window.generate.click()
        wait_for_job()
        wav = window.wav
        assert wav and Path(wav).is_file() and Path(wav) != original
        assert Path(window.player.source().toLocalFile()) == Path(wav)
        assert not original.exists()
        assert not cached_mp3.exists()
        assert target.read_bytes() == saved_audio

        messages = []
        monkeypatch.setattr(
            desktop.QMessageBox, 'warning', lambda *args: messages.append(args[2])
        )
        window.script.clear()
        window.generate.click()
        wait_for_job()
        assert messages == ['Enter some text.']
        assert window.progress.value() == 0
        assert window.progress.maximum() == 100
        assert window.wav == wav
    finally:
        monkeypatch.setattr(window, 'can_replace_draft', lambda: True)
        close_window(window, app)
    assert not session_path.exists()


def test_local_project_navigation_and_language(app, tmp_path, monkeypatch):
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    monkeypatch.setattr(desktop, 'synthesize', lambda *_: np.full(6000, 0.1))
    window = desktop.Window()
    monkeypatch.setattr(window, 'confirm', lambda *_: True)

    def finish():
        for _ in range(100):
            app.processEvents()
            if window.thread is None:
                return
            sleep(0.02)
        pytest.fail('Qt worker did not finish')

    try:
        window.project_name.setText('English lesson – sample')
        values = [-6, 3, 0, 6]
        for (role, _, pitch), name, value in zip(
            window.roles, ('Rosy', 'Emily', 'A', 'B'), values, strict=True
        ):
            role.setText(name)
            pitch.setValue(value)
        window.script.appendPlainText('B: Yes.\nA: Hello.')
        window.generate.click()
        finish()
        assert window.project and window.project.title == 'English lesson – sample'
        window.nav_buttons['Projects'].click()
        assert window.pages.currentWidget() == window.projects_page
        window.nav_buttons['New project'].click()
        assert [pitch.value() for _, _, pitch in window.roles] == [0] * 4
        window.nav_buttons['Projects'].click()
        window.project_list.setCurrentItem(window.project_list.topLevelItem(0))
        window.open_button.click()
        finish()
        assert [pitch.value() for _, _, pitch in window.roles] == values
        assert window.wav and Path(window.wav).is_file()
        window.nav_buttons['Settings'].click()
        window.language_choice.setCurrentIndex(1)
        assert window.generate.text() == 'Tạo âm thanh'
        assert 'bán âm' in window.roles[0][2].suffix()
        assert window.roles[3][2].accessibleName() == 'Cao độ cho người nói 4'
        assert window.settings.value('language') == 'vi'
        window.nav_buttons['Projects'].click()
        window.project_list.setCurrentItem(window.project_list.topLevelItem(0))
        window.delete_button.click()
        finish()
        assert not window.store.list()
        assert window.project is None
        assert window.wav is None
    finally:
        close_window(window, app)


def test_native_ffmpeg_roundtrip_with_unicode_path(tmp_path):
    from kokoro_studio.core.audio import export_audio
    from kokoro_studio.runtime.export import export_mp3, save_export

    output = tmp_path / 'Audio – listening'
    tone = 0.1 * np.sin(2 * np.pi * 440 * np.arange(6000) / 24000)
    mp3 = export_mp3(export_audio(tone, output))
    target = tmp_path / 'Listening – sample.mp3'
    save_export(mp3, target)
    assert target.stat().st_size > 1000


@pytest.mark.skipif(os.name != 'nt', reason='Windows owns the overwrite confirmation')
def test_windows_save_requires_approval_to_replace(app, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog, QMessageBox

    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    window = desktop.Window()
    source = window.session.path / 'new.wav'
    source.write_bytes(b'new audio')
    window.wav = str(source)
    target = tmp_path / 'Listening – sample.wav'
    target.write_bytes(b'old audio')
    monkeypatch.setattr(QFileDialog, 'exec', lambda _dialog: 1)
    monkeypatch.setattr(QFileDialog, 'selectedFiles', lambda _dialog: [str(target)])
    monkeypatch.setattr(
        window, 'launch', lambda job, success, _message: success(job(None))
    )
    buttons = QMessageBox.StandardButton
    answers = iter((buttons.No, buttons.Yes))

    def question(_parent, _title, message, offered, default):
        assert target.name in message
        assert offered == buttons.Yes | buttons.No
        assert default == buttons.No
        return next(answers)

    monkeypatch.setattr(QMessageBox, 'question', question)
    try:
        window.save(mp3=False)
        assert target.read_bytes() == b'old audio'
        window.save(mp3=False)
        assert target.read_bytes() == b'new audio'
        target.unlink()
        window.save(mp3=False)
        assert target.read_bytes() == b'new audio'
    finally:
        close_window(window, app)


def test_keyboard_seeks_loaded_audio(app, tmp_path, monkeypatch):
    from PySide6.QtCore import Qt, QUrl
    from PySide6.QtTest import QTest

    from kokoro_studio.core.audio import SAMPLE_RATE, export_audio
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(desktop, 'AudioSession', lambda: AudioSession(tmp_path))
    window = desktop.Window()
    try:
        window.output.setMuted(True)
        window.wav = export_audio(np.zeros(5 * SAMPLE_RATE), window.session.path)
        window.player.setSource(QUrl.fromLocalFile(window.wav))
        window.refresh()
        for _ in range(100):
            if window.seek.maximum() >= 5000 and window.player.isSeekable():
                break
            QTest.qWait(50)
        else:
            pytest.fail('Qt did not load the seekable test WAV')

        QTest.keyClick(window.seek, Qt.Key.Key_Right)
        for _ in range(20):
            if window.player.position() == 1000:
                break
            QTest.qWait(50)
        assert window.seek.value() == window.player.position() == 1000
        QTest.keyClick(window.seek, Qt.Key.Key_Home)
        for _ in range(20):
            if window.player.position() == 0:
                break
            QTest.qWait(50)
        assert window.seek.value() == window.player.position() == 0
    finally:
        close_window(window, app)
