"""Exercise the packaged desktop with a fixed dialogue and isolated storage."""

import hashlib
import json
import os
import time
import wave
from pathlib import Path

from PySide6.QtCore import QEvent, QSettings, Slot
from PySide6.QtWidgets import QApplication

from kokoro_studio.runtime.projects import ProjectStore
from kokoro_studio.runtime.session import AudioSession

from .desktop import Window


class VerificationWindow(Window):
    task_error: str | None = None

    @Slot(str)
    def error(self, message: str) -> None:
        self.task_error = message


def verify_bundle(output: Path) -> None:
    output = output.resolve()
    output.mkdir(mode=0o700)
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['KOKORO_ESPEAK_DATA_DIR'] = str(output / 'espeak')

    app = QApplication([])
    session = AudioSession(output / 'sessions')
    window = VerificationWindow(
        ProjectStore(output / 'projects.sqlite3'),
        session=session,
        settings=QSettings(str(output / 'settings.ini'), QSettings.Format.IniFormat),
    )
    window.show()

    def wait_for(condition, description: str, timeout: float = 25) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            app.processEvents()
            if window.task_error:
                raise RuntimeError(f'{description}: {window.task_error}')
            if condition():
                return
            time.sleep(0.02)
        raise TimeoutError(f'{description}: {window.status.text()}')

    try:
        window.project_name.setText('Packaged audio check')
        window.script.setPlainText(
            'Rosy: We are ready to read the story.\n'
            'Emily: Please leave a pause between the two speakers.'
        )
        window.roles[1][1].setCurrentIndex(
            window.roles[1][1].findData('UK male · George')
        )
        window.roles[0][2].setValue(-2)
        window.roles[1][2].setValue(3)
        window.generate.click()
        wait_for(lambda: window.thread is None and window.wav, 'Generate WAV', 120)
        wait_for(lambda: window.player.isSeekable(), 'Load the WAV preview')

        window.output.setMuted(True)
        window.player.play()
        wait_for(lambda: window.player.position() >= 120, 'Advance playback')
        window.player.pause()
        seek_ms = window.player.duration() // 2
        window.seek.setValue(seek_ms)
        wait_for(lambda: abs(window.player.position() - seek_ms) < 100, 'Seek WAV')
        window.player.stop()

        wav = output / 'Luyện nghe.wav'
        mp3 = wav.with_suffix('.mp3')
        for path in (wav, mp3):
            window.export_audio(path, mp3=path.suffix == '.mp3')
            wait_for(
                lambda: window.thread is None and path.is_file(),
                f'Export {path.suffix}',
            )
        with wave.open(str(wav), 'rb') as audio:
            if (audio.getnchannels(), audio.getframerate(), audio.getsampwidth()) != (
                1,
                24_000,
                2,
            ):
                raise ValueError(
                    'The exported WAV format differs from the desktop contract.'
                )

        preview = window.wav
        window.show_page('Projects')
        window.project_list.setCurrentItem(window.project_list.topLevelItem(0))
        window.open_selected()
        wait_for(
            lambda: window.thread is None and window.wav != preview,
            'Reopen the saved project',
        )
        if window.draft().speaker_pitches[:2] != [-2, 3]:
            raise ValueError('The saved speaker pitches changed.')
        if not window.wav or Path(window.wav).read_bytes() != wav.read_bytes():
            raise ValueError('The reopened WAV differs from the export.')
        report = {
            'offline': True,
            'generated_and_reopened': True,
            'playback_advanced': True,
            'seek_ms': seek_ms,
            'wav_sha256': hashlib.sha256(wav.read_bytes()).hexdigest(),
            'mp3_sha256': hashlib.sha256(mp3.read_bytes()).hexdigest(),
        }
    finally:
        if window.thread is None and window.draft() == window.saved_draft:
            window.close()
            window.deleteLater()
            app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            app.shutdown()

    if session.path.exists():
        raise RuntimeError('The audio session was not removed on exit.')
    (output / 'bundle-acceptance.json').write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8'
    )
