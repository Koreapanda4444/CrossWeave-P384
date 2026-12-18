
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
import pathlib
import subprocess
import sys
from pysat.solvers import Solver
from research.structural import p3_decomposition as decomposition
from research.common import structure_records as evidence

from tests import reference as reference


def independent(raw,start,count):
    s=reference.lanes(raw)
    for r in range(start,start+count):s=reference.round_state(s,r)
    return reference.serialize(s)


def run(worker):
    cases=[(0,3,1),(2,4,2),(0,12,6),(0,16,8)]
    rec=evidence.Record('forward-inverse-state-joins',dict(planned_count=4*8,interval_splits=cases,input_model='exact original state pairs, connected through actual inverse interval'),[worker]);rows=[]
    raw=evidence.samples('decomposition-controls',0,16,0,0,8)
    for start,count,split in cases:
        delta=1<<383;g,ends,bad,diff,cnf,top=decomposition.build(delta,start,count,split)
        for j in range(8):
            x=raw[j*48:j*48+48];xp=(int.from_bytes(x,'little')^delta).to_bytes(48,'little')
            c=subprocess.check_output([str(_command_arg(worker)),str(_command_arg(start)),str(_command_arg(count)),'0'],input=x+xp,timeout=5)
            assert c==independent(x,start,count)+independent(xp,start,count)
            value=int.from_bytes(x,'little')|(int.from_bytes(c[:48],'little')<<384)|(int.from_bytes(c[48:],'little')<<768)
            vals=g.evaluate(value);assert not any(vals[n] for n in bad)
        # Force all original and end variables: the joined CNF must accept this real trajectory.
        fixed=[(n+1)*(1 if (value>>a[1])&1 else -1) for n,a in enumerate(g.nodes) if a[0]=='var']
        with Solver(name='m22',bootstrap_with=cnf) as s:assert s.solve(assumptions=fixed)
        rows.append(dict(start=start,count=count,split=split,variables=top,clauses=len(cnf),replayed_pairs=8))
    pair=(17,17^5);other=(19,19^5)
    assert pair[0]^pair[1]==other[0]^other[1] and not decomposition.join_equal(pair,other)
    x=raw[:48];actual=independent(x,12,4);wrong=independent(x,0,4);assert actual!=wrong
    # Incorrect forward/inverse constant index is a real failed join.
    y=reference.lanes(actual)
    for r in reversed(range(4)):y=reference.round_state(y,r,True)
    assert reference.serialize(y)!=x
    return rec.finish(dict(result_kind='exact_identity',completed_count=32,models=rows,negative_controls=['same middle XOR with unequal original states rejected','reset round index and RC rejected'],
                          equivalence='For any endpoints, P_back inverse(Y)=P_front(X) iff Y=P_back(P_front(X)), applied separately to both states.',
                          limitations=['No independent-round relaxation is used for proof','Finite controls accompany algebraic equivalence; no global probability claim']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);a=p.parse_args();d=run(a.worker.resolve());evidence.save('research/results/phase3/decomposition-contract.json',d);print(d['models'])
