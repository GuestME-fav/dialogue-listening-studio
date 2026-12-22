"""Kokoro model initialization and per-turn voice synthesis."""

import hashlib
import importlib.metadata
import json
import os
import shutil
import uuid
from collections.abc import Callable
from contextvars import ContextVar
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock

import numpy as np

from kokoro_studio.core.cancellation import GenerationControl
from kokoro_studio.core.voices import VOICES

from .paths import espeak_cache_candidates, voice_cache_path
from .voice_cache import VoiceCache

_REPO_ID = 'onnx-community/Kokoro-82M-v1.0-ONNX'
_MODEL_REVISION = '1939ad2a8e416c0acfeecc08a694d14ef25f2231'
_VOCAB_REPO = 'hexgrad/Kokoro-82M'
_VOCAB_REVISION = 'f3ff3571791e39611d31c381e3a41a3af07b4987'
_WEIGHTS = 'onnx/model.onnx'
_MAX_PHONEMES = 510
_STYLE_SIZE = 256
_ASSET_SHA256 = {
    'config.json': '5abb01e2403b072bf03d04fde160443e209d7a0dad49a423be15196b9b43c17f',
    _WEIGHTS: '8fbea51ea711f2af382e88c833d9e288c6dc82ce5e98421ea61c058ce21a34cb',
    'voices/af_heart.bin': 'd583ccff3cdca2f7fae535cb998ac07e9fcb90f09737b9a41fa2734ec44a8f0b',
    'voices/af_bella.bin': 'f69d836209b78eb8c66e75e3cda491e26ea838a3674257e9d4e5703cbaf55c8b',
    'voices/af_nicole.bin': 'cd2191ab31b914ed7b318416b0e4440fdf392ddad9106a060819aa600a64f59a',
    'voices/af_sarah.bin': '4409fbc125afabacc615d94db5398d847006a737b0247d6892b7a9a0007a2f0a',
    'voices/af_sky.bin': '4435255c9744f3f31659e0d714ab7689bf65d9e77ec1cce060f083912614f0b9',
    'voices/am_michael.bin': '1d1f21dd8da39c30705cd4c75d039d265e9bc4a2a93ed09bc9e1b1225eb95ba1',
    'voices/am_adam.bin': '162b035ed91cfc48b6046982184c645f72edcdd1b82843347f605d7bf7b15716',
    'voices/bf_emma.bin': '669fe0647f9dd04fcab92f1439a40eeb4c8b4ab1f82e4996fe3d918ce4a63b73',
    'voices/bf_isabella.bin': '3754352c4aaa46d17f27654ab7518d65b62ad6163a0f55a5f4330c2da2c4e94f',
    'voices/bm_george.bin': 'c4b235a4c1f2cd3b939fed08b899ce9385638b763f7b73a59616c4fc9bd6c9bc',
    'voices/bm_lewis.bin': 'b8f671cef828c30e66fdf0b0756a76bba58f6bb3398cbbf27058642acbcedb97',
}
_HUB_ENDPOINT = 'https://huggingface.co'
_SYNTHESIS_LOCK = Lock()
_USE_CACHED_ASSETS = ContextVar('use_cached_kokoro_assets', default=False)
_ASSET_TRANSFER: ContextVar[Callable[[str, bool], None] | None] = ContextVar(
    'kokoro_asset_transfer', default=None
)
_GENERATION: ContextVar[GenerationControl | None] = ContextVar(
    'kokoro_generation', default=None
)
_CACHE_NAME = 'espeakng-cache'
_MANIFEST_NAME = 'manifest.json'
_REQUIRED_DATA = ('phontab', 'phondata', 'phonindex', 'en_dict')
_VOICE_LABELS = {code: label for label, code in VOICES.items()}
_VOICE_CHANGED = 'The voice download changed in another window. Refresh and try again.'

# Hugging Face and its native transfer client read these flags at import time.
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
os.environ['HF_HUB_DISABLE_UPDATE_CHECK'] = '1'
os.environ['HF_HUB_DISABLE_XET'] = '1'
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'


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

    for candidate in espeak_cache_candidates():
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
        records.append(
            {
                'path': path.relative_to(data_dir).as_posix(),
                'size': size,
                'sha256': digest.hexdigest(),
            }
        )
    return records


def _is_valid_generation(generation: Path, loader_version: str) -> bool:
    try:
        manifest = json.loads((generation / _MANIFEST_NAME).read_text(encoding='utf-8'))
        if (
            not isinstance(manifest, dict)
            or manifest.get('loader_version') != loader_version
        ):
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
    build_info = source.parent / 'build-info.json'
    if build_info.is_file():
        # A locally built data set needs a cache separate from the vendor wheel.
        build_id = hashlib.sha256(build_info.read_bytes()).hexdigest()[:16]
        loader_version = f'{loader_version}-{build_id}'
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
def _get_phonemizer(british: bool):
    try:
        import espeakng_loader
        from misaki import en, espeak
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
    except ImportError as exc:
        raise RuntimeError(
            'Install the Kokoro and Misaki dependencies listed in README.md.'
        ) from exc
    if find_spec('en_core_web_sm') is None:
        raise RuntimeError(
            'Install the English spaCy model from requirements-model-en.txt.'
        )

    # Misaki sets these paths at import time. Use the validated cache for the backend.
    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    EspeakWrapper.set_data_path(str(_espeak_data_for_process()))
    return en.G2P(
        trf=False,
        british=british,
        fallback=espeak.EspeakFallback(british=british),
        unk='',
    )


@lru_cache(maxsize=1)
def _espeak_data_for_process() -> Path:
    return _ensure_espeak_data()


def _asset_location(filename: str) -> tuple[str, str]:
    return (
        (_VOCAB_REPO, _VOCAB_REVISION)
        if filename == 'config.json'
        else (_REPO_ID, _MODEL_REVISION)
    )


def _shared_asset(filename: str) -> Path | None:
    from huggingface_hub import try_to_load_from_cache

    repo, revision = _asset_location(filename)
    cached = try_to_load_from_cache(repo, filename, revision=revision)
    return Path(cached) if isinstance(cached, str) else None


def _download_asset(filename: str, **options: object) -> Path:
    from huggingface_hub import hf_hub_download

    repo, revision = _asset_location(filename)
    control = _GENERATION.get()
    if control is not None:
        from huggingface_hub.utils import tqdm

        control.check()

        class DownloadProgress(tqdm):
            def update(self, n=1):
                control.check()
                return super().update(n)

        options['tqdm_class'] = DownloadProgress
    path = Path(
        hf_hub_download(
            repo_id=repo,
            filename=filename,
            revision=revision,
            endpoint=_HUB_ENDPOINT,
            token=False,
            **options,
        )
    )
    if control is not None:
        control.check()
    return path


def _asset_path(filename: str) -> Path:
    from huggingface_hub.errors import LocalEntryNotFoundError

    expected = _ASSET_SHA256[filename]
    cached = _shared_asset(filename)
    if _USE_CACHED_ASSETS.get() and cached is None:
        raise LocalEntryNotFoundError(f'Missing cached Kokoro asset {filename}.')
    transfer = (
        _ASSET_TRANSFER.get() if cached is None and filename == _WEIGHTS else None
    )
    if transfer is not None:
        transfer('Kokoro model', False)
    path = cached or _download_asset(filename)
    with path.open('rb') as file:
        if hashlib.file_digest(file, 'sha256').hexdigest() != expected:
            raise RuntimeError(
                f'The cached Kokoro file {filename} does not match its expected SHA-256.'
            )
    if transfer is not None:
        transfer('Kokoro model', True)
    return path


@lru_cache(maxsize=1)
def _get_model():
    try:
        import onnxruntime as ort
    except ImportError as exc:
        raise RuntimeError(
            'Install the speech dependencies listed in README.md to use ONNX Runtime.'
        ) from exc

    ort.disable_telemetry_events()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(_asset_path(_WEIGHTS)),
        sess_options=options,
        providers=['CPUExecutionProvider'],
    )
    session.disable_fallback()
    return session


@lru_cache(maxsize=1)
def _get_vocab() -> dict[str, int]:
    return json.loads(_asset_path('config.json').read_text(encoding='utf-8'))['vocab']


@lru_cache(maxsize=1)
def _voice_cache(database: Path) -> VoiceCache:
    return VoiceCache(database)


def _voice_content(
    voice: str,
    *,
    cache_only: bool,
    on_transfer: Callable[[str, bool], None] | None = None,
) -> bytes:
    from huggingface_hub.constants import HF_HUB_OFFLINE
    from huggingface_hub.errors import LocalEntryNotFoundError

    label = _VOICE_LABELS[voice]
    filename = f'voices/{voice}.bin'
    expected = _ASSET_SHA256[filename]
    cache = _voice_cache(voice_cache_path())
    revision, content = cache.lookup(voice)
    if content and hashlib.sha256(content).hexdigest() == expected:
        return content
    if revision is None and (shared := _shared_asset(filename)) is not None:
        try:
            content = shared.read_bytes()
        except FileNotFoundError:
            content = None
    downloaded = not content or hashlib.sha256(content).hexdigest() != expected
    if downloaded:
        if cache_only or HF_HUB_OFFLINE:
            raise LocalEntryNotFoundError(f'Missing cached Kokoro voice {voice}.')
        if on_transfer is not None:
            on_transfer(label, False)
        with TemporaryDirectory(prefix='dls-voice-') as staging:
            content = _download_asset(filename, cache_dir=staging).read_bytes()
        if hashlib.sha256(content).hexdigest() != expected:
            raise RuntimeError('The downloaded voice failed its integrity check.')
    if not cache.save(voice, revision, content):
        _, content = cache.lookup(voice)
        if not content or hashlib.sha256(content).hexdigest() != expected:
            raise RuntimeError(_VOICE_CHANGED)
    if downloaded and on_transfer is not None:
        on_transfer(label, True)
    return content


def available_voices() -> set[str]:
    """Find verified local voices, including those from an earlier installation."""
    from huggingface_hub.errors import LocalEntryNotFoundError

    available = set()
    for voice in _VOICE_LABELS:
        try:
            _voice_content(voice, cache_only=True)
        except LocalEntryNotFoundError:
            continue
        available.add(voice)
    return available


def download_voice(voice: str, *, cache_only: bool = False) -> None:
    from huggingface_hub.errors import (
        HfHubHTTPError,
        LocalEntryNotFoundError,
        OfflineModeIsEnabled,
    )

    try:
        _voice_content(voice, cache_only=cache_only)
    except (HfHubHTTPError, LocalEntryNotFoundError, OfflineModeIsEnabled) as exc:
        raise RuntimeError(
            'Could not download this voice. Check your connection and download settings.'
        ) from exc


def remove_voice(voice: str) -> None:
    if voice not in _VOICE_LABELS:
        raise ValueError('Select a supported Kokoro voice.')
    _voice_cache(voice_cache_path()).remove(voice)


def _get_voice(voice: str) -> np.ndarray:
    content = _voice_content(
        voice, cache_only=_USE_CACHED_ASSETS.get(), on_transfer=_ASSET_TRANSFER.get()
    )
    style = np.frombuffer(content, dtype='<f4')
    return style.reshape(_MAX_PHONEMES, _STYLE_SIZE)


def _split_phonemes(phonemes: str):
    remaining = phonemes.strip()
    while len(remaining) > _MAX_PHONEMES:
        boundary = remaining.rfind(' ', 0, _MAX_PHONEMES + 1)
        if boundary <= 0:
            boundary = _MAX_PHONEMES
        yield remaining[:boundary].rstrip()
        remaining = remaining[boundary:].lstrip()
    if remaining:
        yield remaining


def synthesize(
    text: str,
    voice: str,
    speed: float,
    *,
    cache_only: bool = False,
    on_asset_transfer: Callable[[str, bool], None] | None = None,
    control: GenerationControl | None = None,
) -> np.ndarray:
    if not text.strip():
        raise ValueError('The dialogue is empty.')
    if not 0.7 <= speed <= 1.2:
        raise ValueError('Speech speed must be between 0.7 and 1.2.')
    voice_label = _VOICE_LABELS.get(voice)
    if voice_label is None:
        raise ValueError(f'Unsupported voice {voice}.')
    try:
        from huggingface_hub.errors import (
            HfHubHTTPError,
            LocalEntryNotFoundError,
            OfflineModeIsEnabled,
        )
    except ImportError as exc:
        raise RuntimeError(
            'Install the Kokoro dependencies listed in README.md.'
        ) from exc
    chunks = []
    asset = 'the Kokoro model'
    next_step = 'Connect to the internet to download the model, then try again.'
    with _SYNTHESIS_LOCK:
        # Scope the cache policy to this request while reusing loaded models and voices.
        policy = _USE_CACHED_ASSETS.set(cache_only)
        transfer = _ASSET_TRANSFER.set(on_asset_transfer)
        generation = _GENERATION.set(control)
        try:
            if control is not None:
                control.check()
            model = _get_model()
            if control is not None:
                control.check()
            vocab = _get_vocab()
            if control is not None:
                control.check()
            asset = f'the {voice_label} voice'
            next_step = 'Connect to the internet to download it, or choose a voice you have already downloaded.'
            style = _get_voice(voice)
        except (HfHubHTTPError, LocalEntryNotFoundError, OfflineModeIsEnabled) as exc:
            if cache_only:
                raise RuntimeError(
                    'A required Kokoro asset is missing. Use a downloaded voice '
                    'or allow model downloads in Settings.'
                ) from exc
            raise RuntimeError(f'Could not download {asset}. {next_step}') from exc
        finally:
            _USE_CACHED_ASSETS.reset(policy)
            _ASSET_TRANSFER.reset(transfer)
            _GENERATION.reset(generation)
        if control is not None:
            control.check()
        phonemize = _get_phonemizer(voice.startswith(('bf_', 'bm_')))
        speed_input = np.asarray([speed], dtype=np.float32)
        for line in text.splitlines():
            if not line.strip():
                continue
            phonemes, _ = phonemize(line)
            for chunk in _split_phonemes(phonemes):
                if control is not None:
                    control.check()
                tokens = [vocab[phone] for phone in chunk if phone in vocab]
                if not tokens:
                    continue
                audio, *_ = model.run(
                    None,
                    {
                        'input_ids': np.asarray([[0, *tokens, 0]], dtype=np.int64),
                        'style': style[len(chunk) - 1 : len(chunk)],
                        'speed': speed_input,
                    },
                )
                if control is not None:
                    control.check()
                samples = np.asarray(audio, dtype=np.float32).reshape(-1)
                if samples.size:
                    chunks.append(samples)
    if not chunks:
        raise RuntimeError(
            'Kokoro returned no audio. Check the model and the input text.'
        )
    return np.concatenate(chunks)
