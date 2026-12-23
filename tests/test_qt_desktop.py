import os
import subprocess
import sys
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from time import monotonic, sleep

import numpy as np
import pytest

from kokoro_studio.core.direction import Direction
from kokoro_studio.runtime import rendering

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
            # Cocoa tears down its application with the process.
            if sys.platform != 'darwin':
                application.shutdown()


def close_window(window, app):
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QMessageBox

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            window, 'draft_decision', lambda: QMessageBox.StandardButton.Discard
        )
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


def test_help_documents_stay_in_the_desktop(app, tmp_path, monkeypatch):
    from PySide6.QtCore import QUrl

    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop
    from kokoro_studio.ui.desktop_text import DOCUMENTS

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    window = desktop.Window()
    try:
        window.nav_buttons['Help'].click()
        assert not window.help_text.openLinks()
        docs = []
        for _, path in DOCUMENTS:
            window.show_document(path)
            docs.append(window.help_text.toPlainText())
        assert 'MIT License' in docs[1]
        assert 'Privacy and local processing' in docs[3]
        assert all(docs) and len(set(docs)) == len(DOCUMENTS)
        window.help_text.anchorClicked.emit(QUrl('https://example.invalid/'))
        assert window.help_text.toPlainText() == docs[-1]
        monkeypatch.setattr(desktop, 'read_help_document', lambda _: None)
        window.language_choice.setCurrentIndex(1)
        window.show_document(DOCUMENTS[0][1])
        assert window.help_text.toPlainText() == 'Bản cài này thiếu tệp trợ giúp.'
    finally:
        close_window(window, app)


def test_window_generation_and_error(app, tmp_path, monkeypatch):
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(desktop, 'AudioSession', lambda: AudioSession(tmp_path))
    cache_policies = []

    def render(*_, cache_only=False, on_asset_transfer=None, control=None):
        cache_policies.append(cache_only)
        if len(cache_policies) == 1:
            on_asset_transfer('US female · Heart', False)
            on_asset_transfer('US female · Heart', True)
        return np.full(6000, 0.1)

    monkeypatch.setattr(rendering, 'synthesize', render)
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
        assert cache_policies == [False, False]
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

        window.cache_only.setChecked(True)
        assert window.settings.value('kokoro/cache_only', type=bool)
        window.generate.click()
        wait_for_job()
        wav = window.wav
        assert wav and Path(wav).is_file() and Path(wav) != original
        assert Path(window.player.source().toLocalFile()) == Path(wav)
        assert not original.exists()
        assert not cached_mp3.exists()
        assert target.read_bytes() == saved_audio
        assert cache_policies == [False, False, True, True]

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
        close_window(window, app)
    assert not session_path.exists()


def test_stop_generation_preserves_the_preview_and_allows_retry(app, monkeypatch):
    from threading import Event

    from kokoro_studio.ui import desktop

    loading = Event()
    finish = Event()
    wait_on_engine = False

    def render(*_, control, on_asset_transfer, **__):
        if wait_on_engine:
            on_asset_transfer('US female · Heart', False)
            loading.set()
            assert finish.wait(5)
            control.check()
        return np.full(6000, 0.1)

    monkeypatch.setattr(rendering, 'synthesize', render)
    window = desktop.Window()
    window.show()

    def wait():
        end = monotonic() + 5
        while window.thread is not None and monotonic() < end:
            app.processEvents()
            sleep(0.02)
        assert window.thread is None

    try:
        window.generate.click()
        wait()
        previous = Path(window.wav)
        previous_wav = previous.read_bytes()
        previous_projects = window.store.list()
        assert not window.stop_generation_button.isVisible()

        wait_on_engine = True
        window.generate.click()
        assert loading.wait(5)
        app.processEvents()
        assert 'Downloading US female · Heart' in window.status.text()
        assert window.stop_generation_button.isVisible()
        assert window.stop_generation_button.isEnabled()
        assert not window.script.isEnabled()
        window.stop_generation_button.click()
        assert window.status.text() == 'Stopping audio generation…'
        assert not window.stop_generation_button.isEnabled()
        finish.set()
        wait()
        assert window.status.text() == 'Audio generation stopped.'
        assert window.script.isEnabled()
        assert window.generate.isEnabled()
        assert window.wav == str(previous)
        assert previous.read_bytes() == previous_wav
        assert sorted(window.session.path.glob('*.wav')) == [previous]
        assert window.store.list() == previous_projects

        wait_on_engine = False
        window.generate.click()
        wait()
        assert window.wav and window.wav != str(previous)
        assert window.store.list()[0].revision == previous_projects[0].revision + 1
    finally:
        finish.set()
        wait()
        close_window(window, app)


def test_unsaved_draft_can_be_saved_discarded_or_kept(app, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    from kokoro_studio.ui import desktop

    buttons = QMessageBox.StandardButton
    window = desktop.Window()
    window.show()
    decisions = []

    def choose(dialog):
        decisions.append(dialog.defaultButton().text())
        assert dialog.button(buttons.Save).text() == 'Save project'
        assert dialog.button(buttons.Discard).text() == "Don't save"
        assert dialog.button(buttons.Cancel).text() == 'Cancel'
        return answer.value

    monkeypatch.setattr(QMessageBox, 'exec', choose)

    def wait():
        end = monotonic() + 5
        while window.thread is not None and monotonic() < end:
            app.processEvents()
            sleep(0.02)
        assert window.thread is None

    try:
        window.project_name.setText('Draft to keep')
        window.script.setPlainText('Rosy: Keep these words if I save.')
        edited = window.draft()
        window.show_page('Settings')
        window.show_page('Studio')
        assert not decisions
        assert window.draft() == edited
        answer = buttons.Cancel
        assert not window.close()
        assert window.isVisible()
        assert window.draft() == edited
        assert decisions == ['Cancel']

        answer = buttons.Save
        window.new_project()
        wait()
        saved = window.store.list()[0]
        assert saved.title == edited.title
        assert window.draft() == window.saved_draft and window.project is None
        window.script.setPlainText('Rosy: Abandon this different draft.')

        answer = buttons.Discard
        window.show_page('Projects')
        window.project_list.setCurrentItem(window.project_list.topLevelItem(0))
        window.open_selected()
        wait()
        assert window.project == saved
        assert window.draft() == edited
        window.script.setPlainText('Rosy: Close with these edits unsaved.')
        assert window.close()
        assert not window.isVisible()
        assert len(window.store.list()) == 1
    finally:
        if window.isVisible():
            close_window(window, app)


def test_local_project_navigation_and_language(app, tmp_path, monkeypatch):
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    monkeypatch.setattr(rendering, 'synthesize', lambda *_, **__: np.full(6000, 0.1))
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
        window.balance_speakers.setChecked(True)
        window.generate.click()
        finish()
        assert window.project and window.project.title == 'English lesson – sample'
        window.nav_buttons['Projects'].click()
        assert window.pages.currentWidget() == window.projects_page
        window.nav_buttons['New project'].click()
        assert [pitch.value() for _, _, pitch in window.roles] == [0] * 4
        assert not window.balance_speakers.isChecked()
        window.nav_buttons['Projects'].click()
        window.project_list.setCurrentItem(window.project_list.topLevelItem(0))
        window.open_button.click()
        finish()
        assert [pitch.value() for _, _, pitch in window.roles] == values
        assert window.balance_speakers.isChecked()
        assert window.wav and Path(window.wav).is_file()
        window.nav_buttons['Settings'].click()
        window.language_choice.setCurrentIndex(1)
        assert window.generate.text() == 'Tạo âm thanh'
        assert window.balance_speakers.text() == 'Cân bằng âm lượng nhân vật'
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


def test_expressive_only_windows_sets_up_voices_from_studio(app, tmp_path, monkeypatch):
    from kokoro_studio.runtime.projects import Draft
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    paths = (str(tmp_path / 'runtime.zip'), str(tmp_path / 'model.gguf'))
    requests = []

    def download(_cache, configured, control, progress):
        requests.append(configured)
        control.check()
        progress(150, 150)
        return paths

    monkeypatch.setattr(desktop, 'supported', lambda: True)
    monkeypatch.setattr(desktop, 'voice_files', lambda _cache, configured: configured)
    monkeypatch.setattr(desktop, 'download_voice_files', download)
    session = AudioSession(tmp_path / 'audio')
    window = desktop.Window(session=session, expressive_only=True)
    try:
        assert window.draft().expressive
        assert window.voice_mode.isHidden()
        assert not window.voice_tabs.isTabVisible(0)
        assert window.generate.text() == 'Set up voices…'
        window.generate.click()
        assert window.pages.currentWidget() is window.voices_page
        assert not requests
        window.expressive_setup_button.click()
        deadline = monotonic() + 5
        while window.thread is not None and monotonic() < deadline:
            app.processEvents()
            sleep(0.02)
        assert window.thread is None
        assert requests == [('', '')]
        assert window.expressive_files() == paths
        assert window.generate.text() == 'Generate audio'
        assert window.pages.currentWidget() is window.editor_page
        assert not window.stop_generation_button.isVisible()
        legacy = Draft(
            'Exercise',
            'Reader: A sentence.',
            [['Reader', next(iter(desktop.VOICES))]],
            0.9,
            0.6,
            [0],
        )
        saved = window.store.save(legacy)
        window.project_opened(window.store.open(saved.id, session.path))
        assert window.draft().expressive
        assert window.draft().text == legacy.text
        assert window.draft().directions[0].voice == 'aiden'
    finally:
        close_window(window, app)


def test_expressive_directions_follow_the_project(app, tmp_path, monkeypatch):
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    monkeypatch.setattr(
        rendering, 'synthesize', lambda *_: pytest.fail('unexpected Kokoro call')
    )
    heard = []

    @contextmanager
    def local_engine(archive, model, *, control=None):
        assert (archive, model) == ('runtime.zip', 'voice.gguf')

        def render(text, direction):
            heard.append((text, direction))
            return np.full(6000, 0.1)

        yield render

    monkeypatch.setattr(rendering, 'expressive_engine', local_engine)
    window = desktop.Window()
    monkeypatch.setattr(window, 'confirm', lambda *_: True)
    monkeypatch.setattr(window, 'error', lambda message: pytest.fail(message))
    starter_profiles = (
        Direction('aiden', 'Warm', 'calm', 'Moderate'),
        Direction('ryan', 'Lively', 'neutral', 'Moderate'),
        Direction('vivian', 'Measured', 'happy', 'Subtle'),
        Direction('serena', 'Reserved', 'calm', 'Subtle'),
    )
    try:
        assert window.direction_editor.directions() == starter_profiles
        assert not window.voice_mode.currentData()
        assert not window.has_expressive_files()
        window.settings.setValue('expressive/archive', 'runtime.zip')
        window.settings.setValue('expressive/model', 'voice.gguf')
        window.voice_mode.setCurrentIndex(1)
        assert not window.speed.isEnabled()
        voice, personality, emotion, intensity = window.direction_editor.rows[0]
        for box, key in zip(
            (voice, personality, emotion, intensity),
            ('serena', 'Warm', 'calm', 'Subtle'),
            strict=True,
        ):
            box.setCurrentIndex(box.findData(key))
        window.script.setPlainText('Rosy: [angry=strong] Hello.\nEmily: Hi.')
        draft = window.draft()
        window.generate.click()
        for _ in range(100):
            app.processEvents()
            if window.thread is None:
                break
            sleep(0.02)
        assert window.thread is None
        assert window.project and window.wav
        assert [profile.voice for _, profile in heard] == ['serena', 'ryan']
        assert heard[1][1] == starter_profiles[1]
        assert (
            heard[0][1].personality,
            heard[0][1].emotion,
            heard[0][1].intensity,
        ) == ('Warm', 'angry', 'Strong')
        window.new_project()
        assert window.speed.isEnabled()
        assert not window.voice_mode.currentData()
        assert window.direction_editor.directions() == starter_profiles
        project = window.store.list()[0]
        window.project_opened(window.store.open(project.id, window.session.path))
        assert window.draft() == draft
        assert not window.speed.isEnabled()
        window.language_choice.setCurrentIndex(1)
        assert personality.accessibleName() == 'Người nói 1 · Tính cách'
        cursor = window.script.textCursor()
        cursor.setPosition(len('Rosy: '))
        window.script.setTextCursor(cursor)
        window.cues.setCurrentIndex(window.cues.findData('calm'))
        window.insert_cue()
        assert window.script.toPlainText().startswith('Rosy: [calm]')
    finally:
        close_window(window, app)


@pytest.mark.parametrize('language', ['en', 'vi'])
def test_character_panel_slides_without_covering_the_editor(app, language, monkeypatch):
    from PySide6.QtCore import QAbstractAnimation, Qt
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QScrollArea

    from kokoro_studio.ui import desktop

    original_font = app.font()
    font_id = -1
    if os.name == 'nt' and app.platformName() == 'offscreen':
        # The Windows offscreen backend can start without any system fonts.
        font_file = Path(os.environ['SystemRoot']) / 'Fonts' / 'segoeui.ttf'
        font_id = QFontDatabase.addApplicationFont(str(font_file))
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            app.setFont(QFont(families[0]))
    window = desktop.Window()
    monkeypatch.setattr(window, 'confirm', lambda *_: True)
    window.resize(window.minimumWidth(), window.minimumHeight())
    window.language_choice.setCurrentIndex(int(language == 'vi'))
    window.show()
    window.activateWindow()
    QTest.qWait(25)
    panel = window.character_panel
    slide = window.character_slide
    selector = window.direction_editor.selector
    scroll = panel.findChild(QScrollArea)

    def settle():
        if slide.state() == QAbstractAnimation.State.Running:
            slide.setCurrentTime(slide.duration())
        app.processEvents()

    def assert_no_overlap(width=None):
        window.editor_page.layout().activate()
        center = window.script_workspace.geometry()
        dock = panel.geometry()
        if panel.isVisible():
            assert center.right() < dock.left()
            assert window.editor_page.rect().contains(dock)
        assert window.script.height() >= window.script.minimumHeight()
        assert window.width() == (width or window.minimumWidth())

    try:
        initial_width = window.script.width()
        draft = window.draft()
        assert not panel.isVisible()
        window.character_toggle.setFocus()
        QTest.keyClick(window.character_toggle, Qt.Key.Key_Space)
        if slide.state() == QAbstractAnimation.State.Running:
            slide.setCurrentTime(slide.duration() // 2)
            assert 0 < panel.width() < desktop.CHARACTER_PANEL_WIDTH
            assert_no_overlap()
        settle()
        assert panel.width() == desktop.CHARACTER_PANEL_WIDTH
        assert window.script.width() < initial_width
        assert window.draft() == draft
        assert_no_overlap()

        window.voice_mode.setCurrentIndex(1)
        selector.setCurrentIndex(3)
        window.roles[3][0].setText('Jamie ' * 30)
        selector.setFocus()
        app.processEvents()
        assert selector.currentText().startswith('Jamie')
        assert window.direction_editor.rows[3][1].isVisible()
        assert not window.direction_editor.rows[0][1].isVisible()
        assert not window.roles[3][1].isVisible()
        assert scroll.horizontalScrollBar().maximum() == 0
        scroll.ensureWidgetVisible(window.balance_speakers)
        app.processEvents()
        balance_center = window.balance_speakers.mapTo(
            scroll.viewport(), window.balance_speakers.rect().center()
        )
        assert scroll.viewport().rect().contains(balance_center)
        assert_no_overlap()
        edited = window.draft()

        QTest.keyClick(selector, Qt.Key.Key_Escape)
        assert not window.character_toggle.isChecked()
        assert window.character_toggle.hasFocus()
        if slide.state() == QAbstractAnimation.State.Running:
            slide.setCurrentTime(slide.duration() // 3)
            assert_no_overlap()
        window.resize(1060, 720)
        app.processEvents()
        assert_no_overlap(1060)
        window.resize(window.minimumWidth(), window.minimumHeight())
        window.character_toggle.click()
        settle()
        assert panel.width() == desktop.CHARACTER_PANEL_WIDTH
        assert_no_overlap()
        window.character_close.click()
        window.show_page('Projects')
        window.show_page('Studio')
        settle()
        assert not panel.isVisible()
        assert not window.character_toggle.isChecked()
        assert window.script.width() == initial_width
        assert window.draft() == edited
    finally:
        close_window(window, app)
        if font_id >= 0:
            app.setFont(original_font)
            QFontDatabase.removeApplicationFont(font_id)


def test_voice_page_reports_download_and_removal(app, monkeypatch):
    from threading import Event

    from kokoro_studio.ui import desktop

    local = {'af_heart'}
    finish_download = Event()
    finish_removal = Event()
    seen = []

    def download(code, *, cache_only):
        assert not cache_only
        assert finish_download.wait(5)
        seen.append(('download', code))
        local.add(code)

    def remove(code):
        assert finish_removal.wait(5)
        seen.append(('remove', code))
        local.remove(code)

    monkeypatch.setattr(desktop, 'available_voices', local.copy)
    monkeypatch.setattr(desktop, 'download_voice', download)
    monkeypatch.setattr(desktop, 'remove_voice', remove)
    monkeypatch.setattr(desktop, 'supported', lambda: True)
    window = desktop.Window()
    window.show()

    def wait():
        end = monotonic() + 5
        while window.thread is not None and monotonic() < end:
            app.processEvents()
            sleep(0.02)
        assert window.thread is None

    try:
        project = window.store.save(window.draft())
        assert window.voice_list.topLevelItemCount() == 11
        window.nav_buttons['Voices'].click()
        wait()
        heart = window.voice_rows['af_heart']
        george = window.voice_rows['bm_george']
        assert heart.text(1) == 'Downloaded'
        assert george.text(1) == 'Available to download'
        window.voice_list.setCurrentItem(george)
        window.cache_only.setChecked(True)
        assert window.voice_offline_hint.isVisible()
        assert not window.download_voice_button.isEnabled()
        window.cache_only.setChecked(False)
        window.download_voice_button.click()
        assert 'Downloading UK male · George' in window.status.text()
        assert window.progress.isVisible()
        assert not window.voice_list.isEnabled()
        finish_download.set()
        wait()
        assert george.text(1) == 'Downloaded'
        assert window.status.text() == 'UK male · George is ready to use.'
        assert window.voice_list.currentItem() is george
        assert window.remove_voice_button.isEnabled()
        monkeypatch.setattr(window, 'confirm', lambda *_: False)
        window.remove_voice_button.click()
        assert window.thread is None
        assert george.text(1) == 'Downloaded'
        monkeypatch.setattr(window, 'confirm', lambda *_: True)
        window.language_choice.setCurrentIndex(1)
        window.remove_voice_button.click()
        assert 'Đang xóa bản tải về' in window.status.text()
        finish_removal.set()
        wait()
        assert george.text(1) == 'Có thể tải'
        assert heart.text(1) == 'Đã tải'
        assert 'Đã xóa bản tải về' in window.status.text()
        assert window.store.list() == [project]
        assert seen == [('download', 'bm_george'), ('remove', 'bm_george')]
        window.voice_tabs.setCurrentIndex(1)
        assert window.voice_tabs.tabText(0) == 'Giọng thường'
        library = window.expressive_voice_library
        assert [library.item(i).text() for i in range(library.count())] == [
            'Aiden',
            'Ryan',
            'Vivian',
            'Serena',
        ]
        assert window.expressive_voice_status.text() == (
            'Chọn tệp ZIP bộ chạy và mô hình trong Cài đặt.'
        )
        window.expressive_setup_button.click()
        assert window.pages.currentWidget() is window.settings_page
        window.settings.setValue('expressive/archive', 'runtime.zip')
        window.settings.setValue('expressive/model', 'voice.gguf')
        window.show_page('Voices')
        assert 'Đã chọn hai tệp' in window.expressive_voice_status.text()
        window.show_page('Studio')
        window.roles[0][0].setText('Alex')
        window.voice_mode.setCurrentIndex(1)
        assert window.direction_editor.selector.itemText(0) == 'Alex'
        assert window.draft().expressive
        window.voice_mode.setCurrentIndex(0)
        assert window.direction_editor.selector.itemText(0) == 'Alex'
        assert not window.draft().expressive
    finally:
        finish_download.set()
        finish_removal.set()
        wait()
        close_window(window, app)


def test_project_list_keeps_other_rows_during_refresh_and_delete(
    app, tmp_path, monkeypatch
):
    from kokoro_studio.runtime.projects import Draft
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    window = desktop.Window()
    try:
        draft = Draft('First', 'Hello.', [['Alex', 'US female · Heart']], 1, 0, [0])
        first = window.store.save(draft)
        second = window.store.save(replace(draft, title='Second'))
        window.show_page('Projects')
        tree = window.project_list
        second_item, first_item = tree.topLevelItem(0), tree.topLevelItem(1)
        tree.setCurrentItem(first_item)

        window.show_page('Studio')
        window.show_page('Projects')
        assert tree.topLevelItem(1) is first_item
        assert window.selection() == first

        first = window.store.save(replace(draft, title='Renamed'), first)
        window.list_projects()
        assert tree.topLevelItem(0) is first_item
        assert tree.topLevelItem(1) is second_item
        assert first_item.text(0) == 'Renamed'
        assert window.selection() == first

        window.store.delete(first)
        window.project_deleted(first)
        assert tree.topLevelItemCount() == 1
        assert tree.topLevelItem(0) is second_item
        assert window.selection() is None
        assert window.store.list() == [second]
    finally:
        close_window(window, app)


@pytest.mark.integration
def test_real_expressive_project_playback_and_export(app, tmp_path, monkeypatch):
    from imageio_ffmpeg import get_ffmpeg_exe
    from PySide6.QtCore import Slot

    from kokoro_studio.runtime.expressive import supported
    from kokoro_studio.runtime.session import AudioSession
    from kokoro_studio.ui import desktop

    archive = os.getenv('DLS_EXPRESSIVE_RUNTIME_ZIP')
    model = os.getenv('DLS_EXPRESSIVE_MODEL')
    if not archive or not model:
        pytest.skip('Supply the approved local speech.cpp archive and model.')
    assert supported()

    class VerificationWindow(desktop.Window):
        task_error = ''

        @Slot(str)
        def error(self, message):
            self.task_error = message

    def wait_for(condition):
        until = monotonic() + 180
        while monotonic() < until:
            app.processEvents()
            assert not window.task_error, window.task_error
            if condition():
                return
            sleep(0.02)
        pytest.fail(window.status.text())

    monkeypatch.setattr(
        desktop, 'AudioSession', lambda: AudioSession(tmp_path / 'audio')
    )
    monkeypatch.setattr(
        rendering, 'synthesize', lambda *_: pytest.fail('Unexpected Kokoro call')
    )
    window = VerificationWindow(expressive_only=True)
    try:
        window.settings.setValue('expressive/archive', archive)
        window.settings.setValue('expressive/model', model)
        window.voice_mode.setCurrentIndex(1)
        window.project_name.setText('Local expressive QA')
        for (role, _, _), name in zip(
            window.roles, ('Alex', 'Riley', 'Kim', 'Jamie'), strict=True
        ):
            role.setText(name)
        _, personality, emotion, intensity = window.direction_editor.rows[3]
        personality.setCurrentIndex(personality.findData('Reserved'))
        emotion.setCurrentIndex(emotion.findData('happy'))
        intensity.setCurrentIndex(intensity.findData('Subtle'))
        window.script.setPlainText(
            'Alex: [angry=strong] Where is the map?\n'
            'Riley: [pause=0.5] We should ask for directions.\n'
            'Kim: I see the station.\n'
            'Jamie: We made it!'
        )
        draft = window.draft()
        assert draft.directions[3] == Direction('serena', 'Reserved', 'happy', 'Subtle')
        window.generate.click()
        wait_for(lambda: window.thread is None and window.wav)
        assert window.project is not None
        reopened = window.store.open(window.project.id, window.session.path)
        assert reopened[1] == draft
        window.project_opened(reopened)
        wait_for(window.player.isSeekable)
        window.player.setPosition(window.player.duration() // 2)
        wait_for(lambda: window.player.position() > 0)
        for mp3, suffix in ((False, 'wav'), (True, 'mp3')):
            target = tmp_path / f'Export thử.{suffix}'
            window.export_audio(target, mp3=mp3)
            wait_for(lambda: window.thread is None)
            assert target.stat().st_size > 0
            subprocess.run(
                [
                    get_ffmpeg_exe(),
                    '-v',
                    'error',
                    '-nostdin',
                    '-i',
                    str(target),
                    '-f',
                    'null',
                    '-',
                ],
                check=True,
                timeout=30,
            )
    finally:
        close_window(window, app)
    assert not window.session.path.exists()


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
