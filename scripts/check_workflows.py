"""Validate repository workflows with the pinned upstream actionlint release."""

import platform
import subprocess
import tarfile
import tempfile
from pathlib import Path
from zipfile import ZipFile

from downloads import verified_download

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.7.12'
ARCHIVES = {
    ('darwin', 'arm64'): (
        'tar.gz',
        'aba9ced2dee8d27fecca3dc7feb1a7f9a52caefa1eb46f3271ea66b6e0e6953f',
    ),
    ('linux', 'amd64'): (
        'tar.gz',
        '8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8',
    ),
    ('windows', 'amd64'): (
        'zip',
        '6e7241b51e6817ea6a047693d8e6fed13b31819c9a0dd6c5a726e1592d22f6e9',
    ),
}


def check_workflows(cache: Path) -> None:
    workflows = sorted(
        path.relative_to(ROOT)
        for path in (ROOT / '.github/workflows').iterdir()
        if path.is_file() and path.suffix in {'.yml', '.yaml'}
    )
    if not workflows:
        raise ValueError('No GitHub workflows found in .github/workflows.')
    system = platform.system().lower()
    machine = (
        platform.machine()
        .lower()
        .replace('x86_64', 'amd64')
        .replace('aarch64', 'arm64')
    )
    if (system, machine) not in ARCHIVES:
        raise ValueError(f'No actionlint archive is configured for {system} {machine}.')
    extension, expected = ARCHIVES[system, machine]
    name = f'actionlint_{VERSION}_{system}_{machine}.{extension}'
    url = f'https://github.com/rhysd/actionlint/releases/download/v{VERSION}/{name}'
    cache.mkdir(parents=True, exist_ok=True)
    archive = verified_download(cache, name, url, expected)

    with tempfile.TemporaryDirectory(dir=cache) as work:
        work_dir = Path(work)
        exe = work_dir / ('actionlint.exe' if system == 'windows' else 'actionlint')
        if system == 'windows':
            with ZipFile(archive) as package:
                exe.write_bytes(package.read(exe.name))
        else:
            with tarfile.open(archive, 'r:gz') as package:
                package.extract(exe.name, work_dir, filter='data')
            exe.chmod(0o700)

        print(
            f'Checking {len(workflows)} workflows with actionlint {VERSION}.',
            flush=True,
        )
        subprocess.run(
            [exe, '-no-color', '-shellcheck=', '-pyflakes=', *workflows],
            cwd=ROOT,
            check=True,
        )
