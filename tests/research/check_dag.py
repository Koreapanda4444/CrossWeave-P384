
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
import pathlib
import sys
from research.structural import dag as dag
from research.common import structure_records as evidence

from research.common.structure_records import ROOT
from research.structural import bitvectors as model

from tests import reference as reference
import subprocess


def oracle(raw,start,count):
    s=reference.lanes(raw)
    for r in range(start,start+count):s=reference.round_state(s,r)
    return reference.serialize(s)


def run(worker):
    raw=evidence.samples('dag-validation',0,3,0,0,64)
    states=[raw[i:i+48] for i in range(0,len(raw),48)]
    states += [(1<<(64*lane+63)).to_bytes(48,'little') for lane in range(6)]
    m=dict(planned_count=350,states=70,intervals=[[0,0],[0,1],[0,2],[0,3],[12,4]],input_model='384-bit deterministic full states plus six lane MSB boundaries')
    rec=evidence.Record('shared-dag-validation',m,[worker]);checks=0;sizes=[]
    for start,count in m['intervals']:
        g=dag.DAG();out=g.permute(g.state(),start,count)
        c=subprocess.check_output([str(_command_arg(worker)),str(_command_arg(start)),str(_command_arg(count)),'0'],input=b''.join(states),timeout=30)
        for i,s in enumerate(states):
            actual=g.output(out,int.from_bytes(s,'little')).to_bytes(48,'little')
            assert actual==oracle(s,start,count)==model.concrete(s,start,count)==c[48*i:48*i+48]
            checks+=1
        sizes.append(dict(start=start,count=count,nodes=len(g.nodes)))
    g=dag.DAG();good=g.permute(g.state(),0,1);bad=g.permute(g.state(),0,1,parallel=True);no_rc=g.permute(g.state(),0,1,omit_rc=True)
    assert any(g.output(good,int.from_bytes(s,'little'))!=g.output(bad,int.from_bytes(s,'little')) for s in states)
    assert all(g.output(good,int.from_bytes(s,'little'))!=g.output(no_rc,int.from_bytes(s,'little')) for s in states)
    return rec.finish(dict(result_kind='sample_observation',completed_count=checks,model_sizes=sizes,
                          negative_controls=['parallel lane update rejected','RC removal rejected'],
                          limitations=['Finite four-way comparison; reachability is not exact logical dependence']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',required=True);a=p.parse_args()
    d=run(a.worker.resolve());evidence.save(a.output,d);print(d['completed_count'])
