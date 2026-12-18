"""Deterministic ranking frozen before any holdout or solver result is observed."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import hashlib
import json
from research.common import permutation_campaign as campaign


def select_discovery(result,expected_n=4096):
    if result['status']!='complete':
        raise ValueError('complete discovery required for planned holdout selection')
    rows=result['counts_or_witness']['rows'];selected=[];ranked=[]
    for rounds in campaign.ROUNDS:
        pool=[]
        for row in rows:
            if row['round_count']!=rounds:continue
            if row['completed_count']!=expected_n or len(row['counts'])!=384:
                raise ValueError('unexpected full-discovery shape')
            for bit,k in enumerate(row['counts']):pool.append((abs(2*k-expected_n),row['delta_id'],bit,k,row))
        pool.sort(key=lambda x:(-x[0],x[1],x[2]))
        ranked += [(x[0],rounds,x[1],x[2],x[4]['delta_hex']) for x in pool]
        for score,di,bit,k,row in pool[:2]:
            selected.append(dict(round_count=rounds,delta_id=di,output_bit=bit,k=k,n=expected_n,delta_hex=row['delta_hex']))
    ranked.sort(key=lambda x:(-x[0],x[1],x[2],x[3]));deltas=[campaign.differences()[383]]
    for _,rounds,di,bit,delta in ranked:
        if delta not in deltas:deltas.append(delta)
        if len(deltas)==4:break
    payload=dict(selected=selected,solver_deltas=deltas,tie_rule='absolute bias descending, delta_id then bit; solver ranking also round ascending')
    return dict(**payload,selection_hash=campaign.digest(payload),source_manifest_hash=result['manifest_hash'])


def holdout_manifest(selection,n=2**18,budget=900):
    payload={k:selection[k] for k in ('selected','solver_deltas','tie_rule')}
    if campaign.digest(payload)!=selection['selection_hash']:raise ValueError('selection hash mismatch')
    if len(selection['selected'])!=20:raise ValueError('20 frozen candidates required')
    return dict(schema_version=1,experiment_id='differential-holdout',budget_seconds=budget,statistical_family=80,
        worker_memory_limit_bytes=3*1024**3,selection_hash=selection['selection_hash'],
        cases=[campaign.case(f'differential/holdout/delta-{c["delta_id"]}/bit-{c["output_bit"]}',
                            c['round_count'],n,c['delta_hex'],c['output_bit'],d,delta_id=c['delta_id'])
               for c in selection['selected'] for d in range(4)])
