"""A single query, with generation/search/replay all inside an external deadline."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import time
BEGUN=time.monotonic()
import argparse
import json
import pathlib
import sys
from research.structural import dag_constraints as constraints
from research.common import structure_records as evidence
from research.structural import trajectory_witness as witness


def run(q,worker,output):
    if sys.platform=='linux' and b'__asan_init' not in _relocate(worker).read_bytes():
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(1536*1024**2,1536*1024**2))
    rec=evidence.Record('exact-low-weight-query',q,[worker]);built=time.monotonic()
    delta=1<<q['delta_bit'];count=q['round_count'];bound=q['bound'];start=q.get('round_start',0)
    if q['method']=='boolean':
        exact=constraints.Exact(delta,start,count)
        size=dict(variables=exact.variables,clauses=exact.clauses,variable_unit='Boolean including auxiliaries')
        build_time=time.monotonic()-built
        evidence.save(output,rec.finish(dict(result_kind='unknown',phase='searching',model_build_seconds=build_time,model_size=size),status='partial',reason='query in progress'))
        r=exact.solve(bound,max(.001,q['seconds']-(time.monotonic()-BEGUN)-.6));exact.close()
        verdict=r['verdict'];value=r.get('input_value');search=r['search_seconds'];reason=r['solver_reason']
    else:
        import z3
        from research.structural import bitvectors as model
        x,xp,y,yp,link=model.paired(delta.to_bytes(48,'little'),start,count)
        solver=z3.Solver();solver.set(random_seed=0,max_memory=1024)
        solver.add(*link,z3.PbLe([(z3.Extract(j,j,y[i]^yp[i])==1,1) for i in range(6) for j in range(64)],bound))
        build_time=time.monotonic()-built;size=dict(variables=12,clauses=None,constraints=7,variable_unit='BV64; backend bitblast size unavailable')
        evidence.save(output,rec.finish(dict(result_kind='unknown',phase='searching',model_build_seconds=build_time,model_size=size),status='partial',reason='query in progress'))
        solver.set(timeout=max(1,int(1000*(q['seconds']-(time.monotonic()-BEGUN)-.6))))
        t=time.monotonic();verdict=str(_command_arg(solver.check()));search=time.monotonic()-t;value=None
        reason=solver.reason_unknown() if verdict=='unknown' else 'solver decision'
        if verdict=='sat':value=sum(solver.model().eval(v,model_completion=True).as_long()<<(64*i) for i,v in enumerate(x))
    replay_time=0;w=None
    if verdict=='sat':
        t=time.monotonic();w=witness.create(value,delta,start,count,bound,worker);replay_time=time.monotonic()-t
    kind={'sat':'sat_witness','unsat':'unsat_within_scope','unknown':'unknown'}[verdict]
    if verdict=='unknown' and ('timeout' in reason or 'timer interruption' in reason):kind='timeout'
    return rec.finish(dict(result_kind=kind, verdict=verdict, model_build_seconds=build_time, search_seconds=search, replay_seconds=replay_time, model_size=size, witness=w, proof_independently_checked=False, solver_reason=reason, child_address_limit_bytes=1536 * 1024 ** 2 if sys.platform == 'linux' and b'__asan_init' not in _relocate(worker).read_bytes() else None, limitations=['The exact same original 384-bit HW condition is used for both encodings', 'Known archived assignments are not provided as solver hints', 'UNSAT has no independent certificate checker']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('query',type=pathlib.Path);p.add_argument('worker',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
    d=run(json.loads(_relocate(a.query).read_text()), a.worker.resolve(), a.output);evidence.save(a.output,d);print(d['verdict'])
