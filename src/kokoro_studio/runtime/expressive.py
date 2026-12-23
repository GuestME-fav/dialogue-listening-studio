"""Opt-in offline speech.cpp adapter for pinned local assets."""

import base64
import ctypes
import hashlib
import json
import os
import platform
import subprocess
import sys
import zipfile
from collections.abc import Callable, Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from queue import Empty, SimpleQueue
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic
from typing import BinaryIO

import numpy as np

from kokoro_studio.core.audio import SAMPLE_RATE
from kokoro_studio.core.cancellation import GenerationControl
from kokoro_studio.core.direction import Direction
from kokoro_studio.core.pace import steady_pace

from .paths import system_tool_environment

RUNTIME_SHA256 = 'cf375bfb105aa46ec982c041cd03826d7ff8aff98e31d2cc5cb103bafa3f30c2'
MACOS_RUNTIME_SHA256 = (
    '51a42cc2b0ad5e084de9f82d9d382af9b777bfeb4f7f058c7fcbc1607940be3a'
)
LINUX_RUNTIME_SHA256 = (
    '656efca32843612ef119de566b90fbe0599b9d451b647144cdb102903b2ac7e9'
)
MODEL_SHA256 = 'd643b25ffa11e7c9687aae50d21b5a47076c4f5642c5e6b957f101a98024cc74'


def supported() -> bool:
    machine = platform.machine().lower()
    if sys.platform == 'win32':
        return machine in {'amd64', 'x86_64'}
    if sys.platform == 'linux' and machine in {'amd64', 'x86_64'}:
        try:
            cpu = Path('/proc/cpuinfo').read_text(encoding='ascii')
        except OSError:
            return False
        flags = next(
            (
                line.split(':', 1)[1].split()
                for line in cpu.splitlines()
                if line.partition(':')[0].strip() == 'flags'
            ),
            (),
        )
        return {'avx2', 'fma', 'f16c'}.issubset(flags)
    if sys.platform != 'darwin' or machine != 'arm64':
        return False
    major = platform.mac_ver()[0].split('.', 1)[0]
    return major.isdigit() and int(major) >= 15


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
        if macos or sys.platform == 'linux':
            # The upstream Unix CLI is a standalone executable.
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
    def __init__(self, process: subprocess.Popen, control: GenerationControl | None):
        self.process = process
        self.control = control
        self.requests = SimpleQueue()
        self.messages = SimpleQueue()
        # Pipe I/O can block on Windows. The generation thread must keep checking Stop.
        self.reader = Thread(target=self._read)
        self.writer = Thread(target=self._write)
        self.reader.start()
        self.writer.start()

    def _read(self) -> None:
        try:
            for line in self.process.stdout:
                self.messages.put(line)
        except OSError:
            pass
        finally:
            self.messages.put(None)

    def _write(self) -> None:
        try:
            while message := self.requests.get():
                self.process.stdin.write(message)
                self.process.stdin.flush()
        except OSError:
            self.messages.put(None)

    def close(self) -> None:
        self.requests.put(None)
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait()
        self.writer.join()
        self.reader.join()

    def _receive(self, deadline: float, *, error: str, timeout: str) -> dict:
        while True:
            if self.control is not None:
                self.control.check()
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise RuntimeError(timeout)
            try:
                line = self.messages.get(timeout=min(0.2, remaining))
            except Empty:
                continue
            if line is not None:
                try:
                    message = json.loads(line)
                except ValueError:
                    raise RuntimeError(error) from None
                if isinstance(message, dict):
                    return message
            raise RuntimeError(error)

    def wait_ready(self) -> None:
        error = 'The local expressive engine could not load the model.'
        message = self._receive(
            monotonic() + 300,
            error=error,
            timeout='The local expressive engine timed out while loading the model.',
        )
        model = message.get('model')
        if (
            message.get('type') != 'ready'
            or message.get('protocol') != 4
            or not isinstance(model, dict)
            or model.get('sample_rate') != SAMPLE_RATE
        ):
            raise RuntimeError(error)

    def __call__(self, text: str, direction: Direction) -> np.ndarray:
        if self.control is not None:
            self.control.check()
        request = {
            'type': 'synthesize',
            'id': 'line',
            'text': ' '.join(text.splitlines()),
            'voice': direction.voice,
            'language': 'en',
            'seed': 17,
            'instructions': direction.instructions(),
        }
        self.requests.put((json.dumps(request) + '\n').encode('utf-8'))
        deadline = monotonic() + 300
        frames = bytearray()
        sequence = 0
        error = 'The local expressive engine could not finish a line.'
        invalid_audio = 'The local expressive engine returned unsupported audio.'
        while True:
            message = self._receive(
                deadline,
                error=error,
                timeout='The local expressive engine timed out on a line.',
            )
            if message.get('id') != 'line':
                raise RuntimeError(error)
            match message.get('type'):
                case 'chunk':
                    if message.get('seq') != sequence:
                        raise RuntimeError(invalid_audio)
                    try:
                        chunk = base64.b64decode(message['pcm'], validate=True)
                    except (KeyError, TypeError, ValueError):
                        raise RuntimeError(invalid_audio) from None
                    if len(chunk) % 2:
                        raise RuntimeError(invalid_audio)
                    frames.extend(chunk)
                    sequence += 1
                case 'progress':
                    continue
                case 'end' if message.get('stop') == 'complete':
                    if not frames or message.get('samples') != len(frames) // 2:
                        raise RuntimeError(invalid_audio)
                    break
                case _:
                    raise RuntimeError(error)
        samples = np.frombuffer(frames, dtype='<i2').astype(np.float32) / 32768
        return steady_pace(samples, text, self.control)


@contextmanager
def _speech_worker(
    command: list[str], control: GenerationControl | None
) -> Iterator[SpeechCpp]:
    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={**system_tool_environment(), 'SPEECH_NO_UPDATE_CHECK': '1'},
            cwd=Path(command[0]).parent,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )
    except OSError:
        raise RuntimeError(
            'The local expressive engine could not load the model.'
        ) from None
    with process:
        worker = SpeechCpp(process, control)
        try:
            worker.wait_ready()
            yield worker
        finally:
            worker.close()


@contextmanager
def expressive_engine(
    archive: str, model: str, *, control: GenerationControl | None = None
) -> Iterator[Callable[[str, Direction], np.ndarray]]:
    """Verify local assets and prepare a private runtime for one generation."""
    if not supported():
        raise ValueError(
            'Expressive speech requires Windows x64, macOS 15 on Apple silicon, or Linux x86-64 with AVX2, FMA and F16C.'
        )
    macos = sys.platform == 'darwin'
    runtime_sha256 = {
        'darwin': MACOS_RUNTIME_SHA256,
        'linux': LINUX_RUNTIME_SHA256,
        'win32': RUNTIME_SHA256,
    }[sys.platform]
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
            command = [
                str(executable),
                'worker',
                str(model_path),
                '--device',
                'cpu',
                '--threads',
                str(min(4, os.cpu_count() or 1)),
                '--no-warmup',
            ]
            worker = None
            with ExitStack() as cleanup:

                def synthesize(text: str, direction: Direction) -> np.ndarray:
                    nonlocal worker
                    if worker is None:
                        worker = cleanup.enter_context(_speech_worker(command, control))
                    return worker(text, direction)

                yield synthesize
