"""Finite full/smoke suites with component checkpoints, deadlines and Linux RSS monitoring."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import hashlib
import json
import os
import pathlib
import signal
import subprocess
import sys
import time
from research.common import permutation_campaign as campaign
from research.common import exact_records as evidence
STAGES=('exact','fixed','discovery','holdout','constraints','linear','cubes','rotation','mode')


def tree_rss(pid):
    if not sys.platform.startswith('linux'):return None
    # Some sandboxes omit task/*/children. PPid in /proc/*/status remains available.
    table={}
    for path in _glob_paths(pathlib.Path('/proc'), '[0-9]*/status', recursive=False):
        try:
            parent=None;rss=0
            for line in _relocate(path).read_text().splitlines():
                if line.startswith('PPid:'):parent=int(line.split()[1])
                elif line.startswith('VmRSS:'):rss=int(line.split()[1])*1024
            table[int(path.parent.name)]=(parent,rss)
        except (FileNotFoundError,ProcessLookupError,PermissionError):pass
    if pid not in table:return None
    seen={pid}
    while True:
        more={child for child,(parent,rss) in table.items() if parent in seen}-seen
        if not more:break
        seen.update(more)
    return sum(table[child][1] for child in seen)


def smoke_manifest(plan):
    p=json.loads(json.dumps(plan));p.update(profile='smoke',budget_seconds=180)
    for name in ('fixed_samples','discovery_samples','holdout_samples','linear_discovery_samples','linear_holdout_samples','rotation_discovery_samples','rotation_holdout_samples'):p[name]=17
    return p


def run(build,plan,output,resume=False,max_chunks=None,config="Release"):
    if plan['seed']!=hex(evidence.SEED) or plan['chunk_size']!=4096 or plan['workers'] not in (1,2):raise ValueError('unsupported seed/chunk/workers')
    output=pathlib.Path(output).resolve();_relocate(output).mkdir(parents=True, exist_ok=True);build=pathlib.Path(build).resolve()
    identity=dict(manifest_hash=campaign.digest(plan), core_fingerprint=evidence.identity()['core_source_sha256'], tool_fingerprint=evidence.tool_fingerprint(), binaries={n: hashlib.sha256(_relocate(evidence.executable(build, n, config)).read_bytes()).hexdigest() for n in ('permutation_worker', 'campaign_worker', 'analysis_worker')})
    marker=output/'suite-identity.json';state_path=output/'suite-state.json';begun=time.monotonic()
    if _relocate(marker).exists():
        if not resume or json.loads(_relocate(marker).read_text())!=identity:raise ValueError('suite exists or resume identity mismatch')
        state=json.loads(_relocate(state_path).read_text())
    else:
        if resume:raise ValueError('no suite checkpoint')
        evidence.save(marker,identity);state=dict(elapsed_seconds=0,components={},git_sha_start=evidence.identity()['core_git_sha'],peak_memory_bytes=tree_rss(os.getpid()))
    old_elapsed=state['elapsed_seconds'];deadline=begun+max(0,plan['budget_seconds']-old_elapsed)
    manifest_path=output/'execution-manifest.json';evidence.save(manifest_path,plan);evidence.save(state_path,state)
    for kind in STAGES:
        previous=state['components'].get(kind,{})
        if previous.get('status')=='complete':continue
        if time.monotonic()>=deadline:break
        component=output/kind;_relocate(component).mkdir(exist_ok=True)
        # A crash conservatively consumes the reserved stage budget; completed counts remain separately checkpointed.
        previous_spent=previous.get('elapsed_seconds',0)
        allowed=min(plan['component_budgets_seconds'][kind]-previous_spent,deadline-time.monotonic())
        if allowed<=0:break
        state['components'][kind]=dict(status='running',elapsed_seconds=previous_spent+allowed)
        state['elapsed_seconds']=old_elapsed+time.monotonic()-begun;evidence.save(state_path,state)
        args=[sys.executable,str(_command_arg(_REPO_ROOT / 'research/experiments/permutation_task.py')),'--kind',kind,'--build-dir',str(_command_arg(build)),'--manifest',str(_command_arg(manifest_path)),'--output',str(_command_arg(component)),'--config',config]
        if resume and _relocate(component / 'identity.json').exists():args.append('--resume')
        elif resume and kind in ('linear','rotation','constraints'):args.append('--resume')
        stage_start=time.monotonic();stop=None
        with _relocate(component / 'execution.log').open('a') as log:
            env=os.environ.copy()
            if max_chunks is not None:env['CW_MAX_CHUNKS']=str(_command_arg(max_chunks))
            proc=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=(os.name!='nt'))
            while proc.poll() is None:
                elapsed=time.monotonic()-stage_start;rss=tree_rss(os.getpid())
                if rss is not None:state['peak_memory_bytes']=max(state['peak_memory_bytes'] or 0,rss)
                if elapsed>=allowed or time.monotonic()>=deadline:stop='timeout'
                elif rss is not None and rss>plan['memory_limit_bytes']:stop='memory_limit'
                if stop:
                    if os.name!='nt':os.killpg(proc.pid,signal.SIGKILL)
                    else:proc.kill()
                    proc.wait();break
                time.sleep(.1)
        path=component/'result.json'
        if stop:row=dict(status='incomplete',stop_reason=stop,planned_count=None,completed_count=None)
        elif proc.returncode!=0:row=dict(status='error',stop_reason='component process failed',planned_count=None,completed_count=None)
        else:
            result=json.loads(_relocate(path).read_text());row={k:result.get(k) for k in ('status','planned_count','completed_count','stop_reason')}
        row['elapsed_seconds']=previous_spent+time.monotonic()-stage_start;state['components'][kind]=row
        state['elapsed_seconds']=old_elapsed+time.monotonic()-begun;evidence.save(state_path,state)
        print(kind,row['status'],row['completed_count'],flush=True)
        if row['status']!='complete':break
    complete=all(state['components'].get(k,{}).get('status')=='complete' for k in STAGES)
    for kind in STAGES:state['components'].setdefault(kind,dict(status='not_run',stop_reason='earlier stage incomplete or whole-suite budget exhausted'))
    state.update(schema_version=1,experiment_id='phase2-'+plan['profile'],git_sha=state['git_sha_start'],round_start=None,round_count=None,input_model='heterogeneous components in frozen suite manifest',dataset_id=None,seed=plan['seed'],planned_count=len(STAGES),completed_count=sum(state['components'][k]['status']=='complete' for k in STAGES),query_count=None,compiler_or_solver_version=dict(python=sys.version.split()[0]),options=dict(workers=plan['workers'],budget_seconds=plan['budget_seconds'],memory_limit_bytes=plan['memory_limit_bytes']),statistical_family=None,log_p=None,stop_reason='all components completed' if complete else 'earlier stage incomplete, error or budget exhausted',status='complete' if complete else 'incomplete',manifest_hash=identity['manifest_hash'],core_fingerprint=identity['core_fingerprint'],tool_fingerprint=identity['tool_fingerprint'],elapsed_seconds=old_elapsed+time.monotonic()-begun,
        count_unit='completed components; per-component sample/query counts retained separately',counts_or_witness=dict(components=state['components']),manifest_file='execution-manifest.json',limitations=['Plan completion does not resolve timeout/unknown solver questions','Memory is sampled RSS with possible between-sample overshoot, not a kernel cgroup hard cap'],memory_management='Linux process-tree RSS sampled100ms and killed above4GiB, per-worker AS/solver caps; monitor can overshoot between samples; no cgroup hard cap. Unsupported platforms record no RSS cap.')
    evidence.save(state_path,state);evidence.save(output/'result.json',state);return state
