"""Opt-in offline speech.cpp adapter for pinned local assets."""

import ctypes
import hashlib
import os
import platform
import subprocess
import sys
import wave
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from typing import BinaryIO

import numpy as np

from kokoro_studio.core.audio import SAMPLE_RATE
from kokoro_studio.core.cancellation import GenerationControl
from kokoro_studio.core.direction import Direction

RUNTIME_SHA256 = 'cf375bfb105aa46ec982c041cd03826d7ff8aff98e31d2cc5cb103bafa3f30c2'
MACOS_RUNTIME_SHA256 = (
    '51a42cc2b0ad5e084de9f82d9d382af9b777bfeb4f7f058c7fcbc1607940be3a'
)
MODEL_SHA256 = 'd643b25ffa11e7c9687aae50d21b5a47076c4f5642c5e6b957f101a98024cc74'


def supported() -> bool:
    machine = platform.machine().lower()
    if sys.platform == 'win32':
        return machine in {'amd64', 'x86_64'}
    if sys.platform != 'darwin' or machine != 'arm64':
        return False
    major = platform.mac_ver()[0].split('.', 1)[0]
    # The macOS adapter stays opt-in for native QA until the smoke test passes there.
    return (
        os.getenv('DLS_EXPRESSIVE_MACOS_QA') == '1'
        and major.isdigit()
        and int(major) >= 15
    )


def _local_asset(value: str, suffix: str) -> Path:
    path = Path(value)
    if not path.is_absolute() or path.suffix.lower() != suffix:
        raise ValueError('Select the runtime ZIP and model file in Settings.')
    # Check both sides of links before opening an asset on Windows.
    if os.name == 'nt' and ctypes.windll.kernel32.GetDriveTypeW(
        str(path.anchor)
    ) not in (2, 3):
        raise ValueError('Select expressive speech assets on a local drive.')
    resolved = path.resolve(strict=False)
    if os.name == 'nt' and ctypes.windll.kernel32.GetDriveTypeW(
        str(resolved.anchor)
    ) not in (2, 3):
        raise ValueError('Select expressive speech assets on a local drive.')
    if resolved.suffix.lower() != suffix or not resolved.is_file():
        raise ValueError('Select the runtime ZIP and model file in Settings.')
    return resolved


def _extract_runtime(binary: BinaryIO, directory: Path, *, macos: bool) -> Path:
    with zipfile.ZipFile(binary) as runtime:
        if macos:
            # The standalone Mach-O CLI links only to macOS system libraries.
            executable = Path(runtime.extract('speech', directory))
            executable.chmod(0o700)
            return executable
        runtime.extractall(directory)
    return directory / 'speech.exe'


def _asset_digest(source: BinaryIO, control: GenerationControl | None) -> str:
    if control is None:
        return hashlib.file_digest(source, 'sha256').hexdigest()
    digest = hashlib.sha256()
    while chunk := source.read(1024 * 1024):
        control.check()
        digest.update(chunk)
    return digest.hexdigest()


class SpeechCpp:
    def __init__(
        self, executable: Path, model: Path, control: GenerationControl | None = None
    ):
        self.executable = executable
        self.model = model
        self.control = control

    def run(self, command: list[str], text: str) -> int:
        if self.control is not None:
            self.control.check()
        pending = (' '.join(text.splitlines()) + '\n').encode('utf-8')
        deadline = monotonic() + 300
        with subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env={**os.environ, 'SPEECH_NO_UPDATE_CHECK': '1'},
            cwd=self.executable.parent,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        ) as process:
            try:
                while True:
                    if self.control is not None:
                        self.control.check()
                    remaining = deadline - monotonic()
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(command, 300)
                    try:
                        process.communicate(
                            input=pending,
                            timeout=min(0.2, remaining) if self.control else remaining,
                        )
                        return process.returncode
                    except subprocess.TimeoutExpired:
                        # communicate() keeps ownership of the pipe after a timeout.
                        pending = None
            finally:
                if process.poll() is None:
                    process.kill()

    def __call__(self, text: str, direction: Direction) -> np.ndarray:
        directory = self.executable.parent
        output = directory / 'segment.wav'
        command = [
            str(self.executable),
            'tts',
            str(self.model),
            '-o',
            str(output),
            '--device',
            'cpu',
            '--threads',
            str(min(4, os.cpu_count() or 1)),
            '--voice',
            direction.voice,
            '--language',
            'en',
            '--seed',
            '17',
            '--instructions',
            direction.instructions(),
        ]
        # Keep the script out of process arguments and runtime logs.
        try:
            if self.run(command, text):
                raise RuntimeError(
                    'The local expressive engine could not finish a line.'
                )
            with wave.open(str(output), 'rb') as reader:
                if (
                    reader.getframerate() != SAMPLE_RATE
                    or reader.getnchannels() != 1
                    or reader.getsampwidth() != 2
                ):
                    raise RuntimeError(
                        'The local expressive engine returned unsupported audio.'
                    )
                frames = reader.readframes(reader.getnframes())
        except subprocess.TimeoutExpired:
            raise RuntimeError(
                'The local expressive engine timed out on a line.'
            ) from None
        except (OSError, EOFError, wave.Error):
            raise RuntimeError(
                'The local expressive engine could not read or write audio.'
            ) from None
        finally:
            output.unlink(missing_ok=True)
        return np.frombuffer(frames, dtype='<i2').astype(np.float32) / 32768


@contextmanager
def expressive_engine(
    archive: str, model: str, *, control: GenerationControl | None = None
) -> Iterator[SpeechCpp]:
    """Verify local assets and prepare a private runtime for one generation."""
    if not supported():
        raise ValueError('Expressive speech is currently available on Windows x64.')
    macos = sys.platform == 'darwin'
    runtime_sha256 = MACOS_RUNTIME_SHA256 if macos else RUNTIME_SHA256
    archive_path = _local_asset(archive, '.zip')
    model_path = _local_asset(model, '.gguf')
    with archive_path.open('rb') as binary, model_path.open('rb') as weights:
        if _asset_digest(binary, control) != runtime_sha256:
            raise ValueError(
                'The expressive runtime ZIP does not match the approved SHA-256.'
            )
        if _asset_digest(weights, control) != MODEL_SHA256:
            raise ValueError(
                'The expressive model does not match the approved SHA-256.'
            )
        binary.seek(0)
        with TemporaryDirectory(prefix='dls-voice-') as directory:
            executable = _extract_runtime(binary, Path(directory), macos=macos)
            if control is not None:
                control.check()
            yield SpeechCpp(executable, model_path, control)
