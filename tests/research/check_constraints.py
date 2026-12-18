
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
import pathlib
import z3
from research.structural import dag_constraints as constraints
from research.common import structure_records as evidence
from research.structural import trajectory_witness as witness
import sys

from research.structural import bitvectors as model


def run(worker):
    rec=evidence.Record('incremental-boolean-contract',dict(planned_count=8,input_model='exact paired 384-bit states; P0/P1 known witnesses'),[worker]);rows=[]
    e=constraints.Exact(1,0,0)
    for bound,expected in [(0,'unsat'),(1,'sat'),(0,'unsat'),(64,'sat')]:
        r=e.solve(bound,2);assert r['verdict']==expected;rows.append(dict(bound=bound,verdict=expected))
        if expected=='sat':witness.create(r['input_value'],1,0,0,bound,worker)
    e.close()
    # Fixed real-width P1 states test both sides of the exact output-HW threshold.
    x=0;delta=1<<383
    aa=model.concrete(bytes(48),0,1);bb=model.concrete(delta.to_bytes(48,'little'),0,1);hw=(int.from_bytes(aa,'little')^int.from_bytes(bb,'little')).bit_count()
    e=constraints.Exact(delta,0,1,max_bound=384)
    for bound,expected in [(hw,'sat'),(hw-1,'unsat'),(hw+1,'sat'),(hw-1,'unsat')]:
        r=e.solve(bound,3,fixed=x);assert r['verdict']==expected;rows.append(dict(bound=bound,verdict=expected,fixed_input=True))
        if expected=='sat':witness.create(x,delta,0,1,bound,worker)
        bx,bxp,by,byp,links=model.paired(delta.to_bytes(48,'little'),0,1)
        s=z3.Solver();s.set(timeout=3000);s.add(*links,*[v==0 for v in bx]);s.add(z3.PbLe([(z3.Extract(j,j,by[i]^byp[i])==1,1) for i in range(6) for j in range(64)],bound))
        assert str(_command_arg(s.check()))==expected
    sizes=dict(variables=e.variables,clauses=e.clauses);e.close()
    return rec.finish(dict(result_kind='exact_identity',completed_count=len(rows),queries=rows,model_size=sizes,
                          limitations=['Known SAT/UNSAT controls validate encoding and assumptions, not longer-round security','No independent UNSAT proof checker']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);a=p.parse_args();d=run(a.worker.resolve());evidence.save('research/results/phase3/constraint-contract.json',d);print(d['queries'])
