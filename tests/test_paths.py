from types import SimpleNamespace

from kokoro_studio.runtime import paths


def test_new_windows_data_uses_the_dialogue_listening_studio_name(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(paths, 'sys', SimpleNamespace(platform='win32'))
    monkeypatch.setenv('LOCALAPPDATA', str(tmp_path))

    assert paths.desktop_log_dir() == tmp_path / 'DialogueListeningStudio' / 'logs'


def test_existing_windows_data_keeps_the_previous_location(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, 'sys', SimpleNamespace(platform='win32'))
    monkeypatch.setenv('LOCALAPPDATA', str(tmp_path))
    previous = tmp_path / 'KokoroListeningStudio'
    previous.mkdir()
    (previous / 'projects.sqlite3').touch()
    (tmp_path / 'DialogueListeningStudio').mkdir()

    assert paths.desktop_log_dir() == previous / 'logs'
