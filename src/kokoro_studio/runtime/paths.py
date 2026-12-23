"""Default paths for user data and native runtime files."""

import os
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

_APP_DIR = 'KokoroListeningStudio'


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
                yield Path(base) / _APP_DIR
    elif sys.platform == 'darwin':
        yield Path.home() / 'Library' / 'Caches' / _APP_DIR
    else:
        yield (
            Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / _APP_DIR
        )
    yield Path(tempfile.gettempdir()) / _APP_DIR


def desktop_log_dir() -> Path:
    if sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
        return base / _APP_DIR / 'logs'
    if sys.platform == 'darwin':
        return Path.home() / 'Library' / 'Logs' / _APP_DIR
    base = Path(os.environ.get('XDG_STATE_HOME') or Path.home() / '.local' / 'state')
    return base / _APP_DIR / 'logs'


def voice_cache_path() -> Path:
    if override := os.environ.get('KOKORO_VOICE_CACHE_PATH'):
        return Path(override).expanduser()
    if sys.platform == 'win32':
        return desktop_log_dir().parent / 'kokoro-voices.sqlite3'
    return next(espeak_cache_candidates()) / 'kokoro-voices.sqlite3'
