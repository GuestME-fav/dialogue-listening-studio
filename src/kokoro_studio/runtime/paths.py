"""Default paths for user data and native runtime files."""

import os
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

_APP_DIR = 'DialogueListeningStudio'
_LEGACY_APP_DIR = 'KokoroListeningStudio'


def _app_data_directory(base: Path) -> Path:
    current = base / _APP_DIR
    previous = base / _LEGACY_APP_DIR
    # Existing projects keep their original directory until it is migrated.
    if previous.is_dir() and (not current.is_dir() or not current.samefile(previous)):
        return previous
    return current


def system_tool_environment() -> dict[str, str]:
    """Use the host library search path for external Linux programs."""
    environment = dict(os.environ)
    if sys.platform == 'linux' and getattr(sys, 'frozen', False):
        if original := environment.pop('LD_LIBRARY_PATH_ORIG', None):
            environment['LD_LIBRARY_PATH'] = original
        else:
            environment.pop('LD_LIBRARY_PATH', None)
    return environment


def espeak_cache_candidates() -> Iterator[Path]:
    if sys.platform == 'win32':
        for variable in ('LOCALAPPDATA', 'PROGRAMDATA'):
            if base := os.environ.get(variable):
                yield _app_data_directory(Path(base))
    elif sys.platform == 'darwin':
        yield _app_data_directory(Path.home() / 'Library' / 'Caches')
    else:
        yield _app_data_directory(
            Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache')
        )
    yield _app_data_directory(Path(tempfile.gettempdir()))


def desktop_log_dir() -> Path:
    if sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
        return _app_data_directory(base) / 'logs'
    if sys.platform == 'darwin':
        return _app_data_directory(Path.home() / 'Library' / 'Logs')
    base = Path(os.environ.get('XDG_STATE_HOME') or Path.home() / '.local' / 'state')
    return _app_data_directory(base) / 'logs'


def voice_cache_path() -> Path:
    if override := os.environ.get('KOKORO_VOICE_CACHE_PATH'):
        return Path(override).expanduser()
    if sys.platform == 'win32':
        return desktop_log_dir().parent / 'kokoro-voices.sqlite3'
    return next(espeak_cache_candidates()) / 'kokoro-voices.sqlite3'
