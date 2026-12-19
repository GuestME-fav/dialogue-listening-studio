"""Qt interface for generating, playing and saving local audio."""

import logging
import sys
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, QSignalBlocker, Qt, QThread, QUrl, Signal, Slot
from PySide6.QtGui import QCloseEvent, QIcon, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from kokoro_studio.branding import APP_NAME, LOGO_PATH
from kokoro_studio.core.generation import GeneratedAudio, generate_audio
from kokoro_studio.core.voices import VOICES
from kokoro_studio.runtime.export import export_mp3, save_export
from kokoro_studio.runtime.kokoro import synthesize
from kokoro_studio.runtime.session import AudioSession

logger = logging.getLogger(__name__)


class Worker(QObject):
    done = Signal(object)
    failed = Signal(str)
    progress = Signal(int, int)
    finished = Signal()

    def __init__(self, job: Callable):
        super().__init__()
        self.job = job

    @Slot()
    def run(self) -> None:
        try:
            self.done.emit(self.job(self.progress.emit))
        except Exception as exc:
            logger.exception('Desktop task failed')
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.session = AudioSession()
        self.wav: str | None = None
        self.thread: QThread | None = None
        self.worker: Worker | None = None
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(LOGO_PATH)))
        self.resize(850, 720)

        layout = QVBoxLayout(self)
        heading = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(
            QPixmap(str(LOGO_PATH)).scaled(
                40,
                40,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        heading.addWidget(logo)
        title = QLabel(APP_NAME)
        title.setStyleSheet('font-size: 24px; font-weight: 600;')
        heading.addWidget(title, 1)
        layout.addLayout(heading)
        layout.addWidget(
            QLabel(
                'Download the model once to create English listening exercises offline.'
            )
        )

        self.script = QPlainTextEdit(
            'Rosy: Hello, Emily!\nEmily: Hi, Rosy! How are you?'
        )
        layout.addWidget(self.script, 1)
        form = QFormLayout()
        layout.addLayout(form)
        self.roles = []
        for index, name in enumerate(['Rosy', 'Emily', '', '']):
            row = QHBoxLayout()
            role = QLineEdit(name)
            voice = QComboBox()
            voice.addItems(list(VOICES))
            voice.setCurrentIndex(index)
            row.addWidget(role)
            row.addWidget(voice)
            form.addRow(f'Speaker {index + 1}', row)
            self.roles.append((role, voice))

        self.speed = QDoubleSpinBox()
        self.speed.setRange(0.7, 1.2)
        self.speed.setSingleStep(0.05)
        self.speed.setValue(0.9)
        self.pause = QDoubleSpinBox()
        self.pause.setRange(0, 3)
        self.pause.setSingleStep(0.1)
        self.pause.setValue(0.6)
        form.addRow('Speech speed', self.speed)
        form.addRow('Pause (seconds)', self.pause)

        self.generate = QPushButton('Generate audio')
        self.generate.clicked.connect(self.start_generation)
        layout.addWidget(self.generate)
        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.status = QLabel('Ready')
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

        self.player = QMediaPlayer(self)
        self.output = QAudioOutput(self)
        self.player.setAudioOutput(self.output)
        self.player.errorOccurred.connect(self.playback_error)
        self.seek = QSlider(Qt.Orientation.Horizontal)
        self.seek.setRange(0, 0)
        self.seek.setSingleStep(1000)
        self.seek.setPageStep(5000)
        self.seek.valueChanged.connect(self.player.setPosition)
        self.player.durationChanged.connect(self.update_duration)
        self.player.positionChanged.connect(self.update_position)
        layout.addWidget(self.seek)

        buttons = QHBoxLayout()
        layout.addLayout(buttons)
        self.actions = []
        for label, action in [
            ('Play', self.player.play),
            ('Pause', self.player.pause),
            ('Stop', self.player.stop),
            ('Save WAV', lambda: self.save(False)),
            ('Save MP3', lambda: self.save(True)),
        ]:
            button = QPushButton(label)
            button.clicked.connect(action)
            buttons.addWidget(button)
            self.actions.append(button)
        self.refresh()

    @Slot(int)
    def update_duration(self, duration: int) -> None:
        with QSignalBlocker(self.seek):
            self.seek.setRange(0, duration)

    @Slot(int)
    def update_position(self, position: int) -> None:
        # Player ticks update the control without sending another seek to the backend.
        with QSignalBlocker(self.seek):
            self.seek.setValue(position)

    @Slot(QMediaPlayer.Error, str)
    def playback_error(self, _error: QMediaPlayer.Error, message: str) -> None:
        self.status.setText(f'Playback failed. {message}')

    def refresh(self) -> None:
        busy = self.thread is not None
        self.generate.setEnabled(not busy)
        has_audio = not busy and self.wav is not None
        for button in self.actions:
            button.setEnabled(has_audio)
        self.seek.setEnabled(has_audio)

    def launch(self, job: Callable, success: Callable, message: str) -> None:
        if self.thread is not None:
            return
        self.status.setText(message)
        self.progress.setRange(0, 0)
        self.thread = QThread(self)
        self.worker = Worker(job)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.done.connect(success)
        self.worker.failed.connect(self.error)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.finished)
        self.thread.start()
        self.refresh()

    @Slot(int, int)
    def update_progress(self, index: int, total: int) -> None:
        self.progress.setRange(0, total)
        self.progress.setValue(index)
        self.status.setText(f'Generating turn {index + 1} of {total}…')

    @Slot(str)
    def error(self, message: str) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.status.setText(f'Error: {message}')
        QMessageBox.warning(self, APP_NAME, message)

    @Slot()
    def finished(self) -> None:
        self.thread.deleteLater()
        self.thread = None
        self.worker = None
        self.refresh()

    @Slot()
    def start_generation(self) -> None:
        self.player.stop()
        text = self.script.toPlainText()
        roles = [(role.text(), voice.currentText()) for role, voice in self.roles]
        speed = self.speed.value()
        pause = self.pause.value()
        output_dir = self.session.path

        def job(progress):
            return generate_audio(
                text,
                roles,
                speed,
                pause,
                output_dir,
                engine=synthesize,
                progress=progress,
            )

        self.launch(job, self.generated, 'Preparing the model…')

    @Slot(object)
    def generated(self, result: GeneratedAudio) -> None:
        previous = Path(self.wav) if self.wav else None
        self.wav = result.wav_path
        self.player.setSource(QUrl.fromLocalFile(result.wav_path))
        if (
            previous is not None
            and previous != Path(result.wav_path)
            and previous.parent == self.session.path
        ):
            for path in (previous, previous.with_suffix('.mp3')):
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    # Qt can still hold the WAV on Windows. Session cleanup retries.
                    logger.debug(
                        'Could not remove previous audio %s', path, exc_info=True
                    )
        self.progress.setRange(0, result.turn_count)
        self.progress.setValue(result.turn_count)
        self.status.setText(f'Generated {result.duration:.1f} seconds of audio.')

    def save(self, mp3: bool) -> None:
        wav = self.wav
        if wav is None or self.thread is not None:
            return
        extension = 'mp3' if mp3 else 'wav'
        dialog = QFileDialog(self, 'Save audio')
        confirm_in_app = sys.platform == 'win32'
        if confirm_in_app:
            # Windows can accept an existing path without showing the native prompt.
            dialog.setOption(QFileDialog.Option.DontConfirmOverwrite)
        dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialog.setNameFilter(f'{extension.upper()} (*.{extension})')
        dialog.setDefaultSuffix(extension)
        dialog.selectFile(f'Listening.{extension}')
        if not dialog.exec():
            return
        target = Path(dialog.selectedFiles()[0])
        if target.suffix.lower() != f'.{extension}':
            QMessageBox.warning(
                self, APP_NAME, f'Choose a file with the .{extension} extension.'
            )
            return
        replace_existing = not confirm_in_app
        if confirm_in_app and target.exists():
            buttons = QMessageBox.StandardButton
            answer = QMessageBox.question(
                self,
                'Replace existing file',
                f'A file named “{target.name}” already exists. Replace it?',
                buttons.Yes | buttons.No,
                buttons.No,
            )
            if answer != buttons.Yes:
                return
            replace_existing = True

        def job(_progress):
            source = export_mp3(wav) if mp3 else wav
            save_export(source, target, replace_existing=replace_existing)
            return str(target)

        self.launch(job, self.saved, 'Saving audio…')

    @Slot(object)
    def saved(self, target: str) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(100)
        self.status.setText(f'Saved to {target}')

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.thread is not None:
            QMessageBox.information(
                self,
                'Task in progress',
                'Wait for the task to finish before closing the app.',
            )
            event.ignore()
            return
        self.player.stop()
        self.player.setSource(QUrl())
        try:
            self.session.close()
        except (OSError, RuntimeError):
            logger.exception('Could not close the audio session')
        event.accept()


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName('KokoroListeningStudio')
    app.setApplicationDisplayName(APP_NAME)
    app.setWindowIcon(QIcon(str(LOGO_PATH)))
    window = Window()
    window.show()
    return app.exec()
