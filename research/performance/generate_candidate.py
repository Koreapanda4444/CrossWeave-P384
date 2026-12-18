"""Deterministic constant-rotation scalar candidate, preserving cleanup calls."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import argparse
import pathlib


def generate(root):
    source=_relocate(root / 'research/performance/baseline_p384.c').read_text()
    names=[f's[{i}]' for i in range(6)];lines=['/* Generated constant-round implementation; see research generator. */',
        'static void fixed_updates(uint64_t s[6], unsigned r) {', '    switch(r) {']
    for r in range(16):
        lines += [f'    case {r}: {{']
        for i in (0,2,4,1,3,5):
            x=names[(i+1)%6];y=names[(i+3)%6];alpha=(7*i+3*r)%63+1;beta=(13*i+5*r)%63+1
            lines.append(f'        {names[i]} ^= cw_rol({x},{alpha}) ^ cw_rol({y},{beta}) ^ ({x}&cw_rol({y},11)) ^ ({x}+{y});')
        lines += ['        return;', '    }']
    lines += ['    default: cw_updates(s,r); return;', '    }', '}','']
    source=source.replace('void cw_permute(uint8_t bytes[48], unsigned rounds) {','\n'.join(lines)+'\nvoid cw_permute(uint8_t bytes[48], unsigned rounds) {')
    source=source.replace('    for(unsigned r=0;r<rounds;++r) cw_round(s,r);',
        '''    for(unsigned r=0;r<rounds;++r) {
        uint64_t t[6];
        fixed_updates(s,r);s[0]^=cw_rc[r][0];s[3]^=cw_rc[r][1];
        t[0]=cw_rol(s[2],1);t[1]=cw_rol(s[5],7);t[2]=cw_rol(s[1],19);
        t[3]=cw_rol(s[4],31);t[4]=cw_rol(s[0],43);t[5]=cw_rol(s[3],57);
        for(unsigned i=0;i<6;++i)s[i]=t[i];
        cw_clean(t,sizeof t);
    }''')
    return source


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    root=_REPO_ROOT;target=_REPO_ROOT / 'research/performance/fixed_candidate.c';text=generate(root)
    if a.check:assert _relocate(target).read_text()==text,'generated candidate differs'
    else:_relocate(target).write_text(text)
