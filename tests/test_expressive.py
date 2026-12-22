import hashlib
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
    monkeypatch.setattr(expressive, 'MODEL_SHA256', '')

    with pytest.raises(ValueError, match=rf'{bad_asset} .*SHA-256'):
        with expressive.expressive_engine(str(archive), str(model)):
            pytest.fail('unapproved assets passed verification')


def test_macos_expressive_runtime_stays_in_native_qa(monkeypatch):
    monkeypatch.setattr(expressive, 'sys', SimpleNamespace(platform='darwin'))
    monkeypatch.setattr(expressive.platform, 'machine', lambda: 'arm64')
    monkeypatch.setattr(expressive.platform, 'mac_ver', lambda: ('15.8.3', (), 'arm64'))
    monkeypatch.delenv('DLS_EXPRESSIVE_MACOS_QA', raising=False)
    assert not expressive.supported()
    monkeypatch.setenv('DLS_EXPRESSIVE_MACOS_QA', '1')
    assert expressive.supported()
    monkeypatch.setattr(expressive.platform, 'mac_ver', lambda: ('14.8.3', (), 'arm64'))
    assert not expressive.supported()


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
    executable = Path(sys.executable)
    command = [
        str(executable),
        '-c',
        'from pathlib import Path; import sys, time; sys.stdin.read(); '
        'Path(sys.argv[1]).touch(); time.sleep(10); Path(sys.argv[2]).touch()',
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
        worker = expressive.SpeechCpp(executable, tmp_path, control)
        with pytest.raises(GenerationCancelled):
            worker.run(command, 'Sample text.')
    finally:
        stopper.join()
    assert ready.is_file()
    assert not unfinished.exists()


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
    angry = Direction('aiden', 'Measured', 'angry', 'Strong')
    with expressive.expressive_engine(archive, model) as synthesize:
        neutral_read = synthesize(text, calm)
        directed_read = synthesize(text, angry)
    for clip in (neutral_read, directed_read):
        assert clip.ndim == 1
        assert clip.size >= 24000
        assert np.isfinite(clip).all() and np.max(np.abs(clip)) > 0.05
    assert not np.array_equal(neutral_read, directed_read)
