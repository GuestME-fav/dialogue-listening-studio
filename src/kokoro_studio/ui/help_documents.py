"""Load the Desktop help documents from local source and installed files."""

from importlib.metadata import PackageNotFoundError, files
from pathlib import Path

from kokoro_studio.branding import LOGO_PATH

_WHEEL_HELP = 'share/dialogue-listening-studio/help'


def read_help_document(name: str) -> str | None:
    for root in (
        LOGO_PATH.parent / 'help',
        Path(__file__).resolve().parents[3],
        LOGO_PATH.parents[2] / _WHEEL_HELP,
    ):
        text = _read(root / name)
        if text is not None:
            return text

    # The wheel RECORD locates the data files in both regular and user installs.
    try:
        installed = files('kokoro-listening-studio') or ()
    except PackageNotFoundError:
        return None
    suffix = f'/{_WHEEL_HELP}/{name}'
    for entry in installed:
        if ('/' + entry.as_posix()).endswith(suffix):
            return _read(Path(entry.locate()))
    return None


def _read(path: Path) -> str | None:
    try:
        return path.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError):
        return None
