"""Verify the signed Windows portable ZIP against its trusted signing input."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

from inventory_windows import ROOT, digest, inventory

EXE_NAME = 'KokoroListeningStudio.exe'
PRODUCT_NAME = 'Dialogue Listening Studio'
AUTHENTICODE = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$path = $env:DLS_RELEASE_VERIFY_EXE
$signature = Get-AuthenticodeSignature -LiteralPath $path
$version = (Get-Item -LiteralPath $path).VersionInfo
[pscustomobject]@{
    status = $signature.Status.ToString()
    signature_type = $signature.SignatureType.ToString()
    signer = $signature.SignerCertificate.Subject
    thumbprint = $signature.SignerCertificate.Thumbprint
    timestamp_signer = $signature.TimeStamperCertificate.Subject
    product = $version.ProductName
    version = $version.ProductVersion
} | ConvertTo-Json -Compress
"""


def verify_signing_changes(original: dict, result: dict) -> None:
    before = {item['path']: item['sha256'] for item in original['files']}
    after = {item['path']: item['sha256'] for item in result['files']}
    if before.keys() != after.keys():
        raise ValueError('Signing changed the set of files in the portable ZIP.')
    changed = sorted(name for name in before if before[name] != after[name])
    if changed != [EXE_NAME]:
        summary = ', '.join(changed[:5]) or 'no files'
        raise ValueError(f'Expected only {EXE_NAME} to change. Changed: {summary}.')


def read_executable_info(exe: Path) -> dict:
    output = subprocess.check_output(
        [
            'powershell.exe',
            '-NoProfile',
            '-NonInteractive',
            '-Command',
            AUTHENTICODE,
        ],
        env={**os.environ, 'DLS_RELEASE_VERIFY_EXE': str(exe)},
        encoding='utf-8',
        timeout=60,
    )
    return json.loads(output)


def verify_authenticode(exe: Path, version: str, thumbprint: str) -> dict:
    signature = read_executable_info(exe)
    if signature['status'] != 'Valid' or signature['signature_type'] != 'Authenticode':
        raise ValueError(
            f'Expected valid embedded Authenticode: {signature["status"]}.'
        )
    if signature['thumbprint'] != thumbprint:
        raise ValueError(
            'The signing certificate does not match the approved thumbprint.'
        )
    if not signature['timestamp_signer']:
        raise ValueError('The Authenticode signature has no timestamp certificate.')
    if signature['product'] != PRODUCT_NAME or signature['version'] != version:
        raise ValueError('The signed executable product name or version differs.')
    return signature


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('unsigned_zip', type=Path)
    parser.add_argument('unsigned_sha256')
    parser.add_argument('signed_zip', type=Path)
    parser.add_argument('output', type=Path, help='New JSON inventory file.')
    parser.add_argument('--version', required=True)
    parser.add_argument('--signer-thumbprint', required=True)
    args = parser.parse_args()
    if sys.platform != 'win32':
        parser.error('Run Authenticode verification on Windows.')
    thumbprint = ''.join(args.signer_thumbprint.split()).upper()
    if not re.fullmatch(r'[0-9A-F]{40}', thumbprint):
        parser.error('Provide the approved Windows certificate thumbprint.')

    try:
        original = inventory(args.unsigned_zip, args.unsigned_sha256)
        report = inventory(args.signed_zip, digest(args.signed_zip))
        verify_signing_changes(original, report)
        exe_entry = next(item for item in report['files'] if item['path'] == EXE_NAME)
        with tempfile.TemporaryDirectory(prefix='dls-signature-') as folder:
            exe = Path(folder) / EXE_NAME
            with (
                ZipFile(args.signed_zip) as bundle,
                bundle.open(ROOT + EXE_NAME) as source,
                exe.open('wb') as target,
            ):
                shutil.copyfileobj(source, target)
            if digest(exe) != exe_entry['sha256']:
                raise ValueError(
                    'The executable differs from the signed ZIP inventory.'
                )
            signature = verify_authenticode(exe, args.version, thumbprint)
        report['signing_input_sha256'] = original['archive_sha256']
        report['authenticode'] = signature
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')
    print(f'{report["archive_sha256"]}  {report["archive"]}')


if __name__ == '__main__':
    main()
