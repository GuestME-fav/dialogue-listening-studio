import importlib
from pathlib import Path
from zipfile import ZipFile


def test_source_release_includes_uppercase_notice(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root / 'scripts'))
    ci = importlib.import_module('ci')
    notice = 'packaging/windows-notices/Mesa/LLVM-3.6.2-LICENSE.TXT'

    ci.source_release(tmp_path)

    (archive_path,) = tmp_path.glob('*.zip')
    with ZipFile(archive_path) as archive:
        assert (
            archive.read(f'{archive_path.stem}/{notice}')
            == (root / notice).read_bytes()
        )
