import copy
import pathlib
import sys
import tempfile
import evidence
import execution


def run():
    with tempfile.TemporaryDirectory() as d:
        root=pathlib.Path(d)
        m=dict(wall_seconds=5,memory_bytes=512*1024**2,tasks=[dict(id=str(i),seconds=1,command=[sys.executable,'-c','print(7)']) for i in range(2)])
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
    return dict(resume=True, mismatch_rejected=True, budget_zero=True, child_timeout=True, canonical_domains=True)


if __name__=='__main__': print(run())
