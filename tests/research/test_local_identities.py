"""Universal local MSB identities, real-width boundaries and reduced exact carry tests."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
from fractions import Fraction
from itertools import product
import pathlib
import time
import z3
from research.algebraic import carry_dp as carry_dp
from research.common import exact_records as evidence
from research.structural import bitvectors as model


def run():
    begun=time.monotonic();queries=0;boundary=0
    a,b=z3.BitVecs('a b',64);msb=z3.BitVecVal(1<<63,64)
    values=(0,1,(1<<63)-1,1<<63,(1<<64)-1,(1<<45)-(1<<28))
    for r in range(16):
        for i in range(6):
            alpha,beta=(7*i+3*r)%63+1,(13*i+5*r)%63+1
            base=model.local(a,b,r,i)
            left=model.local(a ^ msb,b,r,i) ^ base
            right=model.local(a,b ^ msb,r,i) ^ base
            ea=z3.RotateLeft(msb,alpha) ^ msb ^ (msb & z3.RotateLeft(b,11))
            eb=z3.RotateLeft(msb,beta) ^ msb ^ (a & z3.RotateLeft(msb,11))
            solver=z3.Solver();solver.set(timeout=2000,random_seed=0)
            solver.add(z3.Or(left != ea,right != eb))
            verdict=solver.check();queries+=1
            if verdict != z3.unsat:
                raise AssertionError(f'local identity {r}/{i}: {verdict}; {solver.reason_unknown()}')
            for av,bv in product(values,repeat=2):
                f=evidence.reference.f;rol=evidence.reference.rol;m=1<<63
                assert f(av^m,bv,r,i)^f(av,bv,r,i) == rol(m,alpha)^m^(m&rol(bv,11))
                assert f(av,bv^m,r,i)^f(av,bv,r,i) == rol(m,beta)^m^(av&rol(m,11))
                boundary+=1
    reduced=[]
    for a0,b0,c0 in product((0,1),repeat=3):
        initial=(a0,b0,c0,c0)
        dp=carry_dp.count_window(initial,start=0,stop=5,z_bit=1,b_bit=2,a_bit=3)
        brute=carry_dp.brute_window(initial)
        assert dp['histogram']==brute
        reduced.append(dict(initial=initial,enumerated_inputs=8**5,probability=str(_command_arg(carry_dp.probability(dp,lambda a,b,c,z:a ^ b ^ (z & c))))))
    # Exact same shared bit e in two events: Pr(E and E)=1/2, not (1/2)^2.
    # In the actual reduced adder joint table, shared y also prevents a product model.
    witness=None
    for row in reduced:
        dp=carry_dp.count_window(tuple(row['initial']),start=0,stop=5,z_bit=1,b_bit=2,a_bit=3)
        pa=carry_dp.probability(dp,lambda a,b,c,z:b)
        pz=carry_dp.probability(dp,lambda a,b,c,z:c)
        paz=carry_dp.probability(dp,lambda a,b,c,z:b & c)
        if paz != pa*pz:
            witness=dict(initial=row['initial'],Pr_B=str(_command_arg(pa)),Pr_C=str(_command_arg(pz)),Pr_BC=str(_command_arg(paz)),independent_product=str(_command_arg(pa*pz)));break
    assert witness is not None
    manifest=dict(input_model='shared BV64 a,b; reduced 5-bit three-word exhaustive carry validation',
                  dataset_id='local-carry-v1',round_start=None,round_count=None,planned_count=96+8,
                  options=dict(timeout_ms=2000,random_seed=0,reduced_width=5,reduced_positions=dict(Z=1,B=2,A=3,C=5)))
    return evidence.record('phase2-shared-local',manifest,dict(local_unsat=queries,boundary_pairs=boundary,
                reduced_conditions=reduced,reduced_assignments=8*8**5,dependence_counterexample=witness),begun,
                queries=queries,solver=z3.get_full_version(),limitations=['Each UNSAT applies only to the stated one-update MSB identity',
                'Reduced-width counts validate the automaton, not 64-bit probabilities; full P2 certification is separate'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    d=run();evidence.save(a.output,d);print('phase2 local:',d['status'],d['counts_or_witness']['local_unsat'])
