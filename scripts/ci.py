"""Run the repository's test and build jobs on the current machine."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_espeak_windows import BUILD_INFO, verify_payload
from check_workflows import check_workflows
from inventory_windows import ROOT as WINDOWS_ZIP_PREFIX
from inventory_windows import digest, inventory

ROOT = Path(__file__).resolve().parent.parent
LOCAL_CI_DIR = ROOT / '.build' / 'local-ci'
WORKFLOWS = Path('.github/workflows')
SOURCE_FILES = (
    '.gitattributes',
    '.gitignore',
    '.github/workflows/*.yaml',
    '.github/workflows/*.yml',
    'AGENTS.md',
    'BUILD_DESKTOP.md',
    'BUILD_LINUX.md',
    'BUILD_MACOS.md',
    'CHECKPOINT.md',
    'LICENSE',
    'README.md',
    'app.py',
    'desktop.py',
    'pyproject.toml',
    'requirements*.txt',
    'docs/*.md',
    'packaging/build_windows.ps1',
    'packaging/installer.iss',
    'packaging/windows-installer.nsi',
    'packaging/signpath-portable.xml',
    'packaging/studio.spec',
    'packaging/windows-espeak-toolchain.json',
    'packaging/windows-*.txt',
    'packaging/macos/build.sh',
    'packaging/macos/requirements-arm64.txt',
    'packaging/linux/*',
    'packaging/windows-notices/**/*.html',
    'packaging/windows-notices/Qt/PROVENANCE.json',
    'packaging/windows-notices/ONNX-Runtime/PROVENANCE.json',
    'packaging/windows-notices/Qt/**/qt_attribution.json',
    'packaging/windows-notices/**/*.md',
    'packaging/windows-notices/**/*.[tT][xX][tT]',
    'packaging/windows-notices/**/COPYING*',
    'packaging/windows-notices/**/COPYRIGHT',
    'packaging/windows-notices/**/LICENSE',
    'packaging/windows-notices/**/*-LICENSE',
    'packaging/windows-notices/**/PATENTS',
    'scripts/*.py',
    'scripts/windows_acceptance.ps1',
    'src/kokoro_studio/**/*.py',
    'src/kokoro_studio/assets/studio.png',
    'src/kokoro_studio/assets/studio.ico',
    'src/kokoro_studio/assets/studio.icns',
    'tests/test_*.py',
)


def default_work_dir() -> Path:
    if sys.platform == 'win32':
        # Dependencies can exceed Windows path limits inside a deep checkout.
        checkout = hashlib.sha256(os.fsencode(ROOT)).hexdigest()[:12]
        return Path(tempfile.gettempdir()) / f'kokoro-ci-{checkout}'
    return LOCAL_CI_DIR


def run(*command: str | Path, env: dict[str, str] | None = None) -> None:
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def source_release(output: Path) -> None:
    files = set()
    for pattern in SOURCE_FILES:
        for path in ROOT.glob(pattern):
            if path.is_dir():
                continue
            if not path.is_file() or path.resolve() != path.absolute():
                raise ValueError(f'Expected a regular project file at {path}')
            relative = path.relative_to(ROOT)
            if any(part.startswith('.') for part in relative.parts) and (
                relative.as_posix() not in ('.gitignore', '.gitattributes')
                and relative.parent != WORKFLOWS
            ):
                raise ValueError(f'Unexpected hidden source file at {relative}')
            files.add(relative)
    for required in ('LICENSE', 'README.md', 'pyproject.toml', 'desktop.py'):
        if Path(required) not in files:
            raise ValueError(f'Source archive requires {required}')

    project = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))[
        'project'
    ]
    name = f'{project["name"]}-{project["version"]}-source'
    output.mkdir(parents=True, exist_ok=True)
    manifest = []
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        archive = Path(temporary) / f'{name}.zip'
        with ZipFile(archive, 'w', compression=ZIP_DEFLATED, compresslevel=9) as bundle:
            for relative in sorted(files):
                content = (ROOT / relative).read_bytes()
                member = relative.as_posix()
                manifest.append(f'{hashlib.sha256(content).hexdigest()}  {member}\n')
                bundle.writestr(
                    ZipInfo(f'{name}/{member}'), content, compress_type=ZIP_DEFLATED
                )
            bundle.writestr(
                ZipInfo(f'{name}/SOURCE-MANIFEST.sha256'),
                ''.join(manifest),
                compress_type=ZIP_DEFLATED,
            )
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        checksum = archive.with_suffix('.zip.sha256')
        checksum.write_text(
            f'{digest}  {archive.name}\n', encoding='ascii', newline='\n'
        )
        target = output / archive.name
        if (
            target.exists()
            and hashlib.sha256(target.read_bytes()).hexdigest() != digest
        ):
            raise ValueError(
                f'An archive with different contents already exists at {target}'
            )
        archive.replace(target)
        checksum.replace(output / checksum.name)
    print(f'{target}\nSHA-256 {digest}')


def windows_signing_input(bundle: Path, output: Path) -> None:
    espeak_path = bundle / '_internal/espeakng_loader'
    verify_payload(espeak_path)
    if digest(espeak_path / BUILD_INFO) != digest(
        bundle / 'ThirdPartyNotices/eSpeak-NG/BUILD-INFO.json'
    ):
        raise ValueError('The eSpeak build record differs from the bundled notice.')
    if (bundle / 'LICENSE.txt').read_bytes() != (ROOT / 'LICENSE').read_bytes():
        raise ValueError('The portable bundle is missing the project license.')
    for origin in bundle.rglob('direct_url.json'):
        metadata = json.loads(origin.read_text(encoding='utf-8'))
        if metadata['url'].startswith('file:'):
            raise ValueError(
                f'Local installation origin in the portable bundle: {origin.relative_to(bundle)}'
            )

    project = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
    version = project['project']['version']
    name = f'DialogueListeningStudio-{version}-Windows-x64-signing-input.zip'
    if output.exists():
        raise ValueError(f'Choose a new directory for the signing input: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        stage = Path(temporary) / 'artifact'
        stage.mkdir()
        archive = stage / name
        with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as package:
            for file in sorted(bundle.rglob('*')):
                if file.resolve() != file:
                    raise ValueError(f'Unexpected link in the Windows bundle: {file}')
                if file.is_file():
                    member = WINDOWS_ZIP_PREFIX + file.relative_to(bundle).as_posix()
                    package.write(file, arcname=member)
        sha = digest(archive)
        report = inventory(archive, sha)
        (stage / 'windows-inventory.json').write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
            newline='\n',
        )
        (stage / 'SHA256.txt').write_text(
            f'{sha}  {name}\n', encoding='ascii', newline='\n'
        )
        stage.rename(output)
    print(f'{output / name}\nSHA-256 {sha}')


def test_job(job: str, work_dir: Path | None, report: Path | None) -> None:
    workspace = (work_dir or default_work_dir()).resolve()
    if job == 'workflow':
        check_workflows(workspace / 'workflow-tools')
        return

    extras = 'desktop,legacy,dev' if job == 'interfaces' else 'dev'
    python = test_environment(workspace / job, extras)

    if job == 'check':
        run(python, ROOT / 'scripts/check.py')
        return

    report = (report or (LOCAL_CI_DIR / 'interface-tests.xml')).resolve()
    report.parent.mkdir(parents=True, exist_ok=True)
    run(
        python,
        '-m',
        'pytest',
        '-q',
        '-m',
        '(gui or legacy) and not integration',
        '--junitxml',
        report,
    )


def test_environment(venv: Path, extras: str) -> Path:
    executable = 'Scripts/python.exe' if sys.platform == 'win32' else 'bin/python'
    python = venv / executable
    run(sys.executable, '-m', 'venv', venv)
    run(python, '-m', 'pip', 'install', '-e', f'.[{extras}]')
    return python


def expressive_job(args: argparse.Namespace) -> None:
    backends = {'win32': 'windows', 'darwin': 'darwin', 'linux': 'ffmpeg'}
    if sys.platform not in backends:
        raise ValueError(
            'Expressive QA requires Windows x64, Linux x86_64 or macOS 15 on Apple silicon.'
        )
    archive = args.runtime_zip.absolute()
    model = args.model.absolute()
    if not archive.is_file() or not model.is_file():
        raise ValueError(
            'Supply the official runtime ZIP and local GGUF model to expressive QA.'
        )
    workspace = (args.work_dir or default_work_dir()).resolve()
    report = args.report.resolve()
    report.parent.mkdir(parents=True, exist_ok=True)
    python = test_environment(workspace / 'expressive', 'desktop,dev')
    env = {
        **os.environ,
        'DLS_EXPRESSIVE_RUNTIME_ZIP': str(archive),
        'DLS_EXPRESSIVE_MODEL': str(model),
        'HF_HUB_OFFLINE': '1',
        'QT_MEDIA_BACKEND': backends[sys.platform],
    }
    run(
        python,
        '-m',
        'pytest',
        '-q',
        '-m',
        'integration',
        'tests/test_expressive.py',
        'tests/test_qt_desktop.py',
        '--junitxml',
        report,
        env=env,
    )


def macos_disk_image(release: Path, version: str) -> None:
    """Build and verify a disk image from the accepted ZIP in the same release."""
    archive_name = f'KokoroListeningStudio-{version}-macos-arm64.zip'
    checksum, recorded_archive = (release / 'SHA256.txt').read_text('ascii').split()
    if recorded_archive != archive_name:
        raise ValueError('The macOS checksum record identifies an unexpected app ZIP.')
    archive = release / archive_name
    verifier = (
        sys.executable,
        ROOT / 'scripts/verify_macos_release.py',
        archive,
        checksum,
        release / 'macos-inventory.json',
        release / 'macos-bundle-acceptance.json',
        '--version',
        version,
    )
    run(*verifier)
    image = release / f'DialogueListeningStudio-{version}-macos-arm64.dmg'
    run(
        sys.executable,
        ROOT / 'scripts/build_macos_dmg.py',
        archive,
        checksum,
        image,
        '--version',
        version,
    )
    image_report = image.with_suffix('.json')
    image_sha = digest(image)
    run(
        *verifier,
        '--dmg',
        image,
        '--dmg-sha256',
        image_sha,
        '--dmg-build-report',
        image_report,
        '--report',
        release / 'macos-preview-verification.json',
    )
    with (release / 'SHA256SUMS-DMG.txt').open(
        'x', encoding='ascii', newline='\n'
    ) as checks:
        checks.write(f'{image_sha}  {image.name}\n')
        checks.write(f'{digest(image_report)}  {image_report.name}\n')


def build_job(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    if args.macos_dmg and sys.platform != 'darwin':
        parser.error('--macos-dmg requires an Apple silicon Mac.')
    if sys.platform == 'win32':
        build_root = args.build_root or (default_work_dir() / 'windows')
        release_root = args.release_root or (ROOT / 'release' / 'windows-x64')
        command = [
            'powershell.exe',
            '-NoProfile',
            '-NonInteractive',
            '-ExecutionPolicy',
            'Bypass',
            '-File',
            ROOT / 'packaging/build_windows.ps1',
            '-Python',
            sys.executable,
            '-BuildRoot',
            build_root.resolve(),
            '-ReleaseRoot',
            release_root.resolve(),
        ]
        if args.inno_setup_compiler and args.portable_only:
            parser.error('Choose either --portable-only or --inno-setup-compiler.')
        if args.espeak_payload:
            command.extend(('-EspeakPayload', args.espeak_payload.resolve()))
        if args.model_wheel:
            command.extend(('-ModelWheel', args.model_wheel.resolve()))
        if args.inno_setup_compiler:
            compiler = args.inno_setup_compiler.resolve()
            if not compiler.is_file():
                parser.error(f'Inno Setup compiler not found: {compiler}')
            command.extend(('-InnoSetupCompiler', compiler))
        else:
            command.append('-PortableOnly')
        run(*command)
        return

    if sys.platform not in {'darwin', 'linux'}:
        parser.error('Build on Windows x64, Linux x86_64 or macOS with Apple silicon.')
    if (
        args.portable_only
        or args.inno_setup_compiler
        or args.espeak_payload
        or args.model_wheel
    ):
        parser.error(
            '--portable-only, --inno-setup-compiler, --espeak-payload and --model-wheel are Windows options.'
        )
    env = dict(os.environ, PYTHON=sys.executable)
    if args.build_root:
        env['KOKORO_BUILD_ROOT'] = str(args.build_root.resolve())
    if args.release_root:
        env['KOKORO_RELEASE_ROOT'] = str(args.release_root.resolve())
    if sys.platform == 'linux':
        run('bash', ROOT / 'packaging/linux/build.sh', env=env)
        return
    if args.macos_dmg:
        release = Path(env.get('KOKORO_RELEASE_ROOT') or ROOT / 'release/macos-arm64')
        if not release.is_absolute():
            release = ROOT / release
        if release.exists() and any(release.iterdir()):
            raise ValueError(
                'Select an empty release directory for the Mac ZIP and DMG.'
            )
        env['KOKORO_RELEASE_ROOT'] = str(release)
    run('bash', ROOT / 'packaging/macos/build.sh', env=env)
    if args.macos_dmg:
        project = tomllib.loads((ROOT / 'pyproject.toml').read_text('utf-8'))['project']
        macos_disk_image(release, project['version'])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    jobs = parser.add_subparsers(dest='job', required=True)
    check = jobs.add_parser(
        'check', help='Run Ruff, offline tests and checkpoint checks.'
    )
    interfaces = jobs.add_parser('interfaces', help='Test Qt, FFmpeg and Gradio.')
    workflow = jobs.add_parser('workflow', help='Validate GitHub Actions workflows.')
    verify = jobs.add_parser(
        'verify', help='Run workflow validation and the GitHub test jobs locally.'
    )
    for job in (check, interfaces, workflow, verify):
        job.add_argument('--work-dir', type=Path, help='Override the CI venv parent.')
    for job in (interfaces, verify):
        job.add_argument(
            '--report', type=Path, help='Override the interface JUnit XML path.'
        )

    expressive = jobs.add_parser(
        'expressive', help='Test approved local assets on a native host.'
    )
    expressive.add_argument(
        '--work-dir', type=Path, help='Override the CI venv parent.'
    )
    expressive.add_argument('--runtime-zip', type=Path, required=True)
    expressive.add_argument('--model', type=Path, required=True)
    expressive.add_argument(
        '--report', type=Path, default=LOCAL_CI_DIR / 'expressive-native.xml'
    )

    sources = jobs.add_parser('source-release', help='Make the reviewed source ZIP.')
    sources.add_argument('--release-root', type=Path, default=ROOT / 'release/source')

    signing = jobs.add_parser(
        'windows-signing-input', help='Archive a source-built Windows portable app.'
    )
    signing.add_argument('bundle', type=Path)
    signing.add_argument('--release-root', type=Path, required=True)

    build = jobs.add_parser('build', help='Build the package for the current OS.')
    build.add_argument('--build-root', type=Path, help='Override the build workspace.')
    build.add_argument('--release-root', type=Path, help='Override the output folder.')
    build.add_argument(
        '--macos-dmg',
        action='store_true',
        help='Build and verify a DMG beside the accepted macOS app ZIP.',
    )
    build.add_argument(
        '--inno-setup-compiler', type=Path, help='Path to ISCC.exe (Windows).'
    )
    build.add_argument(
        '--portable-only', action='store_true', help='Build portable Windows (default).'
    )
    build.add_argument(
        '--espeak-payload',
        type=Path,
        help='Use a verified Windows eSpeak source build.',
    )
    build.add_argument(
        '--model-wheel',
        type=Path,
        help='Use the pinned local spaCy model wheel (Windows).',
    )
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 11):
        parser.error('Use Python 3.11 to run this script.')

    try:
        if args.job == 'build':
            build_job(args, build)
        elif args.job == 'expressive':
            expressive_job(args)
        elif args.job == 'source-release':
            source_release(args.release_root.resolve())
        elif args.job == 'windows-signing-input':
            windows_signing_input(args.bundle.resolve(), args.release_root.resolve())
        else:
            selected = (
                ('workflow', 'check', 'interfaces')
                if args.job == 'verify'
                else (args.job,)
            )
            result = 0
            for job in selected:
                try:
                    test_job(job, args.work_dir, getattr(args, 'report', None))
                except subprocess.CalledProcessError as error:
                    print(
                        f'{job} exited with status {error.returncode}', file=sys.stderr
                    )
                    result = result or error.returncode
            return result
    except subprocess.CalledProcessError as error:
        return error.returncode
    except (OSError, ValueError) as error:
        print(f'CI could not run: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
