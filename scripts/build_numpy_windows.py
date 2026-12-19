"""Build the reviewed Windows NumPy wheel against the system C++ runtime."""

import argparse
import base64
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pefile
from build_espeak_windows import digest

VERSION = '2.4.6'
SOURCE_WHEEL = f'numpy-{VERSION}-cp311-cp311-win_amd64.whl'
SOURCE_SHA256 = '1e254a00cdf42b1e4d5b3d68d33af63268d41340d8885df2ab6470f2e1500147'
LOCAL_WHEEL = f'numpy-{VERSION}-1klssystemcrt-cp311-cp311-win_amd64.whl'
DIST_INFO = f'numpy-{VERSION}.dist-info'
ALIAS = b'msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll'
SYSTEM_CRT = b'msvcp140.dll'
IMPORTERS = {
    'numpy/_core/_multiarray_umath.cp311-win_amd64.pyd',
    'numpy/fft/_pocketfft_umath.cp311-win_amd64.pyd',
}
CRT_FILE = f'numpy.libs/{ALIAS.decode("ascii")}'
IMPORT_DIRECTORIES = {
    pefile.DIRECTORY_ENTRY[f'IMAGE_DIRECTORY_ENTRY_{name}']: f'DIRECTORY_ENTRY_{name}'
    for name in ('IMPORT', 'DELAY_IMPORT')
}


def import_entries(pe: pefile.PE):
    pe.parse_data_directories(list(IMPORT_DIRECTORIES))
    for table in IMPORT_DIRECTORIES.values():
        for entry in getattr(pe, table, []):
            yield table, entry


def retarget_imports(name: str, data: bytes) -> bytes:
    with pefile.PE(data=data, fast_load=True) as pe:
        imports = list(import_entries(pe))
        matches = [(table, entry) for table, entry in imports if entry.dll == ALIAS]
        if not matches and name not in IMPORTERS:
            return data
        if name not in IMPORTERS or len(matches) != 1:
            raise ValueError(f'Unexpected Visual C++ dependency in {name}')
        table, entry = matches[0]
        if (
            table != 'DIRECTORY_ENTRY_IMPORT'
            or pe.OPTIONAL_HEADER.DATA_DIRECTORY[4].Size
        ):
            raise ValueError(
                f'Expected an unsigned NumPy extension with a regular import in {name}'
            )
        offset = pe.get_offset_from_rva(entry.struct.Name)
        if data[offset : offset + len(ALIAS) + 1] != ALIAS + b'\0':
            raise ValueError(f'Unexpected import string in {name}')
        for section in pe.sections:
            start = section.PointerToRawData
            end = start + section.SizeOfRawData
            if start <= offset < end and section.Characteristics & 0x20000000:
                raise ValueError(f'Import string is in an executable section of {name}')

    replacement = SYSTEM_CRT.ljust(len(ALIAS), b'\0')
    modified = data[:offset] + replacement + data[offset + len(ALIAS) :]
    expected = Counter(
        (table, SYSTEM_CRT if row.dll == ALIAS else row.dll, import_symbols(row))
        for table, row in imports
    )
    with pefile.PE(data=modified, fast_load=True) as pe:
        observed = Counter(
            (table, row.dll, import_symbols(row)) for table, row in import_entries(pe)
        )
    if observed != expected:
        raise ValueError(f'NumPy imports changed beyond the CRT name in {name}')
    return modified


def import_symbols(entry):
    return tuple((symbol.name, symbol.ordinal) for symbol in entry.imports)


def build(source: Path, destination: Path) -> None:
    if source.name != SOURCE_WHEEL or digest(source) != SOURCE_SHA256:
        raise ValueError('Expected the reviewed NumPy 2.4.6 Windows x64 wheel.')
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as temporary:
        draft = Path(temporary)
        write_wheel(source, draft)
        for path in draft.iterdir():
            path.replace(destination / path.name)


def write_wheel(source: Path, destination: Path) -> None:
    target = destination / LOCAL_WHEEL
    record_path = f'{DIST_INFO}/RECORD'
    rows = []
    changed = {}
    libraries = {}

    with ZipFile(source) as original, ZipFile(target, 'x') as output:
        for name in original.namelist():
            if name.endswith('/') or name in (record_path, CRT_FILE):
                continue
            data = original.read(name)
            if name.endswith(('.pyd', '.dll')):
                data = retarget_imports(name, data)
                if name in IMPORTERS:
                    changed[name] = hashlib.sha256(data).hexdigest()
                elif name.startswith('numpy.libs/'):
                    libraries[name] = hashlib.sha256(data).hexdigest()
            if name == f'{DIST_INFO}/WHEEL':
                data = data.rstrip(b'\n') + b'\nBuild: 1klssystemcrt\n'
            record_hash = base64.urlsafe_b64encode(hashlib.sha256(data).digest())
            rows.append(
                (name, f'sha256={record_hash.decode("ascii").rstrip("=")}', len(data))
            )
            output.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
        if changed.keys() != IMPORTERS:
            raise ValueError('A reviewed NumPy extension is missing.')
        record = io.StringIO(newline='')
        csv.writer(record, lineterminator='\n').writerows(
            [*rows, (record_path, '', '')]
        )
        output.writestr(ZipInfo(record_path), record.getvalue())

    report = {
        'source': SOURCE_WHEEL,
        'source_sha256': SOURCE_SHA256,
        'wheel': LOCAL_WHEEL,
        'wheel_sha256': digest(target),
        'removed': CRT_FILE,
        'system_runtime': SYSTEM_CRT.decode('ascii'),
        'changed_importers': changed,
        'unchanged_libraries': libraries,
    }
    (destination / 'NUMPY-BUILD-INFO.json').write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n'
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    build(args.source, args.destination)
