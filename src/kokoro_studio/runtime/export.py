"""Convert session audio and publish user-selected exports."""

import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from .paths import system_tool_environment

_MP3_LOCK = threading.Lock()
_MP3_TIMEOUT_SECONDS = 600


def _find_ffmpeg() -> str | None:
    system_ffmpeg = shutil.which('ffmpeg')
    if system_ffmpeg:
        return system_ffmpeg
    if sys.platform == 'darwin' and getattr(sys, 'frozen', False):
        # Finder's application PATH can omit the native Homebrew prefix.
        return shutil.which('/opt/homebrew/bin/ffmpeg')
    try:
        import imageio_ffmpeg
    except ImportError:
        return None
    try:
        return imageio_ffmpeg.get_ffmpeg_exe()
    except RuntimeError:
        return None


def export_mp3(wav_path: str | Path) -> str:
    wav = Path(wav_path)
    if not wav.is_file():
        raise FileNotFoundError(f'The source WAV could not be found at {wav}.')
    mp3 = wav.with_suffix('.mp3')
    with _MP3_LOCK:
        if mp3.is_file():
            return str(mp3)
        ffmpeg = _find_ffmpeg()
        if ffmpeg is None:
            raise RuntimeError(
                'FFmpeg was not found. Install FFmpeg to save MP3 files.'
            )
        partial = wav.with_name(f'.{wav.stem}.partial.mp3')
        try:
            subprocess.run(
                [
                    ffmpeg,
                    '-hide_banner',
                    '-loglevel',
                    'error',
                    '-nostdin',
                    '-y',
                    '-protocol_whitelist',
                    'file',
                    '-f',
                    'wav',
                    '-i',
                    str(wav),
                    '-codec:a',
                    'libmp3lame',
                    '-b:a',
                    '192k',
                    str(partial),
                ],
                check=True,
                capture_output=True,
                text=True,
                errors='replace',
                timeout=_MP3_TIMEOUT_SECONDS,
                env=system_tool_environment(),
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
            )
            partial.replace(mp3)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError('MP3 conversion timed out.') from exc
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or '').strip() or str(exc)
            raise RuntimeError(f'FFmpeg could not encode MP3 audio. {detail}') from exc
        except OSError as exc:
            raise RuntimeError(f'The MP3 file could not be saved. {exc}') from exc
        finally:
            partial.unlink(missing_ok=True)
        return str(mp3)


def save_export(
    source: str | Path, target: str | Path, *, replace_existing: bool = True
) -> None:
    """Publish a complete export, preserving an existing target if requested."""
    target = Path(target)
    with tempfile.NamedTemporaryFile(
        dir=target.parent, suffix='.part', delete=False
    ) as temp:
        partial = Path(temp.name)
    try:
        shutil.copyfile(source, partial)
        if replace_existing:
            partial.replace(target)
        elif os.name == 'nt':
            # Windows rename fails if another process has already created the target.
            partial.rename(target)
        else:
            os.link(partial, target)
    except FileExistsError as exc:
        raise FileExistsError(
            f'The file {target} already exists. Choose a different filename.'
        ) from exc
    finally:
        partial.unlink(missing_ok=True)
