"""Kokoro model initialization and per-turn voice synthesis."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import uuid
from functools import lru_cache
import importlib.metadata

import numpy as np

# Official Kokoro English voice IDs (Kokoro v1.0 family).
VOICES = {
    'Nữ Mỹ · Heart': 'af_heart',
    'Nữ Mỹ · Bella': 'af_bella',
    'Nữ Mỹ · Nicole': 'af_nicole',
    'Nữ Mỹ · Sarah': 'af_sarah',
    'Nữ Mỹ · Sky': 'af_sky',
    'Nam Mỹ · Michael': 'am_michael',
    'Nam Mỹ · Adam': 'am_adam',
    'Nữ Anh · Emma': 'bf_emma',
    'Nữ Anh · Isabella': 'bf_isabella',
    'Nam Anh · George': 'bm_george',
    'Nam Anh · Lewis': 'bm_lewis',
}


_CACHE_NAME = 'espeakng-cache'
_MANIFEST_NAME = 'manifest.json'
_REQUIRED_DATA = ('phontab', 'phondata', 'phonindex', 'en_dict')


def _is_writable_ascii_directory(path: Path) -> bool:
    try:
        if not str(path).isascii():
            return False
        path.mkdir(parents=True, exist_ok=True)
        resolved = path.resolve()
        if not str(resolved).isascii():
            return False
        probe = resolved / f'.write-test-{uuid.uuid4().hex}'
        with probe.open('xb'):
            pass
        probe.unlink()
        return True
    except OSError:
        return False


def _cache_root() -> Path:
    configured = os.environ.get('KOKORO_ESPEAK_DATA_DIR')
    if configured:
        root = Path(configured).expanduser()
        if not _is_writable_ascii_directory(root):
            raise RuntimeError(
                'KOKORO_ESPEAK_DATA_DIR must be an ASCII path to a writable directory.'
            )
        return root.resolve()

    candidates = []
    local_app_data = os.environ.get('LOCALAPPDATA')
    program_data = os.environ.get('PROGRAMDATA')
    if local_app_data:
        candidates.append(Path(local_app_data) / 'KokoroListeningStudio')
    if program_data:
        candidates.append(Path(program_data) / 'KokoroListeningStudio')
    candidates.append(Path(tempfile.gettempdir()) / 'KokoroListeningStudio')

    for candidate in candidates:
        if _is_writable_ascii_directory(candidate):
            return candidate.resolve()
    raise RuntimeError(
        'Could not find a writable ASCII directory for the eSpeak NG cache. '
        'Set KOKORO_ESPEAK_DATA_DIR to an ASCII path you can write to.'
    )


def _file_records(data_dir: Path) -> list[dict[str, object]]:
    records = []
    for path in sorted(p for p in data_dir.rglob('*') if p.is_file()):
        digest = hashlib.sha256()
        size = 0
        with path.open('rb') as file:
            for block in iter(lambda: file.read(1024 * 1024), b''):
                size += len(block)
                digest.update(block)
        records.append({
            'path': path.relative_to(data_dir).as_posix(),
            'size': size,
            'sha256': digest.hexdigest(),
        })
    return records


def _is_valid_generation(generation: Path, loader_version: str) -> bool:
    try:
        manifest = json.loads((generation / _MANIFEST_NAME).read_text(encoding='utf-8'))
        if manifest.get('loader_version') != loader_version:
            return False

        data_dir = generation / 'espeak-ng-data'
        records = manifest['files']
        record_paths = {record['path'] for record in records}
        required = set(_REQUIRED_DATA)
        if not required.issubset(record_paths):
            return False
        if not (data_dir / 'lang').is_dir() or not (data_dir / 'voices').is_dir():
            return False

        actual_paths = {
            path.relative_to(data_dir).as_posix()
            for path in data_dir.rglob('*')
            if path.is_file()
        }
        if actual_paths != record_paths:
            return False
        for record in records:
            relative = Path(record['path'])
            if relative.is_absolute() or '..' in relative.parts:
                return False
            path = data_dir / relative
            if path.stat().st_size != record['size']:
                return False
            digest = hashlib.sha256()
            with path.open('rb') as file:
                for block in iter(lambda: file.read(1024 * 1024), b''):
                    digest.update(block)
            if digest.hexdigest() != record['sha256']:
                return False
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def _ensure_espeak_data() -> Path:
    import espeakng_loader

    loader_version = importlib.metadata.version('espeakng-loader')
    source = Path(espeakng_loader.get_data_path())
    version_dir = _cache_root() / _CACHE_NAME / loader_version
    if not _is_writable_ascii_directory(version_dir):
        raise RuntimeError(f'eSpeak NG cache directory is not writable: {version_dir}')

    for existing in sorted(version_dir.glob('cache-*')):
        if _is_valid_generation(existing, loader_version):
            return existing / 'espeak-ng-data'

    stage = version_dir / f'.staging-{uuid.uuid4().hex}'
    try:
        stage.mkdir()
        data_dir = stage / 'espeak-ng-data'
        shutil.copytree(source, data_dir)
        records = _file_records(data_dir)
        if not set(_REQUIRED_DATA).issubset({record['path'] for record in records}):
            raise RuntimeError(f'eSpeak NG source data is incomplete: {source}')
        manifest = {
            'loader_version': loader_version,
            'files': records,
        }
        (stage / _MANIFEST_NAME).write_text(
            json.dumps(manifest, separators=(',', ':'), sort_keys=True),
            encoding='utf-8',
        )
        if not _is_valid_generation(stage, loader_version):
            raise RuntimeError('Staged eSpeak NG cache failed integrity validation.')
        if not str(data_dir).isascii():
            raise RuntimeError(f'eSpeak NG cache path must be ASCII: {data_dir}')

        cache = version_dir / f'cache-{uuid.uuid4().hex}'
        stage.rename(cache)
        return cache / 'espeak-ng-data'
    finally:
        if stage.exists():
            shutil.rmtree(stage)


@lru_cache(maxsize=2)
def get_pipeline(lang_code: str):
    try:
        from misaki import espeak
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
        data_path = _ensure_espeak_data()
        EspeakWrapper.set_data_path(str(data_path))
        from kokoro import KPipeline
    except ImportError as exc:
        raise RuntimeError('Thiếu Kokoro/Misaki. Hãy cài dependencies theo README.md.') from exc
    return KPipeline(lang_code=lang_code)


def synthesize(text: str, voice: str, speed: float) -> np.ndarray:
    if not text.strip():
        raise ValueError('Lời thoại rỗng.')
    if not 0.7 <= speed <= 1.2:
        raise ValueError('Tốc độ phải từ 0.7 đến 1.2.')
    if voice not in VOICES.values():
        raise ValueError(f'Giọng không hỗ trợ: {voice}')
    lang_code = 'b' if voice.startswith(('bf_', 'bm_')) else 'a'
    pipeline = get_pipeline(lang_code)
    chunks = []
    for _, _, audio in pipeline(text, voice=voice, speed=speed):
        if audio is None:
            continue
        if hasattr(audio, 'detach'):
            audio = audio.detach().cpu().numpy()
        arr = np.asarray(audio, dtype=np.float32).reshape(-1)
        if arr.size:
            chunks.append(arr)
    if not chunks:
        raise RuntimeError('Kokoro không trả về âm thanh. Kiểm tra mô hình và nội dung.')
    return np.concatenate(chunks)
