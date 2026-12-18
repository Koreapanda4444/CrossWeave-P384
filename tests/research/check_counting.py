"""Actual exhaustive <=12-free-bit controls; actual-width P2 regression."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from fractions import Fraction
from itertools import product
from research.structural import dag as dag
from research.algebraic import model_counting as counting
from research.common import structure_records as evidence


def run():
    rec=evidence.Record('projected-count-validation',dict(planned_count=4096+8,free_bit_cap=12,input_model='reduced-width arithmetic and original P2 carry window'))
    g=dag.DAG(2);s=g.state();f=g.local(s[0],s[1],0,0)
    root=g.xor(f[0],f[1],s[2][1],g.land(s[3][1],s[4][0]))
    brute=sum(g.evaluate(x)[root] for x in range(4096));a=counting.projected(g,root);b=counting.eliminate(g,root)
    assert a['complete'] and a['full_numerator']==b['numerator']==brute
    # A deterministic auxiliary added outside the event must not multiply counts.
    extra=g.land(g.inputs[10],g.inputs[11]);assert extra>=0
    assert counting.projected(g,root)['full_numerator']==brute
    tiny=[]
    for initial in product((0,1),repeat=3):
        init=(*initial,initial[2]);hist={}
        for x,y,t in product(range(16),repeat=3):
            u=(x+y+init[0])^(x+(y^1)+init[1]);v=(y+t+init[2])^((y^1)+t+init[3])
            key=((u>>3)&1,(v>>2)&1,(v>>4)&1,(y>>1)&1);hist[key]=hist.get(key,0)+1
        d=counting.shared_carry(init,0,4,1,2,3);assert dict(d['histogram'])==hist
        exact=counting.shared_carry(init);assert Fraction(exact['probability'])==Fraction(279168614401,562949953421312)
        tiny.append(dict(initial=init,numerator=exact['numerator'],denominator=exact['denominator'],max_factor_states=exact['max_factor_states']))
    return rec.finish(dict(result_kind='exact_count',completed_count=4096+8,free_assignment_checks=8*4096,
                          cnf_count=a,elimination_count=b,p2_controls=tiny,
                          backend={'python-sat':'1.8.dev24','solver':'MiniSat 2.2','licenses':'PySAT MIT, MiniSat MIT','documentation':'https://pysathq.github.io/docs/html/api/solvers.html'},
                          limitations=['This step validates new adapters; P2 is an existing positive control, not a new result','No independent UNSAT proof checker is used']))


if __name__=='__main__':
    d=run();evidence.save('research/results/phase3/count-validation.json',d);print('exact adapters and eight P2 integer counts passed')
