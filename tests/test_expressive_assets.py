import hashlib
from io import BytesIO

import pytest

from kokoro_studio.core.cancellation import GenerationCancelled, GenerationControl
from kokoro_studio.runtime import expressive_assets as assets


@pytest.fixture
def files(monkeypatch):
    data = {'runtime.zip': b'verified runtime', 'model.gguf': b'verified model'}
    catalog = tuple(
        assets.Asset(
            name,
            f'https://example.invalid/{name}',
            len(blob),
            hashlib.sha256(blob).hexdigest(),
        )
        for name, blob in data.items()
    )
    monkeypatch.setattr(assets, '_platform_assets', lambda: catalog)
    return data


def test_download_verifies_assets_before_reusing_them(tmp_path, files, monkeypatch):
    requested = []
    reports = []

    def open_asset(url, **_):
        name = url.rsplit('/', 1)[1]
        requested.append(name)
        return BytesIO(files[name])

    monkeypatch.setattr(assets, '_open_download', open_asset)
    control = GenerationControl()
    paths = assets.download_voice_files(
        tmp_path, ('', ''), control, lambda done, total: reports.append((done, total))
    )
    assert requested == list(files)
    assert assets.voice_files(tmp_path, ('', '')) == paths
    assert reports[-1] == (sum(map(len, files.values())),) * 2
    assert (
        assets.download_voice_files(tmp_path, ('', ''), control, lambda *_: None)
        == paths
    )
    assert requested == list(files)


def test_download_rejects_bad_content_and_keeps_verified_files(
    tmp_path, files, monkeypatch
):
    def damaged_asset(url, **_):
        name = url.rsplit('/', 1)[1]
        blob = files[name]
        return BytesIO(blob if name == 'runtime.zip' else b'x' * len(blob))

    monkeypatch.setattr(assets, '_open_download', damaged_asset)
    with pytest.raises(RuntimeError, match='did not pass verification'):
        assets.download_voice_files(
            tmp_path, ('', ''), GenerationControl(), lambda *_: None
        )
    assert (tmp_path / 'runtime.zip').read_bytes() == files['runtime.zip']
    assert sorted(path.name for path in tmp_path.iterdir()) == ['runtime.zip']


def test_cancel_download_does_not_publish_an_asset(tmp_path, files, monkeypatch):
    monkeypatch.setattr(
        assets, '_open_download', lambda url: BytesIO(files[url.rsplit('/', 1)[1]])
    )
    control = GenerationControl()

    def cancel(done, _total):
        if done:
            control.stop()

    with pytest.raises(GenerationCancelled):
        assets.download_voice_files(tmp_path, ('', ''), control, cancel)
    assert not list(tmp_path.iterdir())
