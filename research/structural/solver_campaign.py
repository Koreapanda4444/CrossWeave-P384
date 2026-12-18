"""At most two local query processes, frozen order and finite global dispatch."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import argparse
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import json
import pathlib
import sys
import time
from research.common import structure_records as evidence
from research.common import execution as execution


def run(worker,manifest,work,resume=False):
    rec=evidence.Record('structural-solver-campaign',manifest,[worker]);_relocate(work).mkdir(parents=True, exist_ok=True)
    cp=work/'checkpoint.json';identity=dict(manifest=evidence.digest(manifest),fingerprints=evidence.fingerprints(),git=evidence.git(),binary=evidence.sha(worker))
    if _relocate(cp).exists():
        if not resume:raise ValueError('existing campaign requires resume')
        state=json.loads(_relocate(cp).read_text());assert state['identity']==identity
        # Unfinished dispatches are not silently rerun; charge their whole reservation.
        for key,q in list(state['inflight'].items()):state['results'][key]=dict(execution=dict(status='unknown',stop_reason='interrupted dispatch; reserved budget consumed'),query=q,result=None)
        state['inflight']={}
    else:state=dict(identity=identity,results={},inflight={},charged_seconds=0.)
    start=time.monotonic();planned=[q for q in manifest['queries'] if q['id'] not in state['results']];index=0;live={}
    def dispatch(q,seconds):
        inp=work/(q['id']+'.query.json');out=work/(q['id']+'.result.json');out.unlink(missing_ok=True);evidence.save(inp,q)
        cmd=[sys.executable,_REPO_ROOT / 'research/structural/solver_child.py',inp,worker,out]
        return execution.bounded(cmd,seconds,manifest['memory_bytes']//2,work/(q['id']+'.log'))
    with ThreadPoolExecutor(max_workers=2) as pool:
        while index<len(planned) or live:
            while index<len(planned) and len(live)<2:
                remaining=manifest['wall_seconds']-max(state['charged_seconds'],time.monotonic()-start)
                if remaining<=0:break
                q=planned[index];index+=1
                # Reserve before the asynchronous worker starts so interruption is auditable.
                seconds=min(q['seconds'],remaining)
                state['charged_seconds']+=seconds
                state['inflight'][q['id']]=q;evidence.save(cp,state)
                live[pool.submit(dispatch,q,seconds)]=q
            if not live:break
            done,_=wait(live,timeout=.2,return_when=FIRST_COMPLETED)
            for f in done:
                q=live.pop(f);execution_result=f.result();out=work/(q['id']+'.result.json')
                result=json.loads(_relocate(out).read_text()) if _relocate(out).exists() else None
                state['results'][q['id']]=dict(query=q,execution=execution_result,result=result)
                state['inflight'].pop(q['id'],None);evidence.save(cp,state)
                print(q['id'],execution_result['status'],result.get('verdict') if result else None,flush=True)
    state['actual_wall_seconds']=state.get('actual_wall_seconds',0.)+time.monotonic()-start;evidence.save(cp,state)
    rows=[state['results'][q['id']] for q in manifest['queries'] if q['id'] in state['results']]
    return rec.finish(dict(result_kind='sample_observation',planned_count=len(manifest['queries']),completed_count=len(rows),queries=rows,
                           campaign_wall_seconds=state['actual_wall_seconds'],reserved_query_seconds=state['charged_seconds'],max_workers=2,
                           limitations=['Campaign completion is distinct from solved conditions','Observed child RSS is separate from Linux child address-space limit','No global minimum HW or maximum differential probability follows']),
                      status='complete' if len(rows)==len(manifest['queries']) else 'partial',reason='finite dispatch ended')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--manifest',type=pathlib.Path,required=True);p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--resume',action='store_true');a=p.parse_args()
    d=run(a.worker.resolve(), json.loads(_relocate(a.manifest).read_text()), a.work, a.resume);evidence.save(a.output,d);print('completed',d['completed_count'])
