"""Fixed-RC rotational-relation discovery and independent holdout."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import argparse
import json
import pathlib
from research.common import permutation_campaign as campaign
from research.common import exact_records as evidence


def discovery_manifest(n=4096):
    return dict(schema_version=1,experiment_id='rotational-discovery',budget_seconds=480,statistical_family=None,
        input_model='P(Rrho X) XOR Rrho(P(X)); actual fixed round constants',worker_memory_limit_bytes=3*1024**3,
        cases=[campaign.case(f'rotation/discovery/rho-{rho}',r,n,'00'*48,384,mode='rot',rotation=rho) for r in campaign.ROUNDS for rho in (1,8,16,32)])


def select(result):
    if result['status']!='complete':raise ValueError('complete rotational discovery required')
    selected=[];sample_n=result['counts_or_witness']['rows'][0]['n']
    for rounds in campaign.ROUNDS:
        pool=[]
        for row in result['counts_or_witness']['rows']:
            if row['round_count']!=rounds:continue
            pool += [(abs(2*k-row['n']),row['rotation'],bit,k) for bit,k in enumerate(row['counts'])]
        pool.sort(key=lambda x:(-x[0],x[1],x[2]))
        for score,rho,bit,k in pool[:2]:selected.append(dict(round_count=rounds,rotation=rho,output_bit=bit,k=k,n=sample_n))
    payload=dict(selected=selected,source_manifest_hash=result['manifest_hash'],tie_rule='absolute bias descending, rotation then bit ascending')
    return dict(**payload,selection_hash=campaign.digest(payload))


def holdout_manifest(s,n=2**16):
    payload={k:v for k,v in s.items() if k!='selection_hash'}
    if campaign.digest(payload)!=s['selection_hash']:raise ValueError('selection hash mismatch')
    return dict(schema_version=1,experiment_id='rotational-holdout',budget_seconds=480,statistical_family=80,
        input_model='P(Rrho X) XOR Rrho(P(X)); actual fixed round constants; fresh holdout',selection_hash=s['selection_hash'],worker_memory_limit_bytes=3*1024**3,
        cases=[campaign.case(f'rotation/holdout/rho-{c["rotation"]}/bit-{c["output_bit"]}',c['round_count'],n,'00'*48,c['output_bit'],d,mode='rot',rotation=c['rotation']) for c in s['selected'] for d in range(4)])


def check(worker):
    for rho in (1,8,16,32):
        c=campaign.case(f'smoke/rotation/{rho}',2,9,'00'*48,384,mode='rot',rotation=rho);raw=campaign.samples(c,0,9)
        got=campaign.worker_count(worker,c,raw,10)['counts'];want=[0]*384
        for j in range(9):
            data=raw[j*48:j*48+48];xr=evidence.reference.serialize([evidence.reference.rol(x,rho) for x in evidence.reference.lanes(data)])
            y=evidence.oracle(data,0,2);yr=evidence.oracle(xr,0,2);rot=evidence.reference.serialize([evidence.reference.rol(x,rho) for x in evidence.reference.lanes(y)])
            d=int.from_bytes(yr,'little')^int.from_bytes(rot,'little')
            for bit in range(384):want[bit]+=(d>>bit)&1
        assert got==want
    print('rotational fixed-RC independent counts passed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args()
    worker=evidence.executable(a.build_dir,'analysis_worker');check(worker)
    discovery=campaign.run(worker,discovery_manifest(),a.output/'discovery');s=select(discovery);evidence.save(a.output/'selection.json',s)
    holdout=campaign.run(worker,holdout_manifest(s),a.output/'holdout')
    print('rotation',discovery['status'],holdout['status'])
