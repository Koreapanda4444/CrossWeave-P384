"""Independent linear-mask and rotation domains; deterministic discovery/holdout split."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import argparse
import json
import pathlib
from research.common import permutation_campaign as campaign
from research.common import exact_records as evidence


def mask_pool():
    pool=[1<<(64*i+j) for i in range(6) for j in (0,1,7,15,31,32,47,63)]
    pool += [(1<<(64*i+63))^(1<<(64*j+63)) for i in range(6) for j in range(i+1,6)]
    pool += [((1<<64)-1)<<(64*i) for i in range(6)]
    assert len(pool)==69 and len(set(pool))==69 and all(pool)
    return pool


def linear_manifest(n=4096):
    return dict(schema_version=1,experiment_id='linear-mask-discovery',budget_seconds=900,
        input_model='uniform full384-bit inputs; input/output mask parity, not XOR differential',statistical_family=None,
        worker_memory_limit_bytes=3*1024**3,
        cases=[campaign.case('linear/discovery/pool69',r,n,'00'*48,384,mode='linear') for r in campaign.ROUNDS])


def linear_selection(r):
    if r['status']!='complete':raise ValueError('incomplete linear discovery')
    selected=[]
    for row in r['counts_or_witness']['rows']:
        pool=[(abs(2*k-row['n']),i//69,i%69,k) for i,k in enumerate(row['counts'])]
        pool.sort(key=lambda x:(-x[0],x[1],x[2]))
        for score,a,b,k in pool[:2]:selected.append(dict(round_count=row['round_count'],input_mask_id=a,output_mask_id=b,k=k,n=row['n']))
    payload=dict(selected=selected,mask_pool_hex=[x.to_bytes(48,'little').hex() for x in mask_pool()],
                 source_manifest_hash=r['manifest_hash'],tie_rule='abs correlation descending, input mask id, output mask id')
    return dict(**payload,selection_hash=campaign.digest(payload))


def linear_holdout_manifest(s,n=2**18):
    payload={k:v for k,v in s.items() if k!='selection_hash'}
    if campaign.digest(payload)!=s['selection_hash'] or len(s['selected'])!=20:raise ValueError('selection mismatch')
    return dict(schema_version=1,experiment_id='linear-mask-holdout',budget_seconds=900,statistical_family=80,
        input_model='input-output linear parity correlation; fresh holdout domain',worker_memory_limit_bytes=3*1024**3,selection_hash=s['selection_hash'],
        cases=[campaign.case(f'linear/holdout/a-{c["input_mask_id"]}/b-{c["output_mask_id"]}',c['round_count'],n,'00'*48,0,d,
                            mode='linear_pair',input_mask_id=c['input_mask_id'],output_mask_id=c['output_mask_id'])
               for c in s['selected'] for d in range(4)])


def check(worker):
    c=linear_manifest(13)['cases'][1];raw=campaign.samples(c,0,13)
    got=campaign.worker_count(worker,c,raw,10)['counts'];pool=mask_pool();counts=[0]*4761
    for j in range(13):
        x=raw[48*j:48*j+48];y=evidence.oracle(x,0,c['round_count']);xi=int.from_bytes(x,'little');yi=int.from_bytes(y,'little')
        a=[(xi&m).bit_count()&1 for m in pool];b=[(yi&m).bit_count()&1 for m in pool]
        for i in range(69):
            for k in range(69):counts[69*i+k]+=a[i]^b[k]
    assert counts==got
    zero=dict(c,round_count=0);got=campaign.worker_count(worker,zero,raw,10)['counts']
    assert all(got[i*69+i]==0 for i in range(69))
    print('linear pool/parity/count/identity checks passed')


def main():
    p=argparse.ArgumentParser();p.add_argument('--kind',choices=['linear-discovery','linear-holdout','check'],required=True)
    p.add_argument('--build-dir',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--selection',type=pathlib.Path);a=p.parse_args();worker=evidence.executable(a.build_dir,'analysis_worker')
    if a.kind=='check':check(worker);return
    m=linear_manifest() if a.kind=='linear-discovery' else linear_holdout_manifest(json.loads(_relocate(a.selection).read_text()))
    r=campaign.run(worker,m,a.output)
    if a.kind=='linear-discovery':evidence.save(a.output/'selection.json',linear_selection(r))
    print({k:r[k] for k in ('status','planned_count','completed_count','elapsed_seconds')})

if __name__=='__main__':main()
