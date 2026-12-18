"""Versioned inputs and per-cell atomic checkpoints; one bounded C subprocess/chunk."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import hashlib
import json
import math
import pathlib
import struct
import subprocess
import time
import sys
from research.common import exact_records as evidence
from research.common.statistics import summarize
CHUNK=4096
ROUNDS=(1,2,3,4,5,6,7,8,12,16)
FIXED_ROUNDS=(2,3,4,6,8,12,16)


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def generator_input(case_id,dataset,start,count,chunk,seed=evidence.SEED):
    label=case_id.encode('ascii')
    if not 0<=seed<2**64 or not all(type(v) is int and 0<=v<2**32 for v in (dataset,start,count)) or not 0<=chunk<2**64:
        raise ValueError('generator field range')
    return b'CrossWeave/phase2/v1\0'+struct.pack('<QI',seed,len(label))+label+struct.pack('<IIIQ',dataset,start,count,chunk)


def samples(case,chunk,n):
    if not 0<n<=CHUNK:
        raise ValueError('chunk size')
    return hashlib.shake_256(generator_input(case['case_id'],case['dataset_id'],case['round_start'],case['round_count'],chunk)).digest(48*n)


def differences():
    result=[(1<<j).to_bytes(48,'little').hex() for j in range(384)]
    result += [((1<<(64*i+63))^(1<<(64*j+63))).to_bytes(48,'little').hex() for i in range(6) for j in range(i+1,6)]
    result += [(((1<<64)-1)<<(64*i)).to_bytes(48,'little').hex() for i in range(6)]
    result += ['ff'*48]
    assert len(result)==406 and len(set(result))==406
    return result


def case(label,rounds,n,delta,bit=384,dataset=0,**extra):
    return dict(case_id=label,round_start=0,round_count=rounds,n=n,delta_hex=delta,output_bit=bit,dataset_id=dataset,**extra)


def worker_count(worker,case,raw,timeout,memory_limit=None):
    mode=case.get('mode','diff')
    arg1=case['delta_hex'] if mode=='diff' else str(_command_arg(case.get('input_mask_id',case.get('rotation',0))))
    arg2=case['output_bit'] if mode in ('diff','rot') else case.get('output_mask_id',0)
    args=[str(_command_arg(worker)),mode,str(_command_arg(case['round_start'])),str(_command_arg(case['round_count'])),arg1,str(_command_arg(arg2))]
    kwargs={}
    if memory_limit and sys.platform.startswith('linux'):
        def limit_child():
            import resource
            resource.setrlimit(resource.RLIMIT_AS,(memory_limit,memory_limit))
        kwargs['preexec_fn']=limit_child
    d=json.loads(subprocess.check_output(args,input=raw,timeout=timeout,**kwargs))
    width=4761 if mode=='linear' else (1 if case['output_bit']<384 else 384)
    if d['n']!=len(raw)//48 or len(d['counts'])!=width or any(type(x) is not int or not 0<=x<=d['n'] for x in d['counts']):
        raise ValueError('invalid C counter response')
    return d


def run(worker,manifest,output,*,resume=False,max_chunks=None):
    begun=time.monotonic();output=pathlib.Path(output)
    _relocate(output).mkdir(parents=True, exist_ok=True);checkpoints=output/'checkpoints';_relocate(checkpoints).mkdir(exist_ok=True)
    core=evidence.identity();identity=dict(manifest_hash=digest(manifest), core_fingerprint=core['core_source_sha256'], tool_fingerprint=evidence.tool_fingerprint(), binary_fingerprint=hashlib.sha256(_relocate(pathlib.Path(worker)).read_bytes()).hexdigest())
    marker=output/'identity.json'
    if _relocate(marker).exists():
        if not resume:
            raise ValueError('output exists; use --resume or a new output directory')
        if json.loads(_relocate(marker).read_text())!=identity:
            raise ValueError('resume identity mismatch; do not mix manifests/core/tools')
    elif resume:
        raise ValueError('no checkpoint identity to resume')
    evidence.save(marker,identity)
    runtime=output/'runtime.json'
    previous=json.loads(_relocate(runtime).read_text()) if resume and _relocate(runtime).exists() else dict(elapsed_seconds=0,reserved_seconds=0)
    old_elapsed=previous['elapsed_seconds']+previous.get('reserved_seconds',0)
    deadline=begun+max(0,manifest['budget_seconds']-old_elapsed)
    def clock_checkpoint(reserve=0):
        evidence.save(runtime,dict(elapsed_seconds=old_elapsed+time.monotonic()-begun,reserved_seconds=reserve))
    rows=[];chunks=0;stop='finite manifest completed'
    for index,c in enumerate(manifest['cases']):
        path=checkpoints/f'{index:05d}.json';width=4761 if c.get('mode')=='linear' else (1 if c['output_bit']<384 else 384)
        cell=json.loads(_relocate(path).read_text()) if resume and _relocate(path).exists() else dict(completed_count=0,next_chunk=0,counts=[0]*width)
        if cell['completed_count']>c['n'] or cell['next_chunk']!=(cell['completed_count']+CHUNK-1)//CHUNK:
            raise ValueError('corrupt checkpoint position')
        while cell['completed_count']<c['n']:
            if time.monotonic()>=deadline or (max_chunks is not None and chunks>=max_chunks):
                stop='component budget exhausted' if time.monotonic()>=deadline else 'requested chunk interruption';break
            n=min(CHUNK,c['n']-cell['completed_count'])
            raw=samples(c,cell['next_chunk'],n)
            try:
                remaining=max(.001,min(30,deadline-time.monotonic()));clock_checkpoint(remaining)
                got=worker_count(worker,c,raw,remaining,manifest.get('worker_memory_limit_bytes'))
            except subprocess.TimeoutExpired:
                stop='worker reached component deadline';break
            cell['counts']=[a+b for a,b in zip(cell['counts'],got['counts'])]
            cell['completed_count']+=n;cell['next_chunk']+=1;chunks+=1
            evidence.save(path,cell);clock_checkpoint()
        row=dict(**c,**cell,status='complete' if cell['completed_count']==c['n'] else ('incomplete' if cell['completed_count'] else 'not_run'))
        family=manifest.get('statistical_family')
        if family and row['completed_count']:
            row['statistics']=[summarize(k,row['completed_count'],family) for k in row['counts']]
        rows.append(row)
    planned=sum(c['n'] for c in manifest['cases']);completed=sum(r['completed_count'] for r in rows)
    result=evidence.record(manifest['experiment_id'],dict(manifest,input_model=manifest.get('input_model','uniform full384-bit XOR pairs; SHAKE deterministic samples'),planned_count=planned),
                           dict(rows=rows),begun,limitations=['Sample estimation only; no security proof',
                           'One worker; bounded chunks; Python RSS excludes C child; no process-tree hard cap on unsupported platforms'])
    result.update(identity,manifest=manifest,planned_count=planned,completed_count=completed,
                  status='complete' if completed==planned else 'incomplete',stop_reason=stop,
                  statistical_family=manifest.get('statistical_family'),query_count=sum(r['completed_count']*(1 if r.get('mode') in ('linear','linear_pair') else 2) for r in rows))
    try:
        import resource
        result['peak_memory_bytes']=(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss+resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)*(1 if sys.platform=='darwin' else 1024)
        result['memory_measurement']='conservative sum of parent and single-child lifetime RSS maxima; child RLIMIT_AS on Linux when requested'
    except ImportError:
        result['memory_measurement']='process-tree RSS not available on this platform'
    result['elapsed_seconds']=old_elapsed+time.monotonic()-begun
    result['query_count_definition']='committed unique sample permutation calls; an interrupted in-flight chunk may add discarded work'
    clock_checkpoint()
    evidence.save(output/'result.json',result);return result


def fixed_manifest(n=2**18,budget=300):
    delta=differences()[383]
    return dict(schema_version=1,experiment_id='fixed-bias-extension',budget_seconds=budget,statistical_family=28,worker_memory_limit_bytes=3*1024**3,
                cases=[case('differential/fixed/E383-bit1',r,n,delta,1,d) for r in FIXED_ROUNDS for d in range(4)])


def discovery_manifest(n=4096,budget=900):
    return dict(schema_version=1,experiment_id='differential-discovery',budget_seconds=budget,statistical_family=None,worker_memory_limit_bytes=3*1024**3,
                cases=[case(f'differential/discovery/delta-{i}',r,n,delta,delta_id=i) for r in ROUNDS for i,delta in enumerate(differences())])
