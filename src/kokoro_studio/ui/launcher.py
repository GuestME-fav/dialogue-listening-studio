"""Initialize console streams and logging before importing the Qt frontend."""

import logging
import multiprocessing
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from kokoro_studio.runtime.paths import desktop_log_dir


def configure_logging(log_dir: Path | None = None) -> None:
    if log_dir is None:
        log_dir = desktop_log_dir()
    stream_path = log_dir / 'runtime.log'
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            log_dir / 'studio.log', maxBytes=1_000_000, backupCount=2, encoding='utf-8'
        )
    except OSError:
        handler = None
        stream_path = os.devnull
    if sys.stdout is None or sys.stderr is None:
        try:
            stream = open(stream_path, 'a', buffering=1, encoding='utf-8')
        except OSError:
            stream = open(os.devnull, 'w', encoding='utf-8')
        if sys.stdout is None:
            sys.stdout = stream
        if sys.stderr is None:
            sys.stderr = stream
    handlers = [handler] if handler is not None else [logging.StreamHandler()]
    logging.basicConfig(
        handlers=handlers,
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(name)s %(message)s',
    )


def main() -> int:
    multiprocessing.freeze_support()
    if getattr(sys, 'frozen', False):
        # The packaged app uses the platform's native WAV playback backend.
        backend = {'win32': 'windows', 'darwin': 'darwin'}.get(sys.platform)
        if backend is not None:
            os.environ['QT_MEDIA_BACKEND'] = backend
    try:
        if sys.platform in {'darwin', 'linux', 'win32'} and sys.argv[1:2] == [
            '--verify-bundle'
        ]:
            if len(sys.argv) != 3:
                raise ValueError('Use --verify-bundle with a new output directory.')
            output = Path(sys.argv[2]).resolve()
            output.mkdir(mode=0o700)
            configure_logging(output / 'logs')
            from .bundle_check import verify_bundle

            verify_bundle(output)
            return 0
        configure_logging()
        from .desktop import run

        return run()
    except Exception:
        logging.exception('Desktop startup failed')
        return 1
