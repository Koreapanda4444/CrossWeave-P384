
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import json
import copy
import pathlib
import sys
import tempfile
from research.common import structure_records as evidence
from research.common import execution as execution


def run():
    with tempfile.TemporaryDirectory() as d:
        root=pathlib.Path(d)
        m=dict(wall_seconds=5,memory_bytes=512*1024**2,tasks=[dict(id=str(_command_arg(i)),seconds=1,command=[sys.executable,'-c','print(7)']) for i in range(2)])
        a=execution.campaign(m,root/'resume',max_tasks=1);assert a['completed_count']==1 and a['status']=='partial'
        b=execution.campaign(m,root/'resume',resume=True);assert b['status']=='complete'
        bad=copy.deepcopy(m);bad['wall_seconds']=6
        try: execution.campaign(bad,root/'resume',resume=True)
        except ValueError: pass
        else: raise AssertionError('manifest mismatch accepted')
        z=copy.deepcopy(m);z['wall_seconds']=0
        assert execution.campaign(z,root/'zero')['completed_count']==0
        t=execution.bounded([sys.executable,'-c','import time;time.sleep(10)'],.15,512*1024**2,root/'timeout.log')
        assert t['status']=='timeout' and t['elapsed_seconds']<3
        assert evidence.samples('check',0,3,0,0,2)==evidence.samples('check',0,3,0,0,2)
        assert evidence.samples('check',0,3,0,0,2)!=evidence.samples('check',0,3,1,0,2)
        # Resolve original manifest paths and current binaries without running a campaign.
        from research.experiments.structure_suite import resolve
        template=json.loads((evidence.ROOT/'research/experiments/manifests/full.json').read_text())
        build=root/'binaries';build.mkdir()
        for name in ('permutation_worker','campaign_worker','joint_worker','transition_worker'):
            (build/(name+'.exe')).touch()
        resolved=resolve(template,'full',build,root/'output','Release')
        for task in resolved['tasks']:
            assert pathlib.Path(task['command'][1]).is_file(),task
            assert '/research/phase' not in task['command'][1],task
    return dict(command_manifest_relocated=True, resume=True, mismatch_rejected=True, budget_zero=True, child_timeout=True, canonical_domains=True)


if __name__=='__main__': print(run())
