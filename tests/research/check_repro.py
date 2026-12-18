"""Real interrupted descendants, conservative resume, and observed RSS checks."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
from research.common import structure_records as evidence
from research.common import execution as execution


def run():
    if sys.platform!='linux':return dict(status='not_run',reason='Linux process-tree controls required')
    with tempfile.TemporaryDirectory() as temp:
        root=pathlib.Path(temp);sentinel=root/'pids.json';source=evidence.ROOT
        child_code=('import subprocess,sys,pathlib,json,os,time;'
                    'p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(30)"],start_new_session=True);'
                    f'pathlib.Path({str(_command_arg(sentinel))!r}).write_text(json.dumps([os.getpid(),p.pid]));time.sleep(30)')
        m=dict(wall_seconds=20,memory_bytes=256*1024**2,tasks=[dict(id='interrupted',seconds=5,command=[sys.executable,'-c',child_code]),
              dict(id='remaining',seconds=1,command=[sys.executable,'-c','print(1)'])])
        plan=root/'manifest.json';evidence.save(plan,m);out=root/'campaign'
        wrapper=f'import sys,json;sys.path.insert(0,{str(_command_arg(source))!r});from research.common import execution as execution;execution.campaign(json.load(open({str(_command_arg(plan))!r})),{str(_command_arg(out))!r})'
        with _relocate(root / 'interrupt.log').open('w') as log:
            p=subprocess.Popen([sys.executable,'-c',wrapper],stdout=log,stderr=log,start_new_session=True)
            until=time.monotonic()+5
            while not _relocate(sentinel).exists() and p.poll() is None and time.monotonic()<until:time.sleep(.02)
            assert _relocate(sentinel).exists(),'descendant never started'
            children=json.loads(_relocate(sentinel).read_text());p.send_signal(signal.SIGINT);p.wait(timeout=5)
        for pid in children:
            path=pathlib.Path(f'/proc/{pid}/status')
            if _relocate(path).exists():
                fields={s.split(':',1)[0]:s.split(':',1)[1].strip() for s in _relocate(path).read_text().splitlines() if ':' in s}
                assert fields['State'].startswith('Z'),'interrupted descendant still executing'
        resumed=execution.campaign(m,out,resume=True)
        assert resumed['status']=='complete' and resumed['results'][0]['status']=='unknown'
        assert resumed['elapsed_seconds']>=5 and resumed['results'][1]['status']=='complete'
        alloc='import subprocess,sys,time;p=subprocess.Popen([sys.executable,"-c","x=bytearray(80*1024**2);import time;time.sleep(10)"]);p.wait()'
        memory=execution.bounded([sys.executable,'-c',alloc],3,32*1024**2,root/'memory.log')
        assert memory['status']=='memory_limit' and memory['peak_rss_bytes']>32*1024**2
        binary=root/'binary';_relocate(binary).write_bytes(b'a')
        mb=dict(m,binaries=[str(_command_arg(binary))]);execution.campaign(mb,root/'binary-test',max_tasks=0)
        _relocate(binary).write_bytes(b'b')
        try:execution.campaign(mb,root/'binary-test',resume=True)
        except ValueError:pass
        else:raise AssertionError('changed executable identity accepted')
    return dict(status='complete',real_sigint_resume=True,descendants_stopped=True,reserved_budget_charged=True,
                observed_child_rss_limit=memory,changed_binary_rejected=True,
                limitations=['RSS monitoring samples process tree; it is not a cgroup hard memory ceiling'])


if __name__=='__main__':print(run())
