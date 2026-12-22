from kokoro_studio.runtime.voice_cache import VoiceCache


def test_removal_reclaims_data_and_rejects_a_stale_download(tmp_path):
    path = tmp_path / 'voices.sqlite3'
    first = VoiceCache(path)
    second = VoiceCache(path)
    content = b'a' * (512 * 1024)
    assert first.save('af_heart', None, content)
    assert first.save('bm_george', None, b'other voice')
    before = path.stat().st_size
    revision, _ = first.lookup('af_heart')
    second.remove('af_heart')
    removed, payload = first.lookup('af_heart')
    assert removed != revision and payload is None
    assert path.stat().st_size < before
    assert not first.save('af_heart', revision, content)
    assert second.lookup('bm_george')[1] == b'other voice'
    assert first.save('af_heart', removed, content)
