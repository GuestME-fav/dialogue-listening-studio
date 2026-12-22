import hashlib
import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def disk_image(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / 'scripts'))
    verify = importlib.import_module('verify_macos_release')
    image = tmp_path / 'preview.dmg'
    image.write_bytes(b'disk image fixture')
    checksum = hashlib.sha256(image.read_bytes()).hexdigest()
    accepted = {
        'archive_sha256': 'a' * 64,
        'files': [{'path': 'Contents/MacOS/Studio'}],
    }
    report = {
        'version': '0.2.4',
        'image_sha256': checksum,
        'source_zip_sha256': accepted['archive_sha256'],
        'verified_app_files': 1,
        'applications_shortcut': '/Applications',
        'copied_app_signature_verified': True,
    }
    return verify.verify_disk_image, image, checksum, report, accepted


def test_disk_image_matches_accepted_zip(disk_image):
    verify, image, checksum, report, accepted = disk_image
    assert verify(image, checksum, report, accepted, '0.2.4') == checksum


@pytest.mark.parametrize(
    ('field', 'value', 'message'),
    [
        ('image_sha256', '0' * 64, 'differs from its expected SHA-256'),
        ('source_zip_sha256', '0' * 64, 'identifies a different app ZIP'),
        ('verified_app_files', True, 'identifies a different app ZIP'),
        ('applications_shortcut', '/tmp', 'missing the native copy checks'),
        ('copied_app_signature_verified', False, 'missing the native copy checks'),
    ],
)
def test_disk_image_rejects_mismatched_runner_evidence(
    disk_image, field, value, message
):
    verify, image, checksum, report, accepted = disk_image
    report[field] = value
    with pytest.raises(ValueError, match=message):
        verify(image, checksum, report, accepted, '0.2.4')


def test_disk_image_rejects_changed_download(disk_image):
    verify, image, checksum, report, accepted = disk_image
    image.write_bytes(b'changed after download')
    with pytest.raises(ValueError, match='differs from its expected SHA-256'):
        verify(image, checksum, report, accepted, '0.2.4')


def test_finder_copy_needs_an_apple_silicon_mac(disk_image, monkeypatch):
    verify, image, _, _, accepted = disk_image
    module = importlib.import_module(verify.__module__)
    monkeypatch.setattr(module, 'sys', SimpleNamespace(platform='win32'))
    with pytest.raises(ValueError, match='on an Apple silicon Mac'):
        module.verify_finder_copy(
            image, image.with_suffix('.app'), accepted['files'], 'opened'
        )


def test_macos_disk_image_uses_the_zip_from_the_same_build(
    disk_image, tmp_path, monkeypatch
):
    ci = importlib.import_module('ci')
    archive = tmp_path / 'KokoroListeningStudio-0.2.4-macos-arm64.zip'
    archive.write_bytes(b'accepted app')
    archive_sha = ci.digest(archive)
    (tmp_path / 'SHA256.txt').write_text(
        f'{archive_sha}  {archive.name}\n', encoding='ascii'
    )
    calls = []

    def run(*arguments):
        calls.append(arguments)
        if Path(arguments[1]).name == 'build_macos_dmg.py':
            image = arguments[4]
            image.write_bytes(b'mounted image')
            image.with_suffix('.json').write_text('{}', encoding='ascii')

    monkeypatch.setattr(ci, 'run', run)
    ci.macos_disk_image(tmp_path, '0.2.4')
    image = tmp_path / 'DialogueListeningStudio-0.2.4-macos-arm64.dmg'
    assert [Path(args[1]).name for args in calls] == [
        'verify_macos_release.py',
        'build_macos_dmg.py',
        'verify_macos_release.py',
    ]
    assert all(args[2:4] == (archive, archive_sha) for args in calls)
    assert calls[2][8:] == (
        '--dmg',
        image,
        '--dmg-sha256',
        ci.digest(image),
        '--dmg-build-report',
        image.with_suffix('.json'),
        '--report',
        tmp_path / 'macos-preview-verification.json',
    )
    manifest = (tmp_path / 'SHA256SUMS-DMG.txt').read_text(encoding='ascii')
    assert manifest.splitlines() == [
        f'{ci.digest(path)}  {path.name}'
        for path in (image, image.with_suffix('.json'))
    ]


def test_macos_disk_image_rejects_a_checksum_for_another_zip(
    disk_image, tmp_path, monkeypatch
):
    ci = importlib.import_module('ci')
    (tmp_path / 'SHA256.txt').write_text(f'{"a" * 64}  old.zip\n', encoding='ascii')
    monkeypatch.setattr(
        ci, 'run', lambda *_: pytest.fail('unexpected packaging command')
    )
    with pytest.raises(ValueError, match='identifies an unexpected app ZIP'):
        ci.macos_disk_image(tmp_path, '0.2.4')
