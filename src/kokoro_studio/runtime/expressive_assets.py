"""Fetch and verify the shared expressive voice files on demand."""

import hashlib
import shutil
import ssl
import sys
from collections.abc import Callable
from dataclasses import dataclass
from http.client import HTTPException, HTTPResponse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen

from kokoro_studio.core.cancellation import GenerationControl

from .expressive import (
    LINUX_RUNTIME_SHA256,
    MACOS_RUNTIME_SHA256,
    MODEL_SHA256,
    RUNTIME_SHA256,
    _asset_digest,
    _local_asset,
)


@dataclass(frozen=True)
class Asset:
    name: str
    url: str
    size: int
    sha256: str


WINDOWS_ASSETS = (
    Asset(
        'speech-0.20.0-windows-x64-vulkan.zip',
        'https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/'
        'speech-0.20.0-windows-x64-vulkan.zip',
        21_198_547,
        RUNTIME_SHA256,
    ),
    Asset(
        'Qwen3-TTS-12Hz-1.7B-CustomVoice-Q4_K.gguf',
        'https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/'
        'resolve/a72e6c6575d67652488cdffc1c863215a9899978/'
        'Qwen3-TTS-12Hz-1.7B-CustomVoice-Q4_K.gguf',
        1_329_512_960,
        MODEL_SHA256,
    ),
)
MACOS_ASSETS = (
    Asset(
        'speech-0.20.0-macos-arm64-metal.zip',
        'https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/'
        'speech-0.20.0-macos-arm64-metal.zip',
        6_974_720,
        MACOS_RUNTIME_SHA256,
    ),
    WINDOWS_ASSETS[1],
)
LINUX_ASSETS = (
    Asset(
        'speech-0.20.0-linux-x64-cpu.zip',
        'https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.0/'
        'speech-0.20.0-linux-x64-cpu.zip',
        7_381_692,
        LINUX_RUNTIME_SHA256,
    ),
    WINDOWS_ASSETS[1],
)


def _platform_assets() -> tuple[Asset, Asset]:
    return {
        'darwin': MACOS_ASSETS,
        'linux': LINUX_ASSETS,
        'win32': WINDOWS_ASSETS,
    }[sys.platform]


def _candidate(path: str, asset: Asset) -> Path | None:
    try:
        local = _local_asset(path, Path(asset.name).suffix)
        if local.stat().st_size == asset.size:
            return local
    except (OSError, ValueError):
        pass
    return None


def voice_files(cache: Path, configured: tuple[str, str]) -> tuple[str, ...]:
    """Find selected or managed files. Generation verifies their digests."""
    matches = (
        _candidate(path, asset) or _candidate(str(cache / asset.name), asset)
        for path, asset in zip(configured, _platform_assets(), strict=True)
    )
    return tuple(str(path) if path is not None else '' for path in matches)


def _open_download(url: str) -> HTTPResponse:
    import truststore

    context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    return urlopen(url, timeout=15, context=context)


def download_voice_files(
    cache: Path,
    configured: tuple[str, str],
    control: GenerationControl,
    progress: Callable[[int, int], None],
) -> tuple[str, ...]:
    """Verify existing files and atomically publish verified downloads."""
    cache.mkdir(parents=True, exist_ok=True)
    ready = {}
    pending = []
    catalog = _platform_assets()
    for path, asset in zip(configured, catalog, strict=True):
        for file in (path, str(cache / asset.name)):
            control.check()
            match = _candidate(file, asset)
            if match is not None:
                with match.open('rb') as data:
                    if _asset_digest(data, control) == asset.sha256:
                        ready[asset] = match
                        break
        else:
            pending.append(asset)

    total = sum(asset.size for asset in catalog)
    downloaded = total - sum(asset.size for asset in pending)
    if pending and shutil.disk_usage(cache).free < total - downloaded + 64 * 1024**2:
        raise RuntimeError('Free up disk space before downloading expressive voices.')
    progress(downloaded, total)

    for asset in pending:
        control.check()
        destination = cache / asset.name
        with TemporaryDirectory(prefix='download-', dir=cache) as stage:
            temporary = Path(stage) / asset.name
            digest = hashlib.sha256()
            count = 0
            try:
                with (
                    _open_download(asset.url) as response,
                    temporary.open('xb') as file,
                ):
                    while block := response.read(256 * 1024):
                        control.check()
                        count += len(block)
                        if count > asset.size:
                            break
                        digest.update(block)
                        file.write(block)
                        progress(downloaded + count, total)
            except (URLError, HTTPException, TimeoutError, ConnectionError):
                control.check()
                raise RuntimeError(
                    'The voice download was interrupted. Check your connection and try again.'
                ) from None
            control.check()
            if count != asset.size or digest.hexdigest() != asset.sha256:
                raise RuntimeError(
                    'The downloaded voice file did not pass verification. Try again.'
                )
            temporary.replace(destination)
        ready[asset] = destination
        downloaded += asset.size
    return tuple(str(ready[asset]) for asset in catalog)
