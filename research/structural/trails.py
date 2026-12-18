"""At most two bounded exact queries, ordered output, hard child deadlines."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import pathlib
import subprocess
import sys
import time
from research.common import permutation_campaign as campaign
from research.common import exact_records as evidence
from research.common.exact_records import executable


def make_manifest(selection):
    deltas=selection['solver_deltas'];assert len(deltas)==4 and len(set(deltas))==4
    return dict(experiment_id='bounded-multiround-constraints',selection_hash=selection['selection_hash'],
        workers=2,query_seconds=15,total_budget_seconds=1680,input_model='shared exact BV64 paired states; full output Hamming weight upper bound',
        queries=[dict(id=f'd{d}-r{r}-w{w}',delta_hex=delta,round_count=r,weight_bound=w)
                 for d,delta in enumerate(deltas) for r in campaign.FIXED_ROUNDS for w in (8,16,32,64)])


def run(worker,manifest,output,resume=False):
    output=pathlib.Path(output);_relocate(output).mkdir(parents=True, exist_ok=True);begun=time.monotonic();deadline=begun+manifest['total_budget_seconds']
    worker_bytes=_relocate(pathlib.Path(worker)).read_bytes();asan_worker=b'__asan_init' in worker_bytes
    captured=dict(binary_fingerprint=__import__('hashlib').sha256(worker_bytes).hexdigest(),git_sha=evidence.identity()['core_git_sha'],core_fingerprint=evidence.identity()['core_source_sha256'],tool_fingerprint=evidence.tool_fingerprint())
    identity=dict(binary_fingerprint=captured['binary_fingerprint'],manifest_hash=campaign.digest(manifest),core_fingerprint=captured['core_fingerprint'],tool_fingerprint=captured['tool_fingerprint'])
    marker=output/'trail-identity.json'
    if _relocate(marker).exists():
        if not resume or json.loads(_relocate(marker).read_text())!=identity:raise ValueError('trail resume identity mismatch')
    elif resume:raise ValueError('missing trail checkpoint identity')
    evidence.save(marker,identity)
    inflight=output/'inflight';_relocate(inflight).mkdir(exist_ok=True)
    evidence.save(output/'manifest.json',manifest)
    def one(q):
        start=time.monotonic();path=output/(q['id']+'.json');pending=inflight/(q['id']+'.json')
        if resume and _relocate(path).exists():
            row=json.loads(_relocate(path).read_text())
            if row.get('query')!=q:raise ValueError('query checkpoint mismatch')
            return row
        if resume and _relocate(pending).exists():
            row=dict(query=q,solver_result='timeout',reason_unknown='previous in-flight process interrupted; attempt not retried',elapsed_seconds=15)
            evidence.save(path,row);pending.unlink();return row
        evidence.save(pending,q)
        remaining=deadline-time.monotonic()
        if remaining<=0:return dict(query=q,solver_result='not_run',reason_unknown='suite deadline before dispatch',elapsed_seconds=0)
        try:
            subprocess.run([sys.executable, str(_command_arg(_REPO_ROOT / 'research/structural/trail_child.py')), '--query', json.dumps(q), '--worker', str(_command_arg(worker)), '--output', str(_command_arg(path))] + (['--sanitizer-replay'] if asan_worker else []), check=True, timeout=min(15, remaining), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            row=json.loads(_relocate(path).read_text());row['query']=q
        except subprocess.TimeoutExpired:
            row=dict(query=q,solver_result='timeout',reason_unknown='external whole-process 15s deadline; solver/model/replay may be interrupted')
        row['elapsed_seconds']=time.monotonic()-start;evidence.save(path,row);pending.unlink(missing_ok=True);return row
    with ThreadPoolExecutor(max_workers=manifest['workers']) as pool:
        rows=list(pool.map(one,manifest['queries']))
    # Any known SAT must remain feasible at a looser weight bound.
    for row in rows:
        if row['solver_result']!='sat':continue
        q=row['query']
        assert not any(other['solver_result']=='unsat' and other['query']['delta_hex']==q['delta_hex'] and other['query']['round_count']==q['round_count'] and other['query']['weight_bound']>=q['weight_bound'] for other in rows)
    result=evidence.record('phase2-multiround-constraints',dict(manifest,planned_count=len(manifest['queries'])),dict(queries=rows),begun,queries=sum(r['solver_result']!='not_run' for r in rows),
            limitations=['SAT is existence only; UNSAT is limited to explicit full-state XOR/round/weight conditions',
                         'Timeout/unknown/memory-limit are unresolved, including any query interrupted during model construction',
                         'AS cap omitted for ASan-instrumented replay worker; solver cap remains; otherwise Linux child1536MiB AS; unsupported platforms have no RLIMIT enforcement' if asan_worker else 'Linux children1536MiB AS each plus solver cap; unsupported platforms have no RLIMIT enforcement'])
    result.update(captured)
    result['status']='complete' if not any(r['solver_result']=='not_run' for r in rows) else 'incomplete'
    result['completed_count']=sum(r['solver_result']!='not_run' for r in rows)
    evidence.save(output/'result.json',result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selection',required=True,type=pathlib.Path);p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);p.add_argument('--smoke',action='store_true');a=p.parse_args()
    m=make_manifest(json.loads(_relocate(a.selection).read_text()))
    if a.smoke:m['queries']=m['queries'][:4];m['total_budget_seconds']=65
    r=run(executable(a.build_dir,'permutation_worker'),m,a.output);print(r['status'],r['completed_count'])
