from kokoro_studio.runtime.kokoro import _is_valid_generation, _split_phonemes


def test_cache_manifest_with_wrong_json_type_is_invalid(tmp_path):
    (tmp_path / 'manifest.json').write_text('[]', encoding='utf-8')

    assert not _is_valid_generation(tmp_path, 'test')


def test_phoneme_chunks_fit_the_voice_style_table():
    first_word = 'a' * 510
    text = f'{first_word} {"b" * 511} phrase'

    assert list(_split_phonemes(text)) == [first_word, 'b' * 510, 'b phrase']
