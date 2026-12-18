"""Exact cube derivatives; nonzero gives a degree lower bound for that coordinate."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
import hashlib
import json
import pathlib
import subprocess
import time
from research.common import permutation_campaign as campaign
from research.common import exact_records as evidence


def inputs(lane,d,base_id):
    label=f'cube/base/lane-{lane}/d-{d}'
    raw=hashlib.shake_256(campaign.generator_input(label,base_id,0,0,0)).digest(48)
    active=((1<<d)-1)<<(lane*64);base=int.from_bytes(raw,'little')&~active
    return base,b''.join((base|(value<<(lane*64))).to_bytes(48,'little') for value in range(1<<d))


def worker_xor(worker,raw,rounds):
    r=json.loads(subprocess.check_output([str(_command_arg(worker)),'cube','0',str(_command_arg(rounds)),'0','0'],input=raw,timeout=30))
    if r['n']!=len(raw)//48:raise ValueError('cube record count')
    return r


def run(worker):
    begun=time.monotonic();deadline=begun+300;rows=[];total=0;bases=[]
    for lane in range(6):
        for d in (4,8,12):
            for dataset in range(4):
                base,raw=inputs(lane,d,dataset);bases.append(dict(lane=lane,d=d,dataset=dataset,base_hex=base.to_bytes(48,'little').hex()))
                assert base&(((1<<d)-1)<<(64*lane))==0
                for rounds in campaign.ROUNDS:
                    if time.monotonic()>=deadline:break
                    r=worker_xor(worker,raw,rounds);total+=r['n']
                    rows.append(dict(lane=lane,d=d,dataset=dataset,round_count=rounds,derivative_hex=r['xor_hex'],nonzero=int(r['xor_hex'],16)!=0))
    summary=[]
    for r in campaign.ROUNDS:
        for d in (4,8,12):
            subset=[x for x in rows if x['round_count']==r and x['d']==d]
            summary.append(dict(round_count=r,d=d,completed_cubes=len(subset),planned_cubes=24,nonzero=sum(x['nonzero'] for x in subset)))
    manifest=dict(input_model='cube on low d bits of one lane, other coordinates fixed; normalized bases',planned_count=1048320,base_rule='canonical SHAKE cube/base/lane-i/d-d, dataset0..3, round fields zero',rounds=list(campaign.ROUNDS),dimensions=[4,8,12],bases=bases,options=dict(budget_seconds=300))
    result=evidence.record('phase2-cube-derivatives',manifest,dict(summary=summary,nonzero_examples=[x for x in rows if x['nonzero']][:10],exact_rows=rows),begun,queries=total,
        limitations=['A nonzero derivative certifies degree at least d for some output coordinate; all-zero tested cubes give no global upper bound','No integral or full-round attack follows from the tested cubes'])
    result.update(completed_count=total,status='complete' if total==1048320 else 'incomplete')
    return result


def check(worker):
    for rounds in (0,1,2):
        base,raw=inputs(0,4,0);got=worker_xor(worker,raw,rounds)
        value=0
        for i in range(16):value^=int.from_bytes(evidence.oracle(raw[48*i:48*i+48],0,rounds),'little')
        assert got['xor_hex']==value.to_bytes(48,'little').hex()
    print('cube independent exact XOR/normalization checks passed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args()
    w=evidence.executable(a.build_dir,'analysis_worker');check(w);r=run(w);evidence.save(a.output,r);print(r['status'],r['completed_count'])
