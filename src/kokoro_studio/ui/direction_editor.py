"""Desktop controls for the four local character directions."""

from collections.abc import Callable

from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from kokoro_studio.core.direction import (
    EMOTIONS,
    EXPRESSIVE_VOICES,
    INTENSITIES,
    PERSONALITIES,
    Direction,
)
from kokoro_studio.core.voices import VOICES
from kokoro_studio.ui.desktop_text import voice_caption

_COLUMNS = (
    ('Voice', 'voice', EXPRESSIVE_VOICES),
    ('Personality', 'personality', {key: key for key in PERSONALITIES}),
    ('Emotion', 'emotion', {key: key.title() for key in EMOTIONS}),
    ('Intensity', 'intensity', {key: key for key in INTENSITIES}),
)
DEFAULT_DIRECTIONS = (
    Direction(voice='aiden', personality='Warm', emotion='calm'),
    Direction(voice='ryan', personality='Lively'),
    Direction(
        voice='vivian', personality='Measured', emotion='happy', intensity='Subtle'
    ),
    Direction(
        voice='serena', personality='Reserved', emotion='calm', intensity='Subtle'
    ),
)


class DirectionEditor(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.selector = QComboBox()
        self.selector.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.selector.setMinimumContentsLength(12)
        layout.addWidget(self.selector)
        self.pages = QStackedWidget()
        layout.addWidget(self.pages)
        layout.addStretch()
        self.selector.currentIndexChanged.connect(self.pages.setCurrentIndex)
        self.roles = []
        self.rows = []
        self.forms = []
        for index in range(len(DEFAULT_DIRECTIONS)):
            page = QWidget()
            form = QFormLayout(page)
            form.setContentsMargins(0, 0, 0, 0)
            form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
            self.pages.addWidget(page)
            self.selector.addItem('')
            role = QLineEdit()
            role.textChanged.connect(
                lambda name, index=index: self.update_name(index, name)
            )
            voice = QComboBox()
            voice.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
            voice.setMinimumContentsLength(13)
            for display in VOICES:
                voice.addItem(display, display)
            pitch = QSpinBox()
            pitch.setRange(-6, 6)
            for field in (role, voice, pitch):
                self.add_field(form, field)
            self.roles.append((role, voice, pitch))
            fields = []
            for _, _, values in _COLUMNS:
                box = QComboBox()
                for key, caption in values.items():
                    box.addItem(caption, key)
                self.add_field(form, box)
                fields.append(box)
            self.rows.append(fields)
            self.forms.append(form)

    def add_field(self, form: QFormLayout, field: QWidget) -> None:
        label = QLabel()
        label.setBuddy(field)
        form.addRow(label, field)

    def update_name(self, index: int, name: str) -> None:
        self.selector.setItemText(
            index, name.strip() or self.selector.itemData(index) or ''
        )

    def set_mode(self, expressive: bool) -> None:
        for form, (_, voice, _), fields in zip(
            self.forms, self.roles, self.rows, strict=True
        ):
            form.setRowVisible(voice, not expressive)
            for field in fields:
                form.setRowVisible(field, expressive)

    def translate(self, translate: Callable) -> None:
        self.selector.setAccessibleName(translate('Character to edit'))
        for number, (form, roles, fields) in enumerate(
            zip(self.forms, self.roles, self.rows, strict=True), 1
        ):
            role, voice, pitch = roles
            speaker = translate('Speaker {number}', number=number)
            self.selector.setItemData(number - 1, speaker)
            self.update_name(number - 1, role.text())
            role.setAccessibleName(speaker)
            voice.setAccessibleName(
                translate('Voice for speaker {number}', number=number)
            )
            pitch.setAccessibleName(
                translate('Pitch for speaker {number}', number=number)
            )
            pitch.setSuffix(translate(' semitones'))
            pitch.setToolTip(translate('Zero keeps the original pitch.'))
            for field, title in zip(
                roles, ('Character name', 'Voice', 'Pitch'), strict=True
            ):
                form.labelForField(field).setText(translate(title))
            for index in range(voice.count()):
                voice.setItemText(
                    index, voice_caption(voice.itemData(index), translate)
                )
            for box, (title, _, values) in zip(fields, _COLUMNS, strict=True):
                form.labelForField(box).setText(translate(title))
                box.setAccessibleName(f'{speaker} · {translate(title)}')
                for index, caption in enumerate(values.values()):
                    box.setItemText(index, translate(caption))

    def directions(self) -> tuple[Direction, ...]:
        return tuple(
            Direction(*(box.currentData() for box in row)) for row in self.rows
        )

    def set_directions(self, directions: tuple[Direction, ...]) -> None:
        for index, (row, default) in enumerate(zip(self.rows, DEFAULT_DIRECTIONS)):
            profile = directions[index] if index < len(directions) else default
            for box, (_, field, _) in zip(row, _COLUMNS, strict=True):
                choice = box.findData(getattr(profile, field))
                box.setCurrentIndex(
                    choice if choice >= 0 else box.findData(getattr(default, field))
                )
