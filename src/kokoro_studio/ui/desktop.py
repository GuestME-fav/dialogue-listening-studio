"""Qt interface for generating, playing and saving local audio."""

import logging
import sqlite3
import sys
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QObject,
    QSettings,
    QSignalBlocker,
    Qt,
    QThread,
    QUrl,
    QVariantAnimation,
    Signal,
    Slot,
)
from PySide6.QtGui import QCloseEvent, QIcon, QKeySequence, QPixmap, QShortcut
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSlider,
    QStackedWidget,
    QStyle,
    QTabWidget,
    QTextBrowser,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import delete, isValid

from kokoro_studio.branding import APP_NAME, LOGO_PATH
from kokoro_studio.core.cancellation import GenerationCancelled, GenerationControl
from kokoro_studio.core.direction import EMOTIONS, EXPRESSIVE_VOICES
from kokoro_studio.core.generation import GeneratedAudio
from kokoro_studio.core.voices import VOICES
from kokoro_studio.runtime.export import export_mp3, save_export
from kokoro_studio.runtime.expressive import supported
from kokoro_studio.runtime.expressive_assets import download_voice_files, voice_files
from kokoro_studio.runtime.kokoro import (
    available_voices,
    download_voice,
    remove_voice,
)
from kokoro_studio.runtime.paths import desktop_log_dir
from kokoro_studio.runtime.projects import Draft, Project, ProjectStore
from kokoro_studio.runtime.rendering import render_draft
from kokoro_studio.runtime.session import AudioSession
from kokoro_studio.ui.desktop_text import DOCUMENTS, GUIDE, VI, voice_caption
from kokoro_studio.ui.desktop_theme import STYLE, pixel_icon
from kokoro_studio.ui.direction_editor import DEFAULT_DIRECTIONS, DirectionEditor
from kokoro_studio.ui.help_documents import read_help_document

logger = logging.getLogger(__name__)
EXAMPLE = 'Rosy: Hello, Emily!\nEmily: Hi, Rosy! How are you?'
CHARACTER_PANEL_WIDTH = 310
EXPRESSIVE_PATH_KEYS = ('expressive/archive', 'expressive/model')


class Worker(QObject):
    done = Signal(object)
    failed = Signal(str)
    cancelled = Signal()
    progress = Signal(int, int)
    finished = Signal()

    def __init__(self, job: Callable):
        super().__init__()
        self.job = job

    @Slot()
    def run(self) -> None:
        try:
            self.done.emit(self.job(self.progress.emit))
        except GenerationCancelled:
            self.cancelled.emit()
        except Exception as exc:
            logger.exception('Desktop task failed')
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()


class Window(QWidget):
    asset_transfer = Signal(str, bool)

    def __init__(
        self,
        store: ProjectStore | None = None,
        *,
        session: AudioSession | None = None,
        settings: QSettings | None = None,
        expressive_only: bool = False,
    ):
        super().__init__()
        self.expressive_only = expressive_only
        self.expressive_cache = desktop_log_dir().parent / 'expressive-voices'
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
        self.labels: list[tuple[QLabel | QPushButton | QCheckBox, str]] = []
        self.wav: str | None = None
        self.thread: QThread | None = None
        self.worker: Worker | None = None
        self.complete_job: Callable | None = None
        self.after_save: Callable | None = None
        self.generation_control: GenerationControl | None = None
        self.download_control: GenerationControl | None = None
        self.local_voices: set[str] | None = None
        self.asset_transfer.connect(self.show_asset_transfer)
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
        for name in ('Studio', 'Projects', 'New project', 'Voices', 'Settings', 'Help'):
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
        self.editor_page.installEventFilter(self)
        self.projects_page = self.build_projects()
        self.voices_page = self.build_voices()
        self.settings_page = self.build_settings()
        self.help_page = self.build_help()
        self.page_by_name = {
            'Studio': self.editor_page,
            'Projects': self.projects_page,
            'Voices': self.voices_page,
            'Settings': self.settings_page,
            'Help': self.help_page,
        }
        for page in self.page_by_name.values():
            self.pages.addWidget(page)
        footer = QHBoxLayout()
        layout.addLayout(footer)
        self.status = self.label('Ready')
        self.status.setObjectName('status')
        self.status.setWordWrap(True)
        footer.addWidget(self.status, 1)
        self.progress = QProgressBar()
        self.progress.setFixedWidth(160)
        self.progress.setValue(0)
        footer.addWidget(self.progress)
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
        workspace = QHBoxLayout(page)
        workspace.setContentsMargins(10, 0, 0, 0)
        workspace.setSpacing(10)
        self.script_workspace = QWidget()
        layout = QVBoxLayout(self.script_workspace)
        layout.setContentsMargins(0, 0, 0, 0)
        workspace.addWidget(self.script_workspace, 1)
        toolbar = QHBoxLayout()
        script_heading = self.label('Your listening script', heading=True)
        script_heading.setWordWrap(True)
        toolbar.addWidget(script_heading, 1)
        self.character_toggle = QPushButton()
        self.character_toggle.setCheckable(True)
        self.labels.append((self.character_toggle, 'Characters'))
        self.character_toggle.toggled.connect(self.set_character_panel)
        toolbar.addWidget(self.character_toggle)
        layout.addLayout(toolbar)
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
        self.script.setMinimumHeight(155)
        layout.addWidget(self.script, 1)
        self.cue_controls = QWidget()
        cue_row = QHBoxLayout(self.cue_controls)
        cue_row.setContentsMargins(0, 0, 0, 0)
        self.cues = QComboBox()
        self.cues.addItem('', 'pause')
        for cue in EMOTIONS:
            self.cues.addItem('', cue)
        cue_row.addWidget(self.cues)
        cue_row.addWidget(self.button('Insert cue', self.insert_cue))
        cue_row.addStretch()
        layout.addWidget(self.cue_controls)

        self.generate = self.button('Generate audio', self.start_generation)
        self.generate.setObjectName('generate')
        generate_actions = QHBoxLayout()
        generate_actions.addWidget(self.generate, 1)
        self.stop_generation_button = self.button(
            'Stop generating', self.stop_generation
        )
        generate_actions.addWidget(self.stop_generation_button)
        layout.addLayout(generate_actions)

        preview = QFrame()
        preview.setObjectName('preview')
        audio_layout = QVBoxLayout(preview)
        layout.addWidget(preview)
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
        audio_layout.addWidget(self.seek)

        self.actions = []
        for actions in (
            (
                ('Play', self.player.play),
                ('Pause', self.player.pause),
                ('Stop', self.player.stop),
            ),
            (
                ('Save WAV', lambda: self.save(False)),
                ('Save MP3', lambda: self.save(True)),
            ),
        ):
            buttons = QHBoxLayout()
            audio_layout.addLayout(buttons)
            for label, action in actions:
                button = self.button(label, action)
                buttons.addWidget(button, 1)
                self.actions.append(button)
        self.character_panel = self.build_character_panel()
        workspace.addWidget(self.character_panel)
        self.character_panel.setFixedWidth(0)
        self.character_panel.hide()
        self.character_slide = QVariantAnimation(self.character_panel)
        self.character_slide.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.character_slide.valueChanged.connect(self.set_character_panel_width)
        self.character_slide.finished.connect(self.finish_character_slide)
        self.close_characters = QShortcut(QKeySequence(Qt.Key.Key_Escape), page)
        self.close_characters.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        self.close_characters.activated.connect(lambda: self.set_character_panel(False))
        self.close_characters.setEnabled(False)
        self.show_directions(False)
        return page

    def build_character_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName('characters')
        layout = QVBoxLayout(panel)
        header = QHBoxLayout()
        header.addWidget(self.label('Characters', heading=True), 1)
        self.character_close = self.button(
            'Close panel', lambda: self.set_character_panel(False)
        )
        header.addWidget(self.character_close)
        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll, 1)
        content = QWidget()
        controls = QVBoxLayout(content)
        controls.setContentsMargins(0, 0, 6, 0)
        self.voice_mode = QComboBox()
        self.voice_mode.addItem('', False)
        self.voice_mode.addItem('', True)
        self.voice_mode.model().item(1).setEnabled(supported())
        mode_label = self.label('Voice mode')
        mode_label.setBuddy(self.voice_mode)
        controls.addWidget(mode_label)
        controls.addWidget(self.voice_mode)
        mode_label.setVisible(not self.expressive_only)
        self.voice_mode.setVisible(not self.expressive_only)
        self.character_expressive_setup = self.button(
            'Set up expressive voices',
            lambda: self.show_page('Voices' if self.expressive_only else 'Settings'),
        )
        controls.addWidget(self.character_expressive_setup)
        self.direction_editor = DirectionEditor()
        self.roles = self.direction_editor.roles
        controls.addWidget(self.direction_editor)
        self.voice_mode.currentIndexChanged.connect(
            lambda _: self.show_directions(self.voice_mode.currentData())
        )
        self.cue_hint = self.label(
            'Try [angry=strong], [laugh], [sob] or [pause=0.5]. '
            'Emotion cues change the delivery of the following words.'
        )
        self.cue_hint.setWordWrap(True)
        controls.addWidget(self.cue_hint)
        controls.addSpacing(8)
        controls.addWidget(self.label('Dialogue timing', heading=True))
        timing = QFormLayout()
        timing.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        controls.addLayout(timing)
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
            timing.addRow(label, field)
            if field is self.speed and self.expressive_only:
                label.hide()
                field.hide()
        self.balance_speakers = QCheckBox()
        self.labels.append((self.balance_speakers, 'Balance speaker volume'))
        controls.addWidget(self.balance_speakers)
        controls.addStretch()
        scroll.setWidget(content)
        return panel

    def set_character_panel(self, opened: bool, *, animated: bool = True) -> None:
        self.character_slide.stop()
        panel = self.character_panel
        with QSignalBlocker(self.character_toggle):
            self.character_toggle.setChecked(opened)
        self.close_characters.setEnabled(opened)
        if opened:
            panel.show()
        elif panel.isAncestorOf(QApplication.focusWidget()):
            self.character_toggle.setFocus()
        panel.setEnabled(opened)
        target = CHARACTER_PANEL_WIDTH if opened else 0
        duration = self.style().styleHint(QStyle.StyleHint.SH_Widget_Animation_Duration)
        if not animated or not self.editor_page.isVisible() or not duration:
            self.set_character_panel_width(target)
            self.finish_character_slide()
            return
        self.character_slide.setStartValue(panel.width())
        self.character_slide.setEndValue(target)
        self.character_slide.setDuration(duration)
        self.character_slide.start()

    def set_character_panel_width(self, width: int) -> None:
        layout = self.editor_page.layout()
        margins = layout.contentsMargins()
        remaining = (
            self.editor_page.width()
            - margins.left()
            - margins.right()
            - layout.spacing()
            - self.script_workspace.minimumSizeHint().width()
        )
        self.character_panel.setFixedWidth(max(0, min(width, remaining)))

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.editor_page and event.type() == QEvent.Type.Resize:
            if self.character_toggle.isChecked():
                self.set_character_panel_width(
                    int(self.character_slide.currentValue() or 0)
                    if self.character_slide.state() == QVariantAnimation.State.Running
                    else CHARACTER_PANEL_WIDTH
                )
            elif self.character_panel.isVisible():
                self.set_character_panel_width(self.character_panel.width())
        return super().eventFilter(watched, event)

    def finish_character_slide(self) -> None:
        if not self.character_toggle.isChecked():
            self.character_panel.hide()
            self.character_panel.setEnabled(self.thread is None)
        elif self.character_toggle.hasFocus():
            self.direction_editor.selector.setFocus()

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

    def build_voices(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self.label('Voices', heading=True))
        self.voice_tabs = QTabWidget()
        layout.addWidget(self.voice_tabs)
        standard = QWidget()
        standard_layout = QVBoxLayout(standard)
        hint = self.label(
            'Kokoro downloads missing voices when you generate audio. '
            'Download a voice here to prepare it for offline use.'
        )
        hint.setWordWrap(True)
        standard_layout.addWidget(hint)
        self.voice_offline_hint = self.label(
            'Downloads are off. Allow model downloads in Settings to add a voice.'
        )
        self.voice_offline_hint.setWordWrap(True)
        standard_layout.addWidget(self.voice_offline_hint)
        self.voice_list = QTreeWidget()
        self.voice_list.setRootIsDecorated(False)
        self.voice_list.setAlternatingRowColors(True)
        self.voice_list.setColumnCount(2)
        self.voice_list.setColumnWidth(0, 240)
        self.voice_rows = {}
        for name, code in VOICES.items():
            item = QTreeWidgetItem(self.voice_list)
            item.setData(0, Qt.ItemDataRole.UserRole, (name, code))
            self.voice_rows[code] = item
        self.voice_list.itemSelectionChanged.connect(self.refresh)
        standard_layout.addWidget(self.voice_list, 1)
        actions = QHBoxLayout()
        self.download_voice_button = self.button(
            'Download voice', lambda: self.change_voice_download(download=True)
        )
        self.remove_voice_button = self.button(
            'Remove download', lambda: self.change_voice_download(download=False)
        )
        self.reload_voices_button = self.button('Refresh', self.refresh_voice_list)
        for button in (
            self.download_voice_button,
            self.remove_voice_button,
            self.reload_voices_button,
        ):
            actions.addWidget(button)
        actions.addStretch()
        standard_layout.addLayout(actions)
        self.voice_tabs.addTab(standard, '')

        expressive = QWidget()
        expressive_layout = QVBoxLayout(expressive)
        expressive_hint = self.label(
            'All four voices share a one-time download of about 1.35 GB. '
            'Once ready, they generate audio offline.'
            if self.expressive_only
            else 'These four voices share one expressive model. Choose the voice mode in '
            'Studio and assign a voice to each character. Character names stay the same.'
        )
        expressive_hint.setWordWrap(True)
        expressive_layout.addWidget(expressive_hint)
        self.expressive_voice_library = QListWidget()
        self.expressive_voice_library.addItems(list(EXPRESSIVE_VOICES.values()))
        self.expressive_voice_library.setSelectionMode(
            QListWidget.SelectionMode.NoSelection
        )
        expressive_layout.addWidget(self.expressive_voice_library, 1)
        expressive_status_row = QHBoxLayout()
        self.expressive_voice_status = QLabel()
        self.expressive_voice_status.setWordWrap(True)
        expressive_status_row.addWidget(self.expressive_voice_status, 1)
        self.expressive_setup_button = self.button(
            'Download voice files'
            if self.expressive_only
            else 'Set up expressive voices',
            self.download_expressive_voices
            if self.expressive_only
            else lambda: self.show_page('Settings'),
        )
        expressive_status_row.addWidget(self.expressive_setup_button)
        self.cancel_voice_download = self.button(
            'Cancel download', self.stop_voice_download
        )
        self.cancel_voice_download.hide()
        expressive_status_row.addWidget(self.cancel_voice_download)
        expressive_layout.addLayout(expressive_status_row)
        self.voice_tabs.addTab(expressive, '')
        if self.expressive_only:
            self.voice_tabs.setTabVisible(0, False)
            self.voice_tabs.setCurrentIndex(1)
        self.voice_tabs.currentChanged.connect(self.voice_tab_changed)
        return page

    def voice_tab_changed(self, index: int) -> None:
        if index == 0:
            self.refresh_voice_list()
        else:
            self.refresh_expressive_voice_status()

    def refresh_expressive_voice_status(self) -> None:
        ready = self.has_expressive_files()
        if not supported():
            message = 'Expressive voices are unavailable on this build.'
        elif ready:
            message = 'Both files are selected. DLS checks them when you generate.'
        elif self.expressive_only:
            message = 'Download the voice files to generate audio.'
        else:
            message = 'Select the runtime ZIP and model file in Settings.'
        self.expressive_voice_status.setText(self.tr_text(message))
        self.expressive_setup_button.setEnabled(supported() and self.thread is None)
        if self.expressive_only:
            self.expressive_setup_button.setText(
                self.tr_text('Verify voice files' if ready else 'Download voice files')
            )
            self.generate.setText(
                self.tr_text('Generate audio' if ready else 'Set up voices…')
            )

    def configured_voice_files(self) -> tuple[str, str]:
        archive, model = (
            self.settings.value(key, '', type=str).strip()
            for key in EXPRESSIVE_PATH_KEYS
        )
        return archive, model

    def expressive_files(self) -> tuple[str, ...]:
        configured = self.configured_voice_files()
        return (
            voice_files(self.expressive_cache, configured)
            if self.expressive_only
            else configured
        )

    def has_expressive_files(self) -> bool:
        return all(self.expressive_files())

    def download_expressive_voices(self) -> None:
        if self.thread is not None:
            return
        control = GenerationControl()
        self.download_control = control
        configured = self.configured_voice_files()

        def downloaded(paths):
            for key, path in zip(EXPRESSIVE_PATH_KEYS, paths, strict=True):
                self.settings.setValue(key, path)
                self.expressive_fields[key].setText(path)
            self.show_directions(self.voice_mode.currentData())
            self.show_page('Studio')
            self.status.setText(
                self.tr_text('Voice files are ready. Generate audio in Studio.')
            )

        self.launch(
            lambda progress: download_voice_files(
                self.expressive_cache, configured, control, progress
            ),
            downloaded,
            self.tr_text('Checking voice files…'),
        )

    def stop_voice_download(self) -> None:
        if self.download_control is not None:
            self.download_control.stop()
            self.cancel_voice_download.setEnabled(False)
            self.status.setText(self.tr_text('Stopping the voice download…'))

    def selected_voice(self) -> tuple[str, str] | None:
        items = self.voice_list.selectedItems()
        return items[0].data(0, Qt.ItemDataRole.UserRole) if items else None

    def render_voices(self) -> None:
        for name, code in VOICES.items():
            item = self.voice_rows[code]
            item.setText(0, voice_caption(name, self.tr_text))
            status = 'Checking voice files…'
            if self.local_voices is not None:
                status = (
                    'Downloaded'
                    if code in self.local_voices
                    else 'Available to download'
                )
            item.setText(1, self.tr_text(status))

    def refresh_voice_list(self) -> None:
        def updated(local: set[str]) -> None:
            self.local_voices = local
            self.render_voices()
            self.status.setText(self.tr_text('Voice list updated.'))

        self.launch(
            lambda _: available_voices(), updated, self.tr_text('Checking voice files…')
        )

    def change_voice_download(self, *, download: bool) -> None:
        selected = self.selected_voice()
        if selected is None or self.thread is not None:
            return
        name, code = selected
        voice = voice_caption(name, self.tr_text)
        cache_only = self.cache_only.isChecked()
        if download and cache_only:
            return
        if not download and not self.confirm(
            self.tr_text('Remove download'),
            self.tr_text(
                'Remove the downloaded copy of {voice}? Your saved projects and audio will be kept.',
                voice=voice,
            ),
        ):
            return

        def job(_) -> set[str]:
            if download:
                download_voice(code, cache_only=cache_only)
            else:
                remove_voice(code)
            return available_voices()

        def updated(local: set[str]) -> None:
            self.local_voices = local
            self.render_voices()
            self.status.setText(
                self.tr_text(
                    '{voice} is ready to use.'
                    if download
                    else 'Removed the download for {voice}.',
                    voice=voice,
                )
            )

        self.launch(
            job,
            updated,
            self.tr_text(
                'Downloading {voice} and saving it on this computer…'
                if download
                else 'Removing the download for {voice}…',
                voice=voice,
            ),
        )

    def build_settings(self) -> QWidget:
        page = QWidget()
        layout = QFormLayout(page)
        self.language_choice = QComboBox()
        self.language_choice.addItem('English', 'en')
        self.language_choice.addItem('Tiếng Việt', 'vi')
        self.language_choice.setCurrentIndex(int(self.language == 'vi'))
        self.language_choice.currentIndexChanged.connect(self.change_language)
        layout.addRow(self.label('Display language'), self.language_choice)
        self.cache_only = QCheckBox()
        self.labels.append((self.cache_only, 'Use downloaded Kokoro assets only'))
        self.cache_only.setChecked(
            self.settings.value('kokoro/cache_only', False, type=bool)
        )
        self.cache_only.toggled.connect(
            lambda checked: self.settings.setValue('kokoro/cache_only', checked)
        )
        self.cache_only.toggled.connect(self.refresh)
        layout.addRow(self.cache_only)
        self.cache_only.setVisible(not self.expressive_only)
        hint = self.label(
            'Download the voice files in Voices. If you already have both files, select them here.'
            if self.expressive_only
            else 'Expressive voices read English scripts. Download the runtime ZIP and Qwen3-TTS '
            'model once using the user guide. Select both files to use all four voices offline.'
        )
        hint.setWordWrap(True)
        layout.addRow(hint)
        self.expressive_fields = {}
        for key, caption, pattern in (
            ('expressive/archive', 'Runtime ZIP', '*.zip'),
            ('expressive/model', 'Expressive model', '*.gguf'),
        ):
            row = QHBoxLayout()
            path = QLineEdit(self.settings.value(key, '', type=str))
            self.expressive_fields[key] = path
            path.setReadOnly(True)
            label = self.label(caption)
            label.setBuddy(path)
            row.addWidget(path, 1)
            action = self.button(
                'Browse…',
                lambda k=key, c=caption, p=pattern, field=path: self.choose_asset(
                    k, c, p, field
                ),
            )
            action.setEnabled(supported())
            row.addWidget(action)
            layout.addRow(label, row)
        return page

    def choose_asset(
        self, key: str, caption: str, pattern: str, field: QLineEdit
    ) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr_text(caption),
            field.text(),
            f'{self.tr_text(caption)} ({pattern})',
        )
        if path:
            self.settings.setValue(key, path)
            field.setText(path)
            self.refresh_expressive_voice_status()
            self.show_directions(self.voice_mode.currentData())

    def build_help(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self.label('Help', heading=True))
        self.help_text = QTextBrowser()
        self.help_text.setOpenLinks(False)
        layout.addWidget(self.help_text, 1)
        links = QGridLayout()
        buttons = [self.button('Help', self.show_guide)]
        buttons.extend(
            self.button(name, lambda path=path: self.show_document(path))
            for name, path in DOCUMENTS
        )
        for index, button in enumerate(buttons):
            links.addWidget(button, index // 3, index % 3)
        layout.addLayout(links)
        return page

    def show_guide(self) -> None:
        self.help_text.setHtml(VI['guide'] if self.language == 'vi' else GUIDE)

    def show_document(self, path: str) -> None:
        text = read_help_document(path)
        if text is None:
            self.help_text.setPlainText(
                self.tr_text('This help document is missing from this installation.')
            )
            return
        self.help_text.setMarkdown(text)

    def apply_language(self) -> None:
        for widget, key in self.labels:
            widget.setText(self.tr_text(key))
        self.script.setAccessibleName(self.tr_text('Your listening script'))
        self.character_panel.setAccessibleName(self.tr_text('Characters'))
        self.direction_editor.translate(self.tr_text)
        for index in range(self.cues.count()):
            cue = self.cues.itemData(index)
            self.cues.setItemText(
                index, self.tr_text('Short pause' if cue == 'pause' else cue.title())
            )
            self.cues.setItemData(index, f'[{cue}]', Qt.ItemDataRole.ToolTipRole)
        self.cues.setAccessibleName(self.tr_text('Script cue'))
        modes = ('Standard voices', 'Expressive voices (preview)')
        for index, mode in enumerate(modes):
            self.voice_mode.setItemText(index, self.tr_text(mode))
            self.voice_tabs.setTabText(index, self.tr_text(mode))
        self.expressive_voice_library.setAccessibleName(self.tr_text(modes[1]))
        self.show_directions(self.voice_mode.currentData())
        self.project_list.setHeaderLabels(
            [self.tr_text(key) for key in ('Project name', 'Last saved', 'Local size')]
        )
        self.voice_list.setHeaderLabels(
            [self.tr_text(key) for key in ('Voice', 'Voice status')]
        )
        self.render_voices()
        self.refresh_expressive_voice_status()
        self.storage_label.setText(
            self.tr_text('Local storage: {path}', path=self.store.database.parent)
        )
        self.show_guide()

    def change_language(self) -> None:
        self.language = self.language_choice.currentData()
        self.settings.setValue('language', self.language)
        self.apply_language()

    def show_page(self, name: str) -> None:
        if name != 'Studio':
            self.set_character_panel(False, animated=False)
        self.pages.setCurrentWidget(self.page_by_name[name])
        for key, button in self.nav_buttons.items():
            button.setChecked(key == name)
        if name == 'Projects':
            self.list_projects()
        elif name == 'Voices':
            self.voice_tab_changed(self.voice_tabs.currentIndex())

    def draft(self) -> Draft:
        expressive = self.voice_mode.currentData()
        directions = self.direction_editor.directions()
        return Draft(
            self.project_name.text().strip(),
            self.script.toPlainText(),
            [[role.text(), voice.currentData()] for role, voice, _ in self.roles],
            self.speed.value(),
            self.pause.value(),
            [pitch.value() for _, _, pitch in self.roles],
            self.balance_speakers.isChecked(),
            expressive,
            directions if expressive or directions != DEFAULT_DIRECTIONS else (),
        )

    def show_directions(self, enabled: bool) -> None:
        self.direction_editor.set_mode(enabled)
        self.character_expressive_setup.setVisible(
            enabled and supported() and not self.has_expressive_files()
        )
        self.cue_controls.setVisible(enabled)
        self.cue_hint.setVisible(enabled)
        self.speed.setEnabled(not enabled)
        self.speed.setToolTip(
            self.tr_text('The expressive model sets speech speed.') if enabled else ''
        )
        if self.character_toggle.isChecked():
            self.set_character_panel_width(self.character_panel.width())

    def insert_cue(self) -> None:
        cursor = self.script.textCursor()
        cursor.setPosition(cursor.selectionStart())
        cursor.insertText(f'[{self.cues.currentData()}] ')
        self.script.setTextCursor(cursor)
        self.script.setFocus()

    def reset_editor(self) -> None:
        self.project = None
        self.set_character_panel(False, animated=False)
        self.project_name.setText(self.tr_text('Untitled exercise'))
        self.script.setPlainText(EXAMPLE)
        for i, (role, voice, pitch) in enumerate(self.roles):
            role.setText(('Rosy', 'Emily', '', '')[i])
            voice.setCurrentIndex(i)
            pitch.setValue(0)
        self.speed.setValue(0.9)
        self.pause.setValue(0.6)
        self.balance_speakers.setChecked(False)
        self.direction_editor.set_directions(())
        self.direction_editor.selector.setCurrentIndex(0)
        self.voice_mode.setCurrentIndex(int(self.expressive_only))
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

    def draft_decision(self) -> QMessageBox.StandardButton:
        buttons = QMessageBox.StandardButton
        dialog = QMessageBox(
            QMessageBox.Icon.Question,
            self.tr_text('Save project changes?'),
            self.tr_text('This project has unsaved changes.'),
            buttons.Save | buttons.Discard | buttons.Cancel,
            self,
        )
        for button, label in (
            (buttons.Save, 'Save project'),
            (buttons.Discard, "Don't save"),
            (buttons.Cancel, 'Cancel'),
        ):
            dialog.button(button).setText(self.tr_text(label))
        dialog.setDefaultButton(buttons.Cancel)
        dialog.setEscapeButton(buttons.Cancel)
        return QMessageBox.StandardButton(dialog.exec())

    def can_replace_draft(self, after_save: Callable) -> bool:
        if self.draft() == self.saved_draft:
            return True
        decision = self.draft_decision()
        if decision == QMessageBox.StandardButton.Save:
            self.save_draft(after_save)
        return decision == QMessageBox.StandardButton.Discard

    def new_project(self) -> None:
        if self.thread is None and self.can_replace_draft(self.new_project):
            self.reset_editor()
            self.show_page('Studio')

    def list_projects(self) -> None:
        try:
            projects = self.store.list()
        except (OSError, RuntimeError, sqlite3.Error) as error:
            self.error(str(error))
            return
        tree = self.project_list
        selected = self.selection()
        role = Qt.ItemDataRole.UserRole
        wanted = {project.id for project in projects}
        items = {}
        # Keep unaffected rows alive for accessibility clients holding their handles.
        with QSignalBlocker(tree):
            for row in range(tree.topLevelItemCount() - 1, -1, -1):
                item = tree.topLevelItem(row)
                project_id = item.data(0, role).id
                if project_id in wanted:
                    items[project_id] = item
                else:
                    tree.takeTopLevelItem(row)

            for row, project in enumerate(projects):
                item = items.get(project.id)
                if item is None:
                    item = QTreeWidgetItem()
                if item.data(0, role) != project:
                    updated = datetime.fromisoformat(project.updated).astimezone()
                    size = f'{project.bytes / (1024 * 1024):.2f} MiB'
                    item.setText(0, project.title)
                    item.setText(1, f'{updated:%Y-%m-%d %H:%M}')
                    item.setText(2, size)
                    item.setData(0, role, project)
                index = tree.indexOfTopLevelItem(item)
                if index != row:
                    if index >= 0:
                        tree.takeTopLevelItem(index)
                    tree.insertTopLevelItem(row, item)

            if selected is not None:
                item = items.get(selected.id)
                if item is None:
                    tree.clearSelection()
                elif not item.isSelected():
                    tree.setCurrentItem(item)
        self.refresh()

    def selection(self) -> Project | None:
        items = self.project_list.selectedItems()
        return items[0].data(0, Qt.ItemDataRole.UserRole) if items else None

    def open_selected(self) -> None:
        project = self.selection()

        def open_project() -> None:
            self.launch(
                lambda _: self.store.open(project.id, self.session.path),
                self.project_opened,
                self.tr_text('Opening project…'),
            )

        if (
            self.thread is None
            and project is not None
            and self.can_replace_draft(open_project)
        ):
            open_project()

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
        self.balance_speakers.setChecked(draft.balance_speakers)
        self.direction_editor.set_directions(draft.directions)
        self.direction_editor.selector.setCurrentIndex(0)
        self.voice_mode.setCurrentIndex(int(self.expressive_only or draft.expressive))
        self.set_preview(wav)
        self.saved_draft = self.draft()
        self.show_page('Studio')
        self.set_character_panel(self.voice_mode.currentData(), animated=False)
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

    def save_draft(self, after_save: Callable | None = None) -> None:
        draft, current = self.draft(), self.project

        def saved(project: Project) -> None:
            self.project_saved(project, draft)
            self.after_save = after_save

        self.launch(
            lambda _: self.store.save(draft, current),
            saved,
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
        self.progress.setVisible(busy)
        for control in (
            self.project_name,
            self.save_project_button,
            self.script,
            self.cue_controls,
            self.character_toggle,
            self.generate,
        ):
            control.setEnabled(not busy)
        if not busy:
            self.character_panel.setEnabled(
                self.character_toggle.isChecked() or self.character_panel.isHidden()
            )
        else:
            self.character_panel.setEnabled(False)
        control = self.generation_control
        self.stop_generation_button.setVisible(control is not None)
        self.stop_generation_button.setEnabled(
            control is not None and not control.stopped
        )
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
        selected = self.selected_voice()
        has_voice = not busy and selected is not None and self.local_voices is not None
        downloaded = has_voice and selected[1] in self.local_voices
        cache_only = self.cache_only.isChecked()
        self.download_voice_button.setEnabled(
            has_voice and not downloaded and not cache_only
        )
        self.remove_voice_button.setEnabled(downloaded)
        self.reload_voices_button.setEnabled(not busy)
        self.voice_list.setEnabled(not busy)
        self.voice_tabs.setEnabled(not busy or self.download_control is not None)
        self.voice_offline_hint.setVisible(cache_only)
        self.cancel_voice_download.setVisible(self.download_control is not None)
        self.cancel_voice_download.setEnabled(
            self.download_control is not None and not self.download_control.stopped
        )
        self.refresh_expressive_voice_status()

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
        self.worker.cancelled.connect(self.task_stopped)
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
        if self.download_control is not None:
            if not self.download_control.stopped:
                percent = index * 100 // total
                self.progress.setRange(0, 100)
                self.progress.setValue(percent)
                self.status.setText(
                    self.tr_text('Downloading voice files… {percent}%', percent=percent)
                )
            return
        if self.generation_control is not None and self.generation_control.stopped:
            return
        self.progress.setRange(0, total)
        self.progress.setValue(index)
        self.status.setText(
            self.tr_text(
                'Generating turn {index} of {total}…', index=index + 1, total=total
            )
        )

    @Slot(str, bool)
    def show_asset_transfer(self, label: str, ready: bool) -> None:
        if self.generation_control is not None and self.generation_control.stopped:
            return
        self.status.setText(
            self.tr_text(
                '{voice} is ready. Generating audio…'
                if ready
                else 'Downloading {voice} and saving it on this computer…',
                voice=voice_caption(label, self.tr_text),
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
        after_save, self.after_save = self.after_save, None
        self.thread.deleteLater()
        self.thread = None
        self.worker = None
        self.complete_job = None
        self.generation_control = None
        self.download_control = None
        self.refresh()
        if after_save is not None:
            after_save()

    @Slot()
    def stop_generation(self) -> None:
        if self.generation_control is None:
            return
        self.stop_generation_button.setEnabled(False)
        if self.generation_control.stop():
            self.status.setText(self.tr_text('Stopping audio generation…'))
            self.progress.setRange(0, 0)
        else:
            self.status.setText(self.tr_text('Saving the completed audio…'))

    @Slot()
    def task_stopped(self) -> None:
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.status.setText(
            self.tr_text(
                'Voice download cancelled.'
                if self.download_control is not None
                else 'Audio generation stopped.'
            )
        )

    @Slot()
    def start_generation(self) -> None:
        if self.thread is not None:
            return
        archive, model = self.expressive_files()
        if self.expressive_only and not (archive and model):
            self.show_page('Voices')
            return
        control = GenerationControl()
        self.generation_control = control
        self.player.stop()
        draft, current = self.draft(), self.project
        output_dir = self.session.path
        cache_only = self.cache_only.isChecked()

        def job(progress):
            result = render_draft(
                draft,
                output_dir,
                control=control,
                progress=progress,
                cache_only=cache_only,
                on_asset_transfer=self.asset_transfer.emit,
                runtime_archive=archive,
                expressive_model=model,
            )
            path = Path(result.wav_path)
            try:
                control.begin_save()
                project = self.store.save(draft, current, path)
            except (
                GenerationCancelled,
                OSError,
                RuntimeError,
                ValueError,
                sqlite3.Error,
            ):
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
        if not self.can_replace_draft(self.close):
            event.ignore()
            return
        if isValid(self.player):
            self.player.stop()
            self.player.setSource(QUrl())
            # The native player can otherwise hold the WAV until the window is deleted.
            delete(self.player)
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
    expressive = supported()
    if sys.platform == 'linux' and getattr(sys, 'frozen', False) and not expressive:
        QMessageBox.warning(
            None,
            APP_NAME,
            'This build requires a Linux x64 CPU with AVX2, FMA and F16C.',
        )
        return 1
    window = Window(expressive_only=expressive)
    window.show()
    return app.exec()
