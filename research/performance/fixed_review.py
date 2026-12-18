"""Collect actual objects and record the limited generated-code review scope."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import json
import pathlib
import re
import subprocess
from research.common import structure_records as evidence


def symbols(path):
    lines=subprocess.check_output(['nm','-g','--defined-only',str(_command_arg(path))],text=True).splitlines()
    return sorted({line.split()[-1] for line in lines if re.match(r'^\s*[0-9a-fA-F]+\s+[A-Z]\s+\S+$',line)})


def run(gcc_build,clang_build):
    artifacts={}
    for name,build in [('GCC',gcc_build),('Clang',clang_build)]:
        obj=build/'CMakeFiles/fixed_candidate.dir/fixed_candidate.c.o'
        text=subprocess.check_output(['objdump','-dr',str(_command_arg(obj))],text=True)
        out=build/'fixed-candidate-review.asm';_relocate(out).write_text(text)
        functions=re.findall(r'^\s*[0-9a-f]+ <([^>]+)>:',text,re.M)
        assert 'cw_permute' in functions and 'cw_round' in functions and 'cw_clean' in text
        artifacts[name]=dict(object_sha256=evidence.sha(obj), disassembly_sha256=evidence.sha(out), functions=functions, flags=_relocate(obj.parent / 'flags.make').read_text(), cleanup_relocations=len(re.findall('\\bcw_clean\\b', text)), target_note='GCC default target' if name == 'GCC' else 'Clang22.1.8 bundledZig0.17.1 reported native target')
    base=gcc_build/'libfixed_baseline.a';candidate=gcc_build/'libfixed_candidate.a'
    assert symbols(base)==symbols(candidate)
    baseline=json.loads(_relocate(gcc_build / 'phase3-cost-baseline.json').read_text());new=json.loads(_relocate(gcc_build / 'candidate-profile.json').read_text())
    fields=['ad_bytes','message_bytes','operation','p12_calls','p16_calls','clean_calls','allocation_calls','free_calls','validation_calls']
    assert len(new['rows'])==8
    for a,b in zip(baseline['rows'],new['rows']):assert all(a[f]==b[f] for f in fields)
    return dict(status='complete',artifacts=artifacts,defined_global_symbols_unchanged=True,cleanup_counts_identical_in_eight_complete_api_conditions=True,
                candidate_profile=new,
                reviewed_source_paths=['fixed_updates public round switch; fixed lane indexes','cw_permute public length/round loop, arithmetic and cleanup','public argument/copy wrapper inherited unchanged'],
                conclusion='No secret-indexed lookup or secret branch identified in the reviewed source/valid generated paths; public round dispatch remains.',
                limitations=['Not a formal constant-time proof','ExternalOpenSSL code, otherCPU/compilers and physical channels not exhaustively reviewed','Fallback private variable-rotation functions remain, controlled by publicr/i'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--gcc-build',type=pathlib.Path,required=True);p.add_argument('--clang-build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    d=run(a.gcc_build.resolve(),a.clang_build.resolve());evidence.save(a.output,d);print(d['status'])
