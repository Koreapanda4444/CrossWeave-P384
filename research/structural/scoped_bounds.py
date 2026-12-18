"""Exhaustive original-state subspaces; no unconstrained full-domain bound."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
from collections import Counter
from fractions import Fraction
import pathlib
import subprocess
import sys
from research.structural import dag_constraints as constraints
from research.common import structure_records as evidence
from research.structural import trajectory_witness as witness

from tests import reference as reference


def run(worker):
    manifest=dict(input_model='original X low12 bits free, all other bits zero; independent C/Python complete enumeration',free_bits=list(range(12)),
                  deltas=[383,0,1,2],rounds=[12,16],bound=64,planned_count=8*4096)
    rec=evidence.Record('scoped-long-round-counts',manifest,[worker]);rows=[]
    inputs=[i.to_bytes(48,'little') for i in range(4096)]
    for rounds in manifest['rounds']:
        a=subprocess.check_output([str(_command_arg(worker)),'0',str(_command_arg(rounds)),'0'],input=b''.join(inputs),timeout=15)
        for bit in manifest['deltas']:
            prime=[(i^(1<<bit)).to_bytes(48,'little') for i in range(4096)]
            b=subprocess.check_output([str(_command_arg(worker)),'0',str(_command_arg(rounds)),'0'],input=b''.join(prime),timeout=15)
            hist=Counter();minimum=(385,None)
            for i,(x,xp) in enumerate(zip(inputs,prime)):
                aa=reference.lanes(x);bb=reference.lanes(xp)
                for r in range(rounds):aa=reference.round_state(aa,r);bb=reference.round_state(bb,r)
                py=reference.serialize(aa);pp=reference.serialize(bb)
                assert py==a[48*i:48*i+48] and pp==b[48*i:48*i+48]
                hw=(int.from_bytes(py,'little')^int.from_bytes(pp,'little')).bit_count();hist[hw]+=1
                if hw<minimum[0]:minimum=(hw,i)
            true=sum(v for hw,v in hist.items() if hw<=64);den=1<<384
            rows.append(dict(delta_bit=bit,round_count=rounds,subspace_size=4096,matching_count=true,
                             conditional_probability=str(_command_arg(Fraction(true,4096))),minimum_hw_within_subspace=minimum[0],
                             full_domain_lower=str(_command_arg(Fraction(true,den))),full_domain_upper=str(_command_arg(Fraction(den-(4096-true),den))),
                             unclassified_full_domain_numerator=den-4096,full_domain_denominator=den,
                             histogram=dict(sorted(hist.items())),minimum_example=witness.create(minimum[1],1<<bit,0,rounds,minimum[0],worker)))
    return rec.finish(dict(result_kind='exact_count',completed_count=8*4096,conditions=rows,
                          global_algebraic_lower_hw=1,algebraic_scope='Every nonzero input difference and every interval: each XOR lane update, RC injection, permutation and rotation is bijective.',
                          limitations=['Subspace minimum is not the global minimum','The almost-unit full-domain upper bounds are formally valid but cryptographically uninformative','No maximum full differential/hull probability follows','Counts are exact finite enumeration with full independent Python/C agreement']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();d=run(a.worker.resolve());evidence.save(a.output,d);print([(r['delta_bit'],r['round_count'],r['minimum_hw_within_subspace']) for r in d['conditions']])
