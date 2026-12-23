"""Exercise the packaged desktop with a fixed dialogue and isolated storage."""

import hashlib
import json
import os
import sys
import time
import wave
from pathlib import Path

from PySide6.QtCore import QEvent, QSettings, Slot
from PySide6.QtWidgets import QApplication

from kokoro_studio.core.direction import EXPRESSIVE_VOICES
from kokoro_studio.runtime.projects import ProjectStore
from kokoro_studio.runtime.session import AudioSession

from .desktop import Window
from .desktop_text import DOCUMENTS


class VerificationWindow(Window):
    task_error: str | None = None

    @Slot(str)
    def error(self, message: str) -> None:
        self.task_error = message

    def confirm(self, title: str, message: str) -> bool:
        if title in (self.tr_text('Delete project'), self.tr_text('Remove download')):
            return True
        raise RuntimeError(f'Unexpected verification prompt: {title}')


def verify_bundle(output: Path) -> None:
    """Run against a fresh evidence directory prepared by the launcher."""
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['KOKORO_ESPEAK_DATA_DIR'] = str(output / 'espeak')
    os.environ['KOKORO_VOICE_CACHE_PATH'] = str(output / 'kokoro-voices.sqlite3')

    app = QApplication([])
    session = AudioSession(output / 'sessions')
    store = ProjectStore(output / 'projects.sqlite3')
    settings = QSettings(str(output / 'settings.ini'), QSettings.Format.IniFormat)
    archive = os.getenv('DLS_EXPRESSIVE_RUNTIME_ZIP')
    model = os.getenv('DLS_EXPRESSIVE_MODEL')
    expressive_only = bool(archive and model)
    if expressive_only:
        settings.setValue('expressive/archive', archive)
        settings.setValue('expressive/model', model)
    window = VerificationWindow(
        store, session=session, settings=settings, expressive_only=expressive_only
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
        missing = window.tr_text(
            'This help document is missing from this installation.'
        )
        for _, document in DOCUMENTS:
            window.show_document(document)
            if window.help_text.toPlainText().strip() in ('', missing):
                raise ValueError(
                    f'The bundle could not open the help document {document}.'
                )

        window.project_name.setText('Packaged audio check')
        speakers = (
            ('Rosy', 'US female · Heart', -2, 'We are ready to read the story.'),
            ('Emily', 'UK male · George', 3, 'Please leave a short pause.'),
            ('Sam', 'US female · Heart', 0, 'Mark the end of each sentence.'),
            ('Lee', 'UK male · George', 5, 'Read the last line again.'),
        )
        window.script.setPlainText(
            '\n'.join(f'{name}: {line}' for name, _, _, line in speakers)
        )
        speaker_pitches = [semitones for _, _, semitones, _ in speakers]
        for (role, voice, pitch), (name, preset, semitones, _) in zip(
            window.roles, speakers, strict=True
        ):
            role.setText(name)
            voice.setCurrentIndex(voice.findData(preset))
            pitch.setValue(semitones)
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
        draft = window.draft()
        if draft.speaker_pitches != speaker_pitches:
            raise ValueError('The saved speaker pitches changed.')
        if draft.speakers != [[name, preset] for name, preset, _, _ in speakers]:
            raise ValueError('The saved speaker names or voices changed.')
        if not window.wav or Path(window.wav).read_bytes() != wav.read_bytes():
            raise ValueError('The reopened WAV differs from the export.')

        project_before_stop = store.list()
        preview_before_stop = window.wav
        window.generate.click()
        window.stop_generation_button.click()
        wait_for(lambda: window.thread is None, 'Stop generation')
        if (
            store.list() != project_before_stop
            or window.wav != preview_before_stop
            or window.status.text() != window.tr_text('Audio generation stopped.')
            or not window.generate.isEnabled()
        ):
            raise ValueError('Stopping generation changed the previous result.')

        window.show_page('Voices')
        if expressive_only:
            if not draft.expressive or window.voice_tabs.isTabVisible(0):
                raise ValueError('The editor must offer only expressive voices.')
        else:
            wait_for(lambda: window.thread is None, 'List downloaded voices')
            if not {'af_heart', 'bm_george'} <= window.local_voices:
                raise ValueError(
                    'The voices used to generate the dialogue are missing.'
                )
            window.voice_list.setCurrentItem(window.voice_rows['bm_george'])
            window.remove_voice_button.click()
            wait_for(lambda: window.thread is None, 'Remove downloaded voice')
            if (
                'bm_george' in window.local_voices
                or 'af_heart' not in window.local_voices
            ):
                raise ValueError(
                    'Removing a voice did not update the local voice list.'
                )
            if (
                window.draft() != draft
                or not window.wav
                or not Path(window.wav).is_file()
            ):
                raise ValueError('Removing a voice changed the current project audio.')
            window.voice_tabs.setCurrentIndex(1)
        library = window.expressive_voice_library
        if [library.item(i).text() for i in range(library.count())] != list(
            EXPRESSIVE_VOICES.values()
        ):
            raise ValueError('The expressive voice names are missing from the library.')

        exported_hashes = {
            path: hashlib.sha256(path.read_bytes()).hexdigest() for path in (wav, mp3)
        }
        bytes_before_delete = store.database.stat().st_size
        window.show_page('Projects')
        window.project_list.setCurrentItem(window.project_list.topLevelItem(0))
        window.delete_button.click()
        wait_for(
            lambda: (
                window.thread is None and window.project_list.topLevelItemCount() == 0
            ),
            'Delete the saved project',
        )
        bytes_after_delete = store.database.stat().st_size
        if store.list() or window.project is not None or window.wav is not None:
            raise ValueError('Deleting the project left data in the store or editor.')
        if bytes_after_delete >= bytes_before_delete:
            raise ValueError(
                'The project database did not reclaim the deleted WAV space.'
            )
        if any(
            hashlib.sha256(path.read_bytes()).hexdigest() != checksum
            for path, checksum in exported_hashes.items()
        ):
            raise ValueError('Deleting the project changed an exported audio file.')

        report = {
            'offline': True,
            'help_documents_opened': len(DOCUMENTS),
            'generated_and_reopened': True,
            'speaker_pitches': speaker_pitches,
            'playback_advanced': True,
            'seek_ms': seek_ms,
            'project_deleted': True,
            'database_bytes_before_delete': bytes_before_delete,
            'database_bytes_after_delete': bytes_after_delete,
            'exports_preserved': True,
            'generation_stopped_safely': True,
            'voice_download_removed': not expressive_only,
            'expressive_only': expressive_only,
            'voice_groups_visible': True,
            'wav_sha256': exported_hashes[wav],
            'mp3_sha256': exported_hashes[mp3],
        }
    finally:
        if window.thread is None and window.draft() == window.saved_draft:
            window.close()
            window.deleteLater()
            app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            # Match the desktop launcher lifecycle on Cocoa.
            if sys.platform != 'darwin':
                app.shutdown()

    if session.path.exists():
        raise RuntimeError('The audio session was not removed on exit.')
    (output / 'bundle-acceptance.json').write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8'
    )
