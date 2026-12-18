"""Exact shared-input local XOR relations, with independent small-width checks."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from itertools import product
from pysat.solvers import Solver
from research.algebraic import model_counting as counting
from research.structural import dag as dag
from research.common import structure_records as evidence


def relation(width,r,i,da,db):
    g=dag.DAG(width);s=g.state();a,b=s[:2]
    ap=[g.xor(x,(da>>j)&1) for j,x in enumerate(a)];bp=[g.xor(x,(db>>j)&1) for j,x in enumerate(b)]
    diff=[g.xor(x,y) for x,y in zip(g.local(a,b,r,i),g.local(ap,bp,r,i))]
    return g,diff


def local_integer(a,b,r,i,width):
    mask=(1<<width)-1
    def rol(x,n):
        n%=width
        return ((x<<n)|(x>>(width-n)))&mask if n else x
    return rol(a,(7*i+3*r)%63+1)^rol(b,(13*i+5*r)%63+1)^(a&rol(b,11))^((a+b)&mask)


def run():
    rec=evidence.Record('exact-local-xor-relations',dict(planned_count=3*4096+96,input_model='shared local a,b; reduced width6 exhaustive, normative width64 MSB relations'))
    checked=0
    for r,i,da,db in [(0,0,33,12),(7,4,17,35),(15,5,63,1)]:
        g,roots=relation(6,r,i,da,db);cnf,_=counting.encode(g,roots)
        with Solver(name='m22',bootstrap_with=cnf) as solver:
            for a,b in product(range(64),repeat=2):
                expected=local_integer(a,b,r,i,6)^local_integer(a^da,b^db,r,i,6)
                values=g.evaluate(a|(b<<6));assert sum(values[x]<<j for j,x in enumerate(roots))==expected
                assumptions=[(g.inputs[j]+1)*(1 if ((a|(b<<6))>>j)&1 else -1) for j in range(12)]
                assert solver.solve(assumptions=assumptions)
                model=set(solver.get_model());assert sum(int(x+1 in model)<<j for j,x in enumerate(roots))==expected
                checked+=1
    proofs=[]
    for r,i in product(range(16),range(6)):
        g=dag.DAG();a,b=g.state()[:2];m=[0]*63+[1]
        base=g.local(a,b,r,i)
        ap=[g.xor(x,y) for x,y in zip(a,m)];bp=[g.xor(x,y) for x,y in zip(b,m)]
        da=[g.xor(x,y) for x,y in zip(base,g.local(ap,b,r,i))]
        db=[g.xor(x,y) for x,y in zip(base,g.local(a,bp,r,i))]
        ea=[g.xor(x,y,g.land(z,t)) for x,y,z,t in zip(g.rol(m,(7*i+3*r)%63+1),m,m,g.rol(b,11))]
        eb=[g.xor(x,y,g.land(z,t)) for x,y,z,t in zip(g.rol(m,(13*i+5*r)%63+1),m,a,g.rol(m,11))]
        bad=[g.xor(x,y) for x,y in zip(da+db,ea+eb)];cnf,_=counting.encode(g,bad)
        with Solver(name='m22',bootstrap_with=cnf+[[x+1 for x in bad]]) as solver:assert solver.solve() is False
        proofs.append(dict(round=r,lane=i,verdict='unsat',independent_proof_checked=False))
    shared=counting.shared_carry((0,0,0,0),0,4,1,2,3);h=shared['histogram'];den=shared['denominator']
    pb=sum(v for (a,b,c,z),v in h.items() if b);pc=sum(v for (a,b,c,z),v in h.items() if c);pbc=sum(v for (a,b,c,z),v in h.items() if b and c)
    assert pbc*den!=pb*pc
    return rec.finish(dict(result_kind='exact_identity',completed_count=checked+96,exhaustive_local_pairs=checked,
                          normative_msb_unsat=proofs,dependence_negative_control=dict(B=pb,C=pc,BC=pbc,denominator=den),
                          p2_regression=counting.shared_carry((0,0,0,0))['probability'],
                          limitations=['Local uniformity is not assumed under trail conditioning','Single-solver UNSAT, no independent proof certificate']))


if __name__=='__main__':
    d=run();evidence.save('research/results/phase3/local-relations.json',d);print(d['completed_count'])
