
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
from fractions import Fraction
import pathlib
import subprocess
import sys
import threading
from pysat.solvers import Solver
from research.algebraic import model_counting as counting
from research.common import structure_records as evidence
from research.structural import projection_reductions as reductions

from tests import reference as reference


def roots():
    g,(a,b)=reductions.joint()
    events=[a,b]
    events += [g.land(g.xor(a,1-x),g.xor(b,1-y)) for x in (0,1) for y in (0,1)]
    return g,events


def limited(s,assumptions,seconds=.5):
    timer=threading.Timer(seconds,s.interrupt);timer.start()
    try:return s.solve_limited(assumptions=assumptions,expect_interrupt=True)
    finally:timer.cancel();s.clear_interrupt()


def replay(g,value,worker):
    raw=reductions.original(g,value);states=[raw]+[(int.from_bytes(raw,'little')^(1<<bit)).to_bytes(48,'little') for bit,_ in reductions.CASES]
    c=subprocess.check_output([str(_command_arg(worker)),'0','3','0'],input=b''.join(states),timeout=5)
    independent=[]
    for state in states:
        s=reference.lanes(state)
        for r in range(3):s=reference.round_state(s,r)
        independent.append(reference.serialize(s))
    assert c==b''.join(independent)
    vals=[]
    for k,(_,target) in enumerate(reductions.CASES,1):vals.append(((int.from_bytes(independent[0],'little')^int.from_bytes(independent[k],'little'))>>target)&1)
    return vals


def run(index,mode,worker):
    g,events=roots();root=events[index];support=g.support([root]);clauses,top=counting.encode(g,[root])
    manifest=dict(event=index,mode=mode,input_model='uniform original full state via bijective even coordinates',projection=support,region_prefix_bits=4,planned_count=16)
    rec=evidence.Record('p3-count-child',manifest,[worker])
    if mode=='enumerate':
        result=counting.projected(g,root,max_models=1000)
        return rec.finish(dict(result_kind=result['result_kind'],completed_count=result['projected_models'],count=result,variables=top,clauses=len(clauses)))
    regions=[];true_mass=0;false_mass=0;den=1<<384
    unit=1<<(384-len(support));region_size=1<<380
    with Solver(name='m22',bootstrap_with=clauses) as s:
        for prefix in range(16):
            assumptions=[(g.inputs[x]+1)*(1 if (prefix>>i)&1 else -1) for i,x in enumerate(support[:4])]
            answers=[];points=[]
            for sign in (1,-1):
                ans=limited(s,assumptions+[sign*(root+1)]);answers.append(ans)
                if ans:
                    model=set(s.get_model());value=sum(int(g.inputs[i]+1 in model)<<i for i in support)
                    expected=g.evaluate(value)[root];assert expected==int(sign==1)
                    ab=replay(g,value,worker)
                    actual=ab[index] if index<2 else int(ab==[(index-2)//2,(index-2)%2])
                    assert actual==expected
                    points.append(dict(value_hex=value.to_bytes(48,'little').hex(),event_value=expected,A=ab[0],B=ab[1],mass_numerator=unit))
            if answers[0] is False:
                true=0;false=region_size;kind='proven_false_by_single_solver_unsat'
            elif answers[1] is False:
                true=region_size;false=0;kind='proven_true_by_single_solver_unsat'
            else:
                true=sum(p['mass_numerator'] for p in points if p['event_value']==1)
                false=sum(p['mass_numerator'] for p in points if p['event_value']==0);kind='unclassified_except_fixed_support_subspaces'
            assert true+false<=region_size
            true_mass+=true;false_mass+=false
            regions.append(dict(prefix=prefix,total_numerator=region_size,true_numerator=true,false_numerator=false,
                                unclassified_numerator=region_size-true-false,solver_answers=answers,classification=kind,points=points))
    assert sum(r['total_numerator'] for r in regions)==den
    return rec.finish(dict(result_kind='certified_interval',completed_count=len(regions),support_bits=len(support),variables=top,clauses=len(clauses),
                          denominator=den,lower_numerator=true_mass,upper_numerator=den-false_mass,
                          lower=str(_command_arg(Fraction(true_mass,den))),upper=str(_command_arg(Fraction(den-false_mass,den))),
                          unclassified_mass=str(_command_arg(Fraction(den-true_mass-false_mass,den))),regions=regions,
                          limitations=['Fixed-support subspaces are certified by deterministic DAG dependence and independent point replay','Any UNSAT region classification is single-solver, not independently proof-checked','The bound may be essentially [0,1]; samples never classify a whole region']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('index',type=int);p.add_argument('mode',choices=['enumerate','partition']);p.add_argument('worker',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
    d=run(a.index,a.mode,a.worker.resolve());evidence.save(a.output,d);print(d['result_kind'])
