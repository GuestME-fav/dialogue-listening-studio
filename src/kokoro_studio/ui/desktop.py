"""Qt interface for generating, playing and saving local audio."""

import logging
import sqlite3
import sys
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import (
    QObject,
    QSettings,
    QSignalBlocker,
    Qt,
    QThread,
    QUrl,
    Signal,
    Slot,
)
from PySide6.QtGui import QCloseEvent, QDesktopServices, QIcon, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QTextBrowser,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from kokoro_studio.branding import APP_NAME, LOGO_PATH
from kokoro_studio.core.generation import GeneratedAudio, generate_audio
from kokoro_studio.core.voices import VOICES
from kokoro_studio.runtime.export import export_mp3, save_export
from kokoro_studio.runtime.kokoro import synthesize
from kokoro_studio.runtime.paths import desktop_log_dir
from kokoro_studio.runtime.projects import Draft, Project, ProjectStore
from kokoro_studio.runtime.session import AudioSession
from kokoro_studio.ui.desktop_text import DOCUMENTS, GUIDE, VI
from kokoro_studio.ui.desktop_theme import STYLE, pixel_icon

logger = logging.getLogger(__name__)
EXAMPLE = 'Rosy: Hello, Emily!\nEmily: Hi, Rosy! How are you?'
PUBLIC_SOURCE = 'https://github.com/GuestME-fav/kokoro-listening-studio/blob/main/'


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
    def __init__(
        self,
        store: ProjectStore | None = None,
        *,
        session: AudioSession | None = None,
        settings: QSettings | None = None,
    ):
        super().__init__()
        self.session = AudioSession() if session is None else session
        self.store = store or ProjectStore(
            desktop_log_dir().parent / 'projects.sqlite3'
        )
        self.project: Project | None = None
        self.settings = (
            QSettings('Dialogue Listening Studio', 'KokoroListeningStudio')
            if settings is None
            else settings
        )
        self.language = self.settings.value('language', 'en', type=str)
        self.labels: list[tuple[QLabel | QPushButton, str]] = []
        self.wav: str | None = None
        self.thread: QThread | None = None
        self.worker: Worker | None = None
        self.complete_job: Callable | None = None
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(str(LOGO_PATH)))
        self.setObjectName('main')
        self.setStyleSheet(STYLE)
        self.resize(1060, 780)
        self.setMinimumSize(800, 640)

        layout = QVBoxLayout(self)
        masthead = QFrame()
        masthead.setObjectName('masthead')
        heading = QHBoxLayout(masthead)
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
        mast_text = QVBoxLayout()
        title = QLabel(APP_NAME)
        title.setObjectName('brand')
        mast_text.addWidget(title)
        subtitle = self.label('Local voice synthesis')
        subtitle.setObjectName('subtitle')
        mast_text.addWidget(subtitle)
        heading.addLayout(mast_text, 1)
        layout.addWidget(masthead)

        body = QHBoxLayout()
        sidebar = QFrame()
        sidebar.setObjectName('sidebar')
        navigation = QVBoxLayout(sidebar)
        self.pages = QStackedWidget()
        self.nav_buttons = {}
        for name in ('Studio', 'Projects', 'New project', 'Settings', 'Help'):
            action = (
                self.new_project
                if name == 'New project'
                else (lambda name=name: self.show_page(name))
            )
            button = self.button(name, action)
            button.setIcon(pixel_icon(name))
            button.setProperty('nav', 1)
            button.setCheckable(name != 'New project')
            navigation.addWidget(button)
            self.nav_buttons[name] = button
        navigation.addStretch()
        body.addWidget(sidebar)
        body.addWidget(self.pages, 1)
        layout.addLayout(body, 1)

        self.editor_page = self.build_editor()
        self.projects_page = self.build_projects()
        self.settings_page = self.build_settings()
        self.help_page = self.build_help()
        self.page_by_name = {
            'Studio': self.editor_page,
            'Projects': self.projects_page,
            'Settings': self.settings_page,
            'Help': self.help_page,
        }
        for page in self.page_by_name.values():
            self.pages.addWidget(page)
        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.status = self.label('Ready')
        self.status.setObjectName('status')
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.apply_language()
        self.reset_editor()
        self.show_page('Studio')
        self.refresh()

    def tr_text(self, key: str, **values: object) -> str:
        return (VI.get(key, key) if self.language == 'vi' else key).format(**values)

    def label(self, key: str, *, heading: bool = False) -> QLabel:
        label = QLabel()
        if heading:
            label.setProperty('heading', 1)
        self.labels.append((label, key))
        return label

    def button(self, key: str, action: Callable) -> QPushButton:
        button = QPushButton()
        button.clicked.connect(lambda _checked=False: action())
        self.labels.append((button, key))
        return button

    def build_editor(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self.label('Your listening script', heading=True))
        name_row = QHBoxLayout()
        self.project_name = QLineEdit()
        name_label = self.label('Project name')
        name_label.setBuddy(self.project_name)
        name_row.addWidget(name_label)
        name_row.addWidget(self.project_name, 1)
        self.save_project_button = self.button('Save project', self.save_draft)
        name_row.addWidget(self.save_project_button)
        layout.addLayout(name_row)
        self.script = QPlainTextEdit()
        layout.addWidget(self.script, 1)
        speakers = QGridLayout()
        speakers.setColumnStretch(1, 1)
        speakers.setColumnStretch(2, 1)
        for column, key in enumerate(('Speaker', 'Name', 'Voice', 'Pitch')):
            speakers.addWidget(self.label(key, heading=True), 0, column)
        layout.addLayout(speakers)
        self.roles = []
        self.speaker_labels = []
        for index in range(4):
            row = index + 1
            role = QLineEdit()
            voice = QComboBox()
            for display in VOICES:
                voice.addItem(display, display)
            voice.setCurrentIndex(index)
            pitch = QSpinBox()
            pitch.setRange(-6, 6)
            speaker_label = QLabel()
            speaker_label.setBuddy(role)
            for column, widget in enumerate((speaker_label, role, voice, pitch)):
                speakers.addWidget(widget, row, column)
            self.speaker_labels.append(speaker_label)
            self.roles.append((role, voice, pitch))

        timing = QHBoxLayout()
        self.speed = QDoubleSpinBox()
        self.speed.setRange(0.7, 1.2)
        self.speed.setSingleStep(0.05)
        self.speed.setSuffix('×')
        self.pause = QDoubleSpinBox()
        self.pause.setRange(0, 3)
        self.pause.setSingleStep(0.1)
        for key, field in (
            ('Speech speed', self.speed),
            ('Pause (seconds)', self.pause),
        ):
            label = self.label(key)
            label.setBuddy(field)
            timing.addWidget(label)
            timing.addWidget(field)
        timing.addStretch()
        layout.addLayout(timing)

        self.generate = self.button('Generate audio', self.start_generation)
        self.generate.setObjectName('generate')
        layout.addWidget(self.generate)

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
            button = self.button(label, action)
            buttons.addWidget(button)
            self.actions.append(button)
        return page

    def build_projects(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self.label('Projects', heading=True))
        self.storage_label = QLabel()
        self.storage_label.setWordWrap(True)
        layout.addWidget(self.storage_label)
        self.project_list = QTreeWidget()
        self.project_list.setRootIsDecorated(False)
        self.project_list.setAlternatingRowColors(True)
        self.project_list.setColumnCount(3)
        self.project_list.setColumnWidth(0, 300)
        self.project_list.setColumnWidth(1, 160)
        self.project_list.itemSelectionChanged.connect(self.refresh)
        self.project_list.itemDoubleClicked.connect(lambda *_: self.open_selected())
        layout.addWidget(self.project_list, 1)
        actions = QHBoxLayout()
        self.open_button = self.button('Open project', self.open_selected)
        self.delete_button = self.button('Delete project', self.delete_selected)
        self.reload_button = self.button('Refresh', self.list_projects)
        for button in (self.open_button, self.delete_button, self.reload_button):
            actions.addWidget(button)
        actions.addStretch()
        layout.addLayout(actions)
        return page

    def build_settings(self) -> QWidget:
        page = QWidget()
        layout = QFormLayout(page)
        self.language_choice = QComboBox()
        self.language_choice.addItem('English', 'en')
        self.language_choice.addItem('Tiếng Việt', 'vi')
        self.language_choice.setCurrentIndex(int(self.language == 'vi'))
        self.language_choice.currentIndexChanged.connect(self.change_language)
        layout.addRow(self.label('Display language'), self.language_choice)
        return page

    def build_help(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self.label('Help', heading=True))
        self.help_text = QTextBrowser()
        layout.addWidget(self.help_text, 1)
        links = QHBoxLayout()
        links.addWidget(self.button('Help', self.show_guide))
        for name, path in DOCUMENTS:
            links.addWidget(
                self.button(name, lambda path=path: self.show_document(path))
            )
        layout.addLayout(links)
        return page

    def show_guide(self) -> None:
        self.help_text.setHtml(VI['guide'] if self.language == 'vi' else GUIDE)

    def show_document(self, path: str) -> None:
        for root in (
            Path(__file__).resolve().parents[3],
            LOGO_PATH.parent / 'help',
        ):
            document = root / path
            if document.is_file():
                self.help_text.setMarkdown(document.read_text(encoding='utf-8-sig'))
                return
        QDesktopServices.openUrl(QUrl(PUBLIC_SOURCE + path))

    def apply_language(self) -> None:
        for widget, key in self.labels:
            widget.setText(self.tr_text(key))
        for number, label in enumerate(self.speaker_labels, 1):
            label.setText(self.tr_text('Speaker {number}', number=number))
        for number, (role, voice, pitch) in enumerate(self.roles, 1):
            role.setAccessibleName(self.tr_text('Speaker {number}', number=number))
            voice.setAccessibleName(
                self.tr_text('Voice for speaker {number}', number=number)
            )
            pitch.setAccessibleName(
                self.tr_text('Pitch for speaker {number}', number=number)
            )
            pitch.setSuffix(self.tr_text(' semitones'))
            pitch.setToolTip(self.tr_text('Zero keeps the original pitch.'))
            for index in range(voice.count()):
                display = voice.itemData(index)
                category, separator, speaker = display.partition(' · ')
                voice.setItemText(index, self.tr_text(category) + separator + speaker)
        self.project_list.setHeaderLabels(
            [self.tr_text(key) for key in ('Project name', 'Last saved', 'Local size')]
        )
        self.storage_label.setText(
            self.tr_text('Local storage: {path}', path=self.store.database.parent)
        )
        self.show_guide()

    def change_language(self) -> None:
        self.language = self.language_choice.currentData()
        self.settings.setValue('language', self.language)
        self.apply_language()

    def show_page(self, name: str) -> None:
        self.pages.setCurrentWidget(self.page_by_name[name])
        for key, button in self.nav_buttons.items():
            button.setChecked(key == name)
        if name == 'Projects':
            self.list_projects()

    def draft(self) -> Draft:
        return Draft(
            self.project_name.text().strip(),
            self.script.toPlainText(),
            [[role.text(), voice.currentData()] for role, voice, _ in self.roles],
            self.speed.value(),
            self.pause.value(),
            [pitch.value() for _, _, pitch in self.roles],
        )

    def reset_editor(self) -> None:
        self.project = None
        self.project_name.setText(self.tr_text('Untitled exercise'))
        self.script.setPlainText(EXAMPLE)
        for i, (role, voice, pitch) in enumerate(self.roles):
            role.setText(('Rosy', 'Emily', '', '')[i])
            voice.setCurrentIndex(i)
            pitch.setValue(0)
        self.speed.setValue(0.9)
        self.pause.setValue(0.6)
        self.set_preview(None)
        self.saved_draft = self.draft()
        self.status.setText(self.tr_text('Ready'))

    def confirm(self, title: str, message: str) -> bool:
        buttons = QMessageBox.StandardButton
        return (
            QMessageBox.question(
                self, title, message, buttons.Yes | buttons.No, buttons.No
            )
            == buttons.Yes
        )

    def can_replace_draft(self) -> bool:
        return self.draft() == self.saved_draft or self.confirm(
            self.tr_text('Discard unsaved edits?'),
            self.tr_text('Save the project first to keep your edits.'),
        )

    def new_project(self) -> None:
        if self.thread is None and self.can_replace_draft():
            self.reset_editor()
            self.show_page('Studio')

    def list_projects(self) -> None:
        try:
            projects = self.store.list()
        except (OSError, RuntimeError, sqlite3.Error) as error:
            self.error(str(error))
            return
        self.project_list.clear()
        for project in projects:
            updated = datetime.fromisoformat(project.updated).astimezone()
            size = f'{project.bytes / (1024 * 1024):.2f} MiB'
            item = QTreeWidgetItem([project.title, f'{updated:%Y-%m-%d %H:%M}', size])
            item.setData(0, Qt.ItemDataRole.UserRole, project)
            self.project_list.addTopLevelItem(item)
        self.refresh()

    def selection(self) -> Project | None:
        items = self.project_list.selectedItems()
        return items[0].data(0, Qt.ItemDataRole.UserRole) if items else None

    def open_selected(self) -> None:
        project = self.selection()
        if self.thread is None and project is not None and self.can_replace_draft():
            self.launch(
                lambda _: self.store.open(project.id, self.session.path),
                self.project_opened,
                self.tr_text('Opening project…'),
            )

    def project_opened(self, result: tuple[Project, Draft, str | None]) -> None:
        self.project, draft, wav = result
        self.project_name.setText(draft.title)
        self.script.setPlainText(draft.text)
        for index, (role, voice, pitch) in enumerate(self.roles):
            if index < len(draft.speakers):
                name, voice_name = draft.speakers[index]
                role.setText(name)
                voice.setCurrentIndex(max(0, voice.findData(voice_name)))
            else:
                role.clear()
                voice.setCurrentIndex(index)
            pitch.setValue(
                draft.speaker_pitches[index]
                if index < len(draft.speaker_pitches)
                else 0
            )
        self.speed.setValue(draft.speed)
        self.pause.setValue(draft.pause)
        self.set_preview(wav)
        self.saved_draft = self.draft()
        self.show_page('Studio')
        self.status.setText(self.tr_text('Project opened.'))

    def delete_selected(self) -> None:
        project = self.selection()
        if project is None or self.thread is not None:
            return
        if not self.confirm(
            self.tr_text('Delete project'),
            self.tr_text(
                'Delete “{name}” and its stored audio? Exported files will be kept.',
                name=project.title,
            ),
        ):
            return
        self.launch(
            lambda _: self.store.delete(project),
            lambda _: self.project_deleted(project),
            self.tr_text('Deleting project…'),
        )

    def project_deleted(self, project: Project) -> None:
        if self.project is not None and self.project.id == project.id:
            self.reset_editor()
        self.list_projects()
        self.status.setText(self.tr_text('Project deleted.'))

    def save_draft(self) -> None:
        draft, current = self.draft(), self.project
        self.launch(
            lambda _: self.store.save(draft, current),
            lambda project: self.project_saved(project, draft),
            self.tr_text('Saving project…'),
        )

    def project_saved(self, project: Project, draft: Draft) -> None:
        self.project = project
        self.saved_draft = draft
        self.status.setText(self.tr_text('Project saved.'))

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
        self.status.setText(self.tr_text('Playback failed. {message}', message=message))

    def refresh(self) -> None:
        busy = self.thread is not None
        self.editor_page.setEnabled(not busy)
        self.generate.setEnabled(not busy)
        has_audio = not busy and self.wav is not None
        for button in self.actions:
            button.setEnabled(has_audio)
        self.seek.setEnabled(has_audio)
        for button in self.nav_buttons.values():
            button.setEnabled(not busy)
        has_selection = not busy and self.selection() is not None
        self.open_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)
        self.reload_button.setEnabled(not busy)

    def launch(self, job: Callable, success: Callable, message: str) -> None:
        if self.thread is not None:
            return
        self.status.setText(message)
        self.progress.setRange(0, 0)
        self.thread = QThread(self)
        self.worker = Worker(job)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.complete_job = success
        self.worker.done.connect(self.job_result)
        self.worker.failed.connect(self.error)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.finished)
        self.thread.start()
        self.refresh()

    @Slot(object)
    def job_result(self, result: object) -> None:
        if self.complete_job is not None:
            self.complete_job(result)

    @Slot(int, int)
    def update_progress(self, index: int, total: int) -> None:
        self.progress.setRange(0, total)
        self.progress.setValue(index)
        self.status.setText(
            self.tr_text(
                'Generating turn {index} of {total}…', index=index + 1, total=total
            )
        )

    @Slot(str)
    def error(self, message: str) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        localized = VI.get(message, message) if self.language == 'vi' else message
        self.status.setText(self.tr_text('Error: {message}', message=localized))
        QMessageBox.warning(self, APP_NAME, localized)

    @Slot()
    def finished(self) -> None:
        self.thread.deleteLater()
        self.thread = None
        self.worker = None
        self.complete_job = None
        self.refresh()

    @Slot()
    def start_generation(self) -> None:
        self.player.stop()
        draft, current = self.draft(), self.project
        output_dir = self.session.path

        def job(progress):
            if not draft.title:
                raise ValueError('Enter a project name.')
            result = generate_audio(
                draft.text,
                draft.speakers,
                draft.speed,
                draft.pause,
                output_dir,
                engine=synthesize,
                progress=progress,
                speaker_pitches={
                    name.strip(): pitch
                    for (name, _), pitch in zip(
                        draft.speakers, draft.speaker_pitches, strict=True
                    )
                },
            )
            path = Path(result.wav_path)
            try:
                project = self.store.save(draft, current, path)
            except (OSError, RuntimeError, ValueError, sqlite3.Error):
                path.unlink(missing_ok=True)
                raise
            return project, result

        def done(pair: tuple[Project, GeneratedAudio]) -> None:
            project, generated = pair
            self.project_saved(project, draft)
            self.generated(generated)

        self.launch(job, done, self.tr_text('Preparing the model…'))

    def set_preview(self, wav: str | None) -> None:
        previous = Path(self.wav) if self.wav else None
        self.wav = wav
        self.player.stop()
        self.player.setSource(QUrl.fromLocalFile(wav) if wav else QUrl())
        if (
            previous is not None
            and str(previous) != wav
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

    @Slot(object)
    def generated(self, result: GeneratedAudio) -> None:
        self.set_preview(result.wav_path)
        self.progress.setRange(0, result.turn_count)
        self.progress.setValue(result.turn_count)
        self.status.setText(
            self.tr_text(
                'Generated {duration:.1f} seconds of audio.', duration=result.duration
            )
        )

    def save(self, mp3: bool) -> None:
        wav = self.wav
        if wav is None or self.thread is not None:
            return
        extension = 'mp3' if mp3 else 'wav'
        dialog = QFileDialog(self, self.tr_text('Save audio'))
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
                self,
                APP_NAME,
                self.tr_text(
                    'Choose a file with the .{extension} extension.',
                    extension=extension,
                ),
            )
            return
        replace_existing = not confirm_in_app
        if confirm_in_app and target.exists():
            buttons = QMessageBox.StandardButton
            answer = QMessageBox.question(
                self,
                self.tr_text('Replace existing file'),
                self.tr_text(
                    'A file named “{name}” already exists. Replace it?',
                    name=target.name,
                ),
                buttons.Yes | buttons.No,
                buttons.No,
            )
            if answer != buttons.Yes:
                return
            replace_existing = True

        self.export_audio(target, mp3=mp3, replace_existing=replace_existing)

    def export_audio(
        self, target: Path, *, mp3: bool, replace_existing: bool = False
    ) -> None:
        wav = self.wav
        if wav is None or self.thread is not None:
            return

        def job(_progress):
            source = export_mp3(wav) if mp3 else wav
            save_export(source, target, replace_existing=replace_existing)
            return str(target)

        self.launch(job, self.saved, self.tr_text('Saving audio…'))

    @Slot(object)
    def saved(self, target: str) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(100)
        self.status.setText(self.tr_text('Saved to {target}', target=target))

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.thread is not None:
            QMessageBox.information(
                self,
                self.tr_text('Task in progress'),
                self.tr_text('Wait for the task to finish before closing the app.'),
            )
            event.ignore()
            return
        if not self.can_replace_draft():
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
