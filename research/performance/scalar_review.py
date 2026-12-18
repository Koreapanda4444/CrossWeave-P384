"""Capture exact binaries, compiler flags and selected disassembly for manual review."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import hashlib
import pathlib
import re
import subprocess
import time
from research.common import exact_records as evidence
SYMBOLS=('cw_local','cw_lane_update','cw_round','cw_permute','cw_initialize','cw_finalize','crossweave_encrypt','crossweave_decrypt','cw_validate_aead','cw_clean')


def capture(build):
    archive=build/'libcrossweave.a';raw=subprocess.check_output(['objdump','-dr',str(_command_arg(archive))],text=True)
    _relocate(build / 'phase2-disassembly.txt').write_text(raw)
    functions={};name=None
    for line in raw.splitlines():
        m=re.match(r'^[0-9a-f]+ <([^>]+)>:',line)
        if m:name=m[1];functions[name]=[]
        elif name:functions[name].append(line)
    flags=_relocate(build / 'CMakeFiles/crossweave.dir/flags.make').read_text()
    cache=_relocate(build / 'CMakeCache.txt').read_text();compiler=re.search(r'^CMAKE_C_COMPILER:(?:FILEPATH|STRING)=(.+)$',cache,re.M)[1]
    version=subprocess.check_output([compiler,'--version'],text=True).splitlines()[0]
    selected={name:dict(present=name in functions,branch_lines=[line.strip() for line in functions.get(name,[]) if re.search(r'\s+j[a-z]+\s',line)],call_relocations=[line.strip() for line in functions.get(name,[]) if 'R_X86_64_PLT32' in line]) for name in SYMBOLS}
    launcher=_relocate(pathlib.Path(compiler)).read_bytes()
    launcher_text=launcher.decode() if launcher.startswith(b'#!') else None
    return dict(compiler=version, compiler_launcher_text=launcher_text, flags=flags, archive_sha256=hashlib.sha256(_relocate(archive).read_bytes()).hexdigest(), disassembly_sha256=hashlib.sha256(raw.encode()).hexdigest(), selected=selected, crypto_memcmp_reference='CRYPTO_memcmp' in raw, openssl_cleanse_reference='OPENSSL_cleanse' in raw, disassembly_location=str(_command_arg(build / 'phase2-disassembly.txt')))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--builds',type=pathlib.Path,nargs='+',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();begun=time.monotonic()
    rows=[capture(b.resolve()) for b in a.builds]
    assert all(r['crypto_memcmp_reference'] and r['openssl_cleanse_reference'] for r in rows)
    manifest=dict(input_model='manual compiled-code audit, Linux x86-64 Release; fixed source and actual object bytes',planned_count=len(rows),options=dict(symbols=SYMBOLS,tool='objdump -dr'))
    r=evidence.record('phase2-compiled-code-review',manifest,dict(builds=rows),begun,limitations=['Selected functions only; OpenSSL implementation, OS and microarchitecture not formally audited','Manual branch/address review is not a constant-time proof; Windows/macOS generated code not inspected'])
    evidence.save(a.output,r);print('captured',len(rows),'compiler builds')
