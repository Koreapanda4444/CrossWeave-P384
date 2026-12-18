"""Reject untrusted SAT witnesses unless pair, condition and both oracles agree."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import argparse
import json
import pathlib
from research.common import exact_records as evidence
from research.structural import bitvectors as model


def state_hex(value):
    if not isinstance(value,str):
        raise ValueError('state must be hex string')
    result=bytes.fromhex(value)
    if len(result)!=48:
        raise ValueError('state length')
    return result


def replay(witness, worker):
    if witness.get('input_model') != 'xor_pair':
        raise ValueError('unsupported input model')
    start,count=witness['round_start'],witness['round_count']
    model.interval(start,count)
    delta=state_hex(witness['delta_hex'])
    x,xp=map(state_hex,(witness['input_hex'],witness['input_prime_hex']))
    y,yp=map(state_hex,(witness['output_hex'],witness['output_prime_hex']))
    if bytes(a ^ b for a,b in zip(x,xp))!=delta:
        raise ValueError('input XOR constraint')
    expected=[evidence.oracle(s,start,count) for s in (x,xp)]
    if [y,yp]!=expected or evidence.c_batch(worker,[x,xp],start,count)!=expected:
        raise ValueError('output replay mismatch')
    condition=witness['condition']
    diff=int.from_bytes(y,'little') ^ int.from_bytes(yp,'little')
    if condition.get('kind')=='hamming_weight_le':
        bound=condition['bound']
        if type(bound) is not int or not 0<=bound<=384 or diff.bit_count()>bound:
            raise ValueError('witness Hamming-weight condition')
        observed=dict(hamming_weight=diff.bit_count())
    elif condition.get('kind')=='output_xor_bit':
        bit,value=condition['bit'],condition['value']
        if type(bit) is not int or not 0<=bit<384 or type(value) is not int or value not in (0,1):
            raise ValueError('bit condition range')
        actual=(diff>>bit)&1
        if actual!=value:
            raise ValueError('witness does not satisfy query')
        observed=dict(observed_bit=actual)
    else:
        raise ValueError('unsupported witness condition')
    return dict(status='accepted',round_start=start,round_count=count,**observed,
                independent_python=True,production_c=True)



if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('witness',type=pathlib.Path)
    a=p.parse_args();print(json.dumps(replay(json.loads(_relocate(a.witness).read_text()), a.worker.resolve())))
