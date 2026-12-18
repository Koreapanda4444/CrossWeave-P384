"""Actual feedback/coalescence and P12/P16 prefix relations, independent C/Python."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import argparse
import hashlib
import json
import pathlib
import time
from research.common import exact_records as evidence


def full_transition(state,ciphertext):
    if len(state)!=48 or len(ciphertext)!=16:raise ValueError('full block')
    value=bytearray(state);value[:16]=ciphertext;value[47]^=0x21;return bytes(value)


def tail_transition(state,ciphertext):
    n=len(ciphertext)
    if len(state)!=48 or not 0<=n<16:raise ValueError('tail')
    value=bytearray(state);value[:n]=ciphertext;value[n]^=0x80;value[47]^=0x22;return bytes(value)


def run(worker):
    begun=time.monotonic();count=0;witnesses=[]
    states=evidence.states()
    # Q is exactly r12..15, with original constants and schedule.
    p12=evidence.c_batch(worker,states,0,12);p16=evidence.c_batch(worker,states,0,16)
    assert evidence.c_batch(worker,p12,12,4)==p16
    assert evidence.c_batch(worker,p16,12,4,True)==p12
    assert evidence.c_batch(worker,evidence.c_batch(worker,states,0,12,True),0,16)==evidence.c_batch(worker,states,12,4)
    for x,y in zip(states,p16):assert evidence.oracle(x,0,16)==y
    count+=3*len(states)
    cipher=hashlib.shake_256(b'CrossWeave/phase2/coalescence-cipher').digest(16)
    for i,s in enumerate(states):
        same=bytearray(s);same[0]^=1
        different=bytearray(s);different[16]^=1
        values=[full_transition(x,cipher) for x in (s,bytes(same),bytes(different))]
        out=evidence.c_batch(worker,values,0,12)
        assert out[0]==out[1] and out[0]!=out[2]
        assert all(evidence.oracle(x,0,12)==y for x,y in zip(values,out))
        count+=3
        for n in range(16):
            a=bytearray(s);b=bytearray(s)
            if n:a[0]^=1
            b[n]^=1
            values=[tail_transition(x,cipher[:n]) for x in (s,bytes(a),bytes(b))]
            out=evidence.c_batch(worker,values,0,12)
            assert out[0]==out[1] and out[0]!=out[2]
            assert all(evidence.oracle(x,0,12)==y for x,y in zip(values,out))
            count+=3
        if i==0:witnesses.append(dict(full_state=s.hex(),overwritten_rate_variant=bytes(same).hex(),different_capacity_variant=bytes(different).hex(),ciphertext=cipher.hex()))
    manifest=dict(input_model='free internal state; exact complete/tail ciphertext assignment and domain bytes; not a chosen-state attacker',planned_count=count,options=dict(tail_lengths=list(range(16)),prefix_rounds=12,suffix_start=12,suffix_count=4))
    return evidence.record('phase2-feedback-prefix',manifest,dict(checked_states=count,full_and_tail_coalescence=True,prefix_composition=True,witnesses=witnesses),begun,
        limitations=['Coalescence follows iff equal surviving coordinates by permutation bijectivity; different tail lengths need separate analysis',
                     'Internal state examples establish transition properties, not that an attacker can arrange a hidden capacity collision'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args()
    r=run(evidence.executable(a.build_dir,'permutation_worker'));evidence.save(a.output,r);print(r['status'],r['completed_count'])
