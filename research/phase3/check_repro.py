"""Real interrupted descendants, conservative resume, and observed RSS checks."""
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
import evidence
import execution


def run():
    if sys.platform!='linux':return dict(status='not_run',reason='Linux process-tree controls required')
    with tempfile.TemporaryDirectory() as temp:
        root=pathlib.Path(temp);sentinel=root/'pids.json';source=evidence.ROOT/'research/phase3'
        child_code=('import subprocess,sys,pathlib,json,os,time;'
                    'p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(30)"],start_new_session=True);'
                    f'pathlib.Path({str(sentinel)!r}).write_text(json.dumps([os.getpid(),p.pid]));time.sleep(30)')
        m=dict(wall_seconds=20,memory_bytes=256*1024**2,tasks=[dict(id='interrupted',seconds=5,command=[sys.executable,'-c',child_code]),
              dict(id='remaining',seconds=1,command=[sys.executable,'-c','print(1)'])])
        plan=root/'manifest.json';evidence.save(plan,m);out=root/'campaign'
        wrapper=f'import sys,json;sys.path.insert(0,{str(source)!r});import execution;execution.campaign(json.load(open({str(plan)!r})),{str(out)!r})'
        with (root/'interrupt.log').open('w') as log:
            p=subprocess.Popen([sys.executable,'-c',wrapper],stdout=log,stderr=log,start_new_session=True)
            until=time.monotonic()+5
            while not sentinel.exists() and p.poll() is None and time.monotonic()<until:time.sleep(.02)
            assert sentinel.exists(),'descendant never started'
            children=json.loads(sentinel.read_text());p.send_signal(signal.SIGINT);p.wait(timeout=5)
        for pid in children:
            path=pathlib.Path(f'/proc/{pid}/status')
            if path.exists():
                fields={s.split(':',1)[0]:s.split(':',1)[1].strip() for s in path.read_text().splitlines() if ':' in s}
                assert fields['State'].startswith('Z'),'interrupted descendant still executing'
        resumed=execution.campaign(m,out,resume=True)
        assert resumed['status']=='complete' and resumed['results'][0]['status']=='unknown'
        assert resumed['elapsed_seconds']>=5 and resumed['results'][1]['status']=='complete'
        alloc='import subprocess,sys,time;p=subprocess.Popen([sys.executable,"-c","x=bytearray(80*1024**2);import time;time.sleep(10)"]);p.wait()'
        memory=execution.bounded([sys.executable,'-c',alloc],3,32*1024**2,root/'memory.log')
        assert memory['status']=='memory_limit' and memory['peak_rss_bytes']>32*1024**2
        binary=root/'binary';binary.write_bytes(b'a')
        mb=dict(m,binaries=[str(binary)]);execution.campaign(mb,root/'binary-test',max_tasks=0)
        binary.write_bytes(b'b')
        try:execution.campaign(mb,root/'binary-test',resume=True)
        except ValueError:pass
        else:raise AssertionError('changed executable identity accepted')
    return dict(status='complete',real_sigint_resume=True,descendants_stopped=True,reserved_budget_charged=True,
                observed_child_rss_limit=memory,changed_binary_rejected=True,
                limitations=['RSS monitoring samples process tree; it is not a cgroup hard memory ceiling'])


if __name__=='__main__':print(run())
