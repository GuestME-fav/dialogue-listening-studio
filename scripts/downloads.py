"""Cache build tool archives only after verifying their reviewed checksums."""

import hashlib
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen


def verified_download(directory: Path, name: str, url: str, sha256: str) -> Path:
    archive = directory / name
    if archive.is_file():
        with archive.open('rb') as file:
            if hashlib.file_digest(file, 'sha256').hexdigest() != sha256:
                raise ValueError(f'SHA-256 mismatch for {archive}')
        return archive

    print(f'Downloading {url}', flush=True)
    with tempfile.TemporaryDirectory(dir=directory) as temporary:
        pending = Path(temporary) / name
        with urlopen(url, timeout=120) as response, pending.open('xb') as output:
            shutil.copyfileobj(response, output)
        with pending.open('rb') as file:
            if hashlib.file_digest(file, 'sha256').hexdigest() != sha256:
                raise ValueError(f'SHA-256 mismatch for {url}')
        pending.replace(archive)
    return archive
