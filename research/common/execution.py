"""External deadlines include model construction, solving and witness replay."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import json
import os
import pathlib
import signal
import subprocess
import time
from research.common import structure_records as evidence


def tree_rss(root):
    if not _relocate(pathlib.Path('/proc')).exists():
        return None
    info = {}
    for p in _glob_paths(pathlib.Path('/proc'), '[0-9]*/status', recursive=False):
        try:
            fields = {s.split(':',1)[0]:s.split(':',1)[1].strip() for s in _relocate(p).read_text().splitlines() if ':' in s}
            info[int(p.parent.name)] = (int(fields['PPid']), int(fields.get('VmRSS','0 kB').split()[0])*1024)
        except (OSError, KeyError, ValueError):
            continue
    live = {root}
    while True:
        more = {p for p,(parent,_) in info.items() if parent in live}
        if more <= live: break
        live |= more
    return sum(info.get(p,(0,0))[1] for p in live)


def stop_tree(process):
    if os.name == 'nt':
        process.kill();return
    if _relocate(pathlib.Path('/proc')).exists():
        known=set()
        # Freeze ancestors before killing, including descendants in other sessions.
        for _ in range(4):
            parents={}
            for path in _glob_paths(pathlib.Path('/proc'), '[0-9]*/status', recursive=False):
                try:
                    parent=next((line for line in _relocate(path).read_text().splitlines() if line.startswith('PPid:')))
                    parents[int(path.parent.name)]=int(parent.split()[1])
                except (OSError,StopIteration,ValueError):continue
            live={process.pid}
            while True:
                more={pid for pid,parent in parents.items() if parent in live}
                if more<=live:break
                live|=more
            for pid in live:
                try:os.kill(pid,signal.SIGSTOP)
                except ProcessLookupError:pass
            stable=live<=known;known|=live
            if stable:break
        for pid in sorted(known,reverse=True):
            try:os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:pass
    try:os.killpg(process.pid,signal.SIGKILL)
    except ProcessLookupError:pass


def bounded(command, seconds, memory_bytes, log, *, env=None):
    begun = time.monotonic(); peak = 0; reason = None
    if seconds <= 0:
        return dict(status='not_run', stop_reason='zero remaining budget', elapsed_seconds=0, peak_rss_bytes=0)
    log = pathlib.Path(log); _relocate(log.parent).mkdir(parents=True, exist_ok=True)
    with _relocate(log).open('w') as stream:
        p = subprocess.Popen([str(_command_arg(x)) for x in command], stdout=stream, stderr=subprocess.STDOUT,
                             start_new_session=os.name!='nt', env=env)
        try:
            while p.poll() is None:
                rss = tree_rss(p.pid)
                if rss is not None: peak = max(peak, rss)
                if time.monotonic()-begun >= seconds: reason='wall clock deadline'
                if rss is not None and rss > memory_bytes: reason='observed process-tree RSS limit'
                if reason:
                    stop_tree(p)
                    break
                time.sleep(.05)
            code = p.wait()
        except BaseException:
            if p.poll() is None:
                stop_tree(p)
                p.wait()
            raise
    return dict(status=('timeout' if reason=='wall clock deadline' else 'memory_limit') if reason else ('complete' if code==0 else 'environment_error'),
                stop_reason=reason or ('command finished' if code==0 else 'nonzero child exit'),
                exit_code=code, elapsed_seconds=time.monotonic()-begun, peak_rss_bytes=peak,
                memory_method='50ms Linux /proc PPid tree sampling; possible overshoot; unsupported elsewhere',
                command=[str(_command_arg(x)) for x in command], log_sha256=evidence.sha(log))


def campaign(manifest, output, resume=False, max_tasks=None):
    out=pathlib.Path(output); _relocate(out).mkdir(parents=True, exist_ok=True)
    identity=dict(manifest=evidence.digest(manifest), fingerprints=evidence.fingerprints(), git=evidence.git(),
                  binaries={str(_command_arg(p)):evidence.sha(p) for p in manifest.get('binaries',[])})
    cp=out/'checkpoint.json'
    if _relocate(cp).exists():
        if not resume: raise ValueError('output exists; explicit resume required')
        state=json.loads(_relocate(cp).read_text())
        if state['identity'] != identity: raise ValueError('resume identity mismatch')
        if state.get('inflight') is not None:
            state['elapsed_seconds'] += state['inflight']['reserved_seconds']
            state['results'].append(dict(task=state['inflight']['task'], status='unknown', stop_reason='interrupted dispatch; budget reserved'))
            state['inflight']=None
    else:
        state=dict(identity=identity, elapsed_seconds=0., results=[], inflight=None)
    dispatched=0
    for task in manifest['tasks'][len(state['results']):]:
        if max_tasks is not None and dispatched>=max_tasks: break
        remaining=manifest['wall_seconds']-state['elapsed_seconds']
        if remaining<=0: break
        seconds=min(task['seconds'],remaining)
        state['inflight']=dict(task=task['id'],reserved_seconds=seconds)
        evidence.save(cp,state)
        row=bounded(task['command'],seconds,manifest['memory_bytes'],out/(task['id']+'.log'))
        state['elapsed_seconds']+=row['elapsed_seconds']; state['inflight']=None
        state['results'].append(dict(task=task['id'], **row)); dispatched+=1
        evidence.save(cp,state)
    state['planned_count']=len(manifest['tasks']);state['completed_count']=len(state['results'])
    state['status']='complete' if len(state['results'])==len(manifest['tasks']) else 'partial'
    evidence.save(cp,state)
    return state
