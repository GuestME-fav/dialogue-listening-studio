"""Run repository checks and publish a short summary when invoked by GitHub Actions."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_PATHS = ('src', 'tests', 'scripts', 'desktop.py', 'app.py')
CHECKPOINT_LABELS = (
    '# Checkpoint',
    'Đã làm · ',
    'Kết quả · ',
    'Tiếp theo · ',
    'Goal · ',
    'Lịch sử · ',
)


def check_checkpoint() -> bool:
    path = ROOT / 'CHECKPOINT.md'
    if path.is_file():
        lines = path.read_text(encoding='utf-8').splitlines()
        if (
            len(lines) >= 6
            and lines[0] == CHECKPOINT_LABELS[0]
            and all(
                line.startswith(label) and line[len(label) :].strip()
                for line, label in zip(lines[1:6], CHECKPOINT_LABELS[1:], strict=True)
            )
        ):
            return True
    print(
        'CHECKPOINT.md phải có đủ sáu dòng đầu theo hướng dẫn trong AGENTS.md.',
        flush=True,
    )
    return False


def main() -> int:
    lint_format = 'github' if os.getenv('GITHUB_ACTIONS') == 'true' else 'concise'
    checks = [
        ('Ruff lint', ('ruff', 'check', '--output-format', lint_format, *SOURCE_PATHS)),
        ('Ruff format', ('ruff', 'format', '--check', *SOURCE_PATHS)),
        ('pytest offline', ('pytest', '-q')),
    ]
    results = []
    for label, arguments in checks:
        print(f'\n{label}', flush=True)
        completed = subprocess.run(
            [sys.executable, '-m', *arguments], cwd=ROOT, check=False
        )
        results.append((label, completed.returncode == 0))
    results.append(('Checkpoint', check_checkpoint()))

    summary_lines = ['## Repository checks']
    summary_lines.extend(
        f'- {label} · {"passed" if passed else "failed"}' for label, passed in results
    )
    summary = '\n'.join(summary_lines) + '\n'
    print(summary)
    if summary_path := os.getenv('GITHUB_STEP_SUMMARY'):
        with Path(summary_path).open('a', encoding='utf-8') as stream:
            stream.write(summary)
    return 0 if all(passed for _, passed in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
