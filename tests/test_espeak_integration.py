import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from kokoro_studio.core.audio import SAMPLE_RATE, export_audio
from kokoro_studio.runtime import kokoro as runtime
from kokoro_studio.runtime.kokoro import _ensure_espeak_data, synthesize

pytestmark = pytest.mark.integration


@pytest.fixture(autouse=True)
def isolated_voice_cache(tmp_path, monkeypatch):
    monkeypatch.setenv('KOKORO_VOICE_CACHE_PATH', str(tmp_path / 'voices.sqlite3'))


def test_real_espeak_phonemization_and_kokoro_wav(tmp_path):
    data_dir = _ensure_espeak_data()
    assert str(data_dir).isascii()
    assert (data_dir / 'phontab').is_file()
    assert _ensure_espeak_data() == data_dir

    manifest = json.loads(
        (data_dir.parent / 'manifest.json').read_text(encoding='utf-8')
    )
    assert manifest['loader_version']
    assert manifest['files']
    assert all(
        record['path'] and record['size'] > 0 and len(record['sha256']) == 64
        for record in manifest['files']
    )

    phonemize = runtime._get_phonemizer(False)
    phonemes = phonemize.fallback.backend.phonemize(['Hello, world.'])
    assert phonemes and phonemes[0].strip()

    audio = synthesize('Hello, world.', 'af_heart', 1.0)
    assert audio.size > 0
    assert np.isfinite(audio).all()
    assert np.max(np.abs(audio)) > 1e-3
    assert np.sqrt(np.mean(np.square(audio))) > 1e-4

    unicode_audio_dir = tmp_path / 'Audio – listening'
    wav_path = Path(export_audio(audio, unicode_audio_dir))
    decoded, sample_rate = sf.read(wav_path)
    assert sample_rate == SAMPLE_RATE == 24_000
    assert decoded.size > 0
    assert np.isfinite(decoded).all()
    assert np.max(np.abs(decoded)) > 1e-3


def test_us_and_uk_use_one_cpu_model():
    american = synthesize('Good morning.', 'af_heart', 1.0)
    model = runtime._get_model()
    british = synthesize('Good morning.', 'bm_george', 1.0)
    assert runtime._get_model() is model
    assert model.get_providers() == ['CPUExecutionProvider']
    for audio in (american, british):
        assert np.isfinite(audio).all()
        assert np.max(np.abs(audio)) > 1e-3


def test_cached_model_and_voice_do_not_call_hub(monkeypatch):
    import huggingface_hub

    def unexpected_download(**kwargs):
        pytest.fail(f'Kokoro attempted a Hub lookup for {kwargs["filename"]}')

    monkeypatch.setattr(huggingface_hub, 'hf_hub_download', unexpected_download)
    cache_loaders = (runtime._get_model, runtime._get_vocab)
    for load in cache_loaders:
        load.cache_clear()
    try:
        audio = synthesize('Hello from the cache.', 'af_heart', 1.0, cache_only=True)
        assert np.max(np.abs(audio)) > 1e-3
    finally:
        for load in cache_loaders:
            load.cache_clear()


def test_voice_download_and_removal_keep_the_shared_cache(tmp_path, monkeypatch):
    import huggingface_hub
    from huggingface_hub import constants
    from huggingface_hub.errors import LocalEntryNotFoundError

    heart = b'verified Heart bytes'
    george = b'original shared George bytes'
    shared = tmp_path / 'shared-george.bin'
    shared.write_bytes(george)
    for code, data in (('af_heart', heart), ('bm_george', george)):
        monkeypatch.setitem(
            runtime._ASSET_SHA256,
            f'voices/{code}.bin',
            hashlib.sha256(data).hexdigest(),
        )
    monkeypatch.setattr(constants, 'HF_HUB_OFFLINE', False)
    monkeypatch.setattr(
        huggingface_hub,
        'try_to_load_from_cache',
        lambda _repo, filename, **_: (
            str(shared) if filename == 'voices/bm_george.bin' else None
        ),
    )
    requests = []

    def download(**options):
        requests.append(options)
        target = Path(options['cache_dir']) / 'test-voice.bin'
        target.write_bytes(heart)
        return str(target)

    monkeypatch.setattr(huggingface_hub, 'hf_hub_download', download)
    assert runtime.available_voices() == {'bm_george'}
    assert not requests
    runtime.remove_voice('bm_george')
    assert runtime.available_voices() == set()
    assert shared.read_bytes() == george
    with pytest.raises(LocalEntryNotFoundError):
        runtime._voice_content('bm_george', cache_only=True)
    with pytest.raises(RuntimeError, match='download settings'):
        runtime.download_voice('af_heart', cache_only=True)
    assert not requests
    events = []
    assert (
        runtime._voice_content(
            'af_heart', cache_only=False, on_transfer=lambda *args: events.append(args)
        )
        == heart
    )
    assert events == [('US female · Heart', False), ('US female · Heart', True)]
    assert len(requests) == 1
    request = requests[0]
    assert request['filename'] == 'voices/af_heart.bin'
    assert request['revision'] == '1939ad2a8e416c0acfeecc08a694d14ef25f2231'
    assert request['token'] is False
    assert request['endpoint'] == 'https://huggingface.co'
    assert not Path(request['cache_dir']).exists()
    runtime.download_voice('af_heart')
    assert runtime.available_voices() == {'af_heart'}
    assert len(requests) == 1


def test_missing_model_is_reported_separately(monkeypatch):
    from huggingface_hub.errors import LocalEntryNotFoundError

    def missing_model():
        raise LocalEntryNotFoundError('Model is not cached')

    monkeypatch.setattr(runtime, '_get_model', missing_model)
    with pytest.raises(RuntimeError, match='Kokoro model.*internet') as failure:
        synthesize('Hello.', 'af_heart', 1)
    assert isinstance(failure.value.__cause__, LocalEntryNotFoundError)


def test_missing_voice_message_and_cached_voice_retry(monkeypatch):
    from huggingface_hub.errors import LocalEntryNotFoundError

    def voice_profile(name):
        if name == 'af_sky':
            raise LocalEntryNotFoundError('Voice is not cached')
        assert name == 'af_heart'
        return np.zeros((510, 256), dtype=np.float32)

    class Model:
        def run(self, _outputs, feeds):
            assert feeds['input_ids'].tolist() == [[0, 1, 0]]
            assert feeds['style'].shape == (1, 256)
            return [np.ones(20, dtype=np.float32)]

    monkeypatch.setattr(runtime, '_get_model', Model)
    monkeypatch.setattr(runtime, '_get_vocab', lambda: {'a': 1})
    monkeypatch.setattr(runtime, '_get_phonemizer', lambda _: lambda _text: ('a', []))
    monkeypatch.setattr(runtime, '_get_voice', voice_profile)
    with pytest.raises(
        RuntimeError, match='Sky.*choose a voice you have already downloaded'
    ) as failure:
        synthesize('Hello.', 'af_sky', 1)
    assert isinstance(failure.value.__cause__, LocalEntryNotFoundError)
    assert synthesize('Hello again.', 'af_heart', 1).size == 20


def test_missing_asset_uses_only_public_pinned_request(monkeypatch, tmp_path):
    import huggingface_hub

    requests = []
    fixture = tmp_path / 'af_heart.bin'
    fixture.write_bytes(b'synthetic voice')
    monkeypatch.setitem(
        runtime._ASSET_SHA256,
        'voices/af_heart.bin',
        hashlib.sha256(fixture.read_bytes()).hexdigest(),
    )

    def download(**kwargs):
        requests.append(kwargs)
        return str(fixture)

    monkeypatch.setattr(
        huggingface_hub, 'try_to_load_from_cache', lambda *a, **kw: None
    )
    monkeypatch.setattr(huggingface_hub, 'hf_hub_download', download)
    assert runtime._asset_path('voices/af_heart.bin') == fixture
    assert requests == [
        {
            'repo_id': 'onnx-community/Kokoro-82M-v1.0-ONNX',
            'filename': 'voices/af_heart.bin',
            'revision': '1939ad2a8e416c0acfeecc08a694d14ef25f2231',
            'endpoint': 'https://huggingface.co',
            'token': False,
        }
    ]
    fixture.write_bytes(b'corrupted voice')
    with pytest.raises(RuntimeError, match='expected SHA-256'):
        runtime._asset_path('voices/af_heart.bin')


def test_cache_only_request_stops_at_missing_asset_and_resets_policy(
    monkeypatch, tmp_path
):
    import huggingface_hub

    fixture = tmp_path / 'model.onnx'
    fixture.write_bytes(b'fake Kokoro model')
    monkeypatch.setitem(
        runtime._ASSET_SHA256,
        'onnx/model.onnx',
        hashlib.sha256(fixture.read_bytes()).hexdigest(),
    )
    calls = []

    def download(**options):
        calls.append(options['filename'])
        return str(fixture)

    monkeypatch.setattr(
        huggingface_hub, 'try_to_load_from_cache', lambda *a, **kw: None
    )
    monkeypatch.setattr(huggingface_hub, 'hf_hub_download', download)
    monkeypatch.setattr(
        runtime, '_get_model', lambda: runtime._asset_path('onnx/model.onnx')
    )

    with pytest.raises(RuntimeError, match='required Kokoro asset is missing'):
        synthesize('Hello.', 'af_heart', 1.0, cache_only=True)
    assert not calls
    assert runtime._asset_path('onnx/model.onnx') == fixture
    assert calls == ['onnx/model.onnx']
