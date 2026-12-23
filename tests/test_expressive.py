import hashlib
import json
import os
import sys
import zipfile
from pathlib import Path
from threading import Thread
from time import monotonic, sleep
from types import SimpleNamespace

import numpy as np
import pytest

from kokoro_studio.core.cancellation import GenerationCancelled, GenerationControl
from kokoro_studio.core.direction import Direction
from kokoro_studio.runtime import expressive


@pytest.mark.parametrize('bad_asset', ['runtime', 'model'])
def test_unapproved_assets_never_reach_extraction(tmp_path, monkeypatch, bad_asset):
    archive = tmp_path / 'speech.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('speech.exe', b'placeholder')
    model = tmp_path / 'voice.gguf'
    model.write_bytes(b'placeholder')
    monkeypatch.setattr(expressive, 'supported', lambda: True)
    monkeypatch.setattr(expressive, '_local_asset', lambda value, _: Path(value))
    runtime_hash = (
        ''
        if bad_asset == 'runtime'
        else hashlib.sha256(archive.read_bytes()).hexdigest()
    )
    monkeypatch.setattr(expressive, 'RUNTIME_SHA256', runtime_hash)
    monkeypatch.setattr(expressive, 'MACOS_RUNTIME_SHA256', runtime_hash)
    monkeypatch.setattr(expressive, 'LINUX_RUNTIME_SHA256', runtime_hash)
    monkeypatch.setattr(expressive, 'MODEL_SHA256', '')

    with pytest.raises(ValueError, match=rf'{bad_asset} .*SHA-256'):
        with expressive.expressive_engine(str(archive), str(model)):
            pytest.fail('unapproved assets passed verification')


def test_macos_expressive_runtime_requires_macos_15_on_arm64(monkeypatch):
    monkeypatch.setattr(expressive, 'sys', SimpleNamespace(platform='darwin'))
    monkeypatch.setattr(expressive.platform, 'machine', lambda: 'arm64')
    monkeypatch.setattr(expressive.platform, 'mac_ver', lambda: ('15.8.3', (), 'arm64'))
    assert expressive.supported()
    monkeypatch.setattr(expressive.platform, 'mac_ver', lambda: ('14.8.3', (), 'arm64'))
    assert not expressive.supported()


@pytest.mark.parametrize(
    ('flags', 'supported'), [('avx2 fma f16c', True), ('avx2 fma', False)]
)
def test_linux_expressive_runtime_checks_cpu_flags(monkeypatch, flags, supported):
    monkeypatch.setattr(expressive, 'sys', SimpleNamespace(platform='linux'))
    monkeypatch.setattr(expressive.platform, 'machine', lambda: 'x86_64')
    monkeypatch.setattr(
        Path, 'read_text', lambda *_args, **_kwargs: f'flags : sse2 {flags}\n'
    )
    assert expressive.supported() is supported


def test_macos_extracts_only_the_standalone_cli(tmp_path):
    archive = tmp_path / 'runtime.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('speech', b'cli')
        bundle.writestr('libspeech.4.dylib', b'unused library')
    output = tmp_path / 'runtime'
    with archive.open('rb') as binary:
        executable = expressive._extract_runtime(binary, output, macos=True)
    assert executable == output / 'speech'
    assert executable.read_bytes() == b'cli'
    assert list(output.iterdir()) == [executable]


def test_cancelling_expressive_call_stops_its_child_process(tmp_path):
    control = GenerationControl()
    ready = tmp_path / 'started'
    unfinished = tmp_path / 'unfinished'
    command = [
        sys.executable,
        '-u',
        '-c',
        """
from pathlib import Path
import json
import sys
import time

print(json.dumps({'type': 'ready', 'protocol': 4, 'model': {'sample_rate': 24000}}))
json.loads(sys.stdin.readline())
Path(sys.argv[1]).touch()
time.sleep(10)
Path(sys.argv[2]).touch()
""",
        str(ready),
        str(unfinished),
    ]

    def stop_after_start():
        deadline = monotonic() + 5
        while not ready.exists() and monotonic() < deadline:
            sleep(0.02)
        control.stop()

    stopper = Thread(target=stop_after_start)
    stopper.start()
    try:
        with pytest.raises(GenerationCancelled):
            with expressive._speech_worker(command, control) as worker:
                worker('Sample text.', Direction('ryan', 'Lively', 'calm', 'Moderate'))
    finally:
        stopper.join()
    assert ready.is_file()
    assert not unfinished.exists()
    assert worker.process.poll() is not None


def test_speech_worker_reuses_process_and_sends_each_direction(tmp_path):
    records = tmp_path / 'requests.jsonl'
    command = [
        sys.executable,
        '-u',
        '-c',
        """
import base64
import json
import struct
import sys

print(json.dumps({'type': 'ready', 'protocol': 4, 'model': {'sample_rate': 24000}}))
with open(sys.argv[1], 'w', encoding='utf-8') as log:
    for line in sys.stdin:
        request = json.loads(line)
        log.write(line)
        log.flush()
        sample = 5000 if request['voice'] == 'ryan' else 8000
        audio = base64.b64encode(struct.pack('<h', sample)).decode('ascii')
        for sequence in range(2):
            print(json.dumps({'type': 'chunk', 'id': request['id'],
                              'seq': sequence, 'pcm': audio}))
        print(json.dumps({'type': 'end', 'id': request['id'],
                          'samples': 2, 'stop': 'complete'}))
""",
        str(records),
    ]
    happy = Direction('aiden', 'Reserved', 'happy', 'Subtle')
    angry = Direction('ryan', 'Lively', 'angry', 'Strong')
    with expressive._speech_worker(command, None) as worker:
        assert np.array_equal(worker('One\nline.', happy), [8000 / 32768] * 2)
        assert worker.process.poll() is None
        assert np.array_equal(worker('Second line.', angry), [5000 / 32768] * 2)
    first, second = map(json.loads, records.read_text(encoding='utf-8').splitlines())
    assert first['text'] == 'One line.'
    assert first['instructions'] == happy.instructions()
    assert first['instructions'].startswith('Speak in a cheerful, smiling voice')
    assert 'bright lift on key words' in first['instructions']
    assert second['text'] == 'Second line.'
    assert second['instructions'] == angry.instructions()
    assert first['seed'] == second['seed'] == 17
    assert worker.process.poll() is not None


@pytest.mark.integration
def test_real_local_expressive_model_changes_delivery():
    archive = os.getenv('DLS_EXPRESSIVE_RUNTIME_ZIP')
    model = os.getenv('DLS_EXPRESSIVE_MODEL')
    if not archive or not model:
        pytest.skip('Supply the approved local speech.cpp archive and model.')
    assert expressive.supported(), (
        'The host does not support the selected expressive run.'
    )

    text = 'I thought you had the map.'
    calm = Direction('aiden', 'Measured', 'calm', 'Subtle')
    happy = Direction('aiden', 'Measured', 'happy', 'Subtle')
    with expressive.expressive_engine(archive, model) as synthesize:
        neutral_read = synthesize(text, calm)
        directed_read = synthesize(text, happy)
    for clip in (neutral_read, directed_read):
        assert clip.ndim == 1
        assert clip.size >= 24000
        assert np.isfinite(clip).all() and np.max(np.abs(clip)) > 0.05
    assert not np.array_equal(neutral_read, directed_read)
