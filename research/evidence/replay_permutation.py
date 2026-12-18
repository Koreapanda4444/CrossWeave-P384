"""Recheck archived positive witnesses and their original query bindings."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths
import argparse
import copy
import json
import pathlib
from research.common import exact_records as evidence
from research.structural import replay as replay


def run(worker,root):
    checked=set()
    def verify(w,query=None):
        if query:
            delta=query.get('delta_hex')
            if delta is None and 'delta_bit' in query:delta=(1<<query['delta_bit']).to_bytes(48,'little').hex()
            assert w['delta_hex']==delta and w['round_count']==query['round_count'] and w['round_start']==query.get('round_start',0)
            c=w['condition']
            if 'weight_bound' in query:assert c==dict(kind='hamming_weight_le',bound=query['weight_bound'])
            else:assert c==dict(kind='output_xor_bit',bit=query['output_bit'],value=query['value'])
        assert replay.replay(w,worker)['status']=='accepted'
        checked.add(json.dumps(w,sort_keys=True))
    for path in _glob_paths(root, '*.witness.json', recursive=True):verify(json.loads(_relocate(path).read_text()))
    for path in _glob_paths(root, '*.json', recursive=False):
        data=json.loads(_relocate(path).read_text())
        for row in data.get('counts_or_witness',{}).get('queries',[]):
            if row.get('solver_result')!='sat' and row.get('resolution')!='sat_by_checked_assignment':continue
            if 'witness' in row:verify(row['witness'],row['query'])
            elif row.get('witness_file'):
                matches=list(_glob_paths(root, row['witness_file'], recursive=True));assert len(matches)==1
                verify(json.loads(_relocate(matches[0]).read_text()), row['query'])
    cert=json.loads(_relocate(root / 'p2-certificate.json').read_text())
    for rare in cert['counts_or_witness']['rare_fixtures']:
        matches=list(_glob_paths(root, rare['witness_file'], recursive=True));assert len(matches)==1
        verify(json.loads(_relocate(matches[0]).read_text()), dict(delta_hex=(1 << 383).to_bytes(48, 'little').hex(), round_count=2, output_bit=1, value=rare['components']['D']))
    fixture=json.loads(_relocate(root / 'trail-contract-smoke.json').read_text())['counts_or_witness']['queries'][0]['witness']
    before=json.dumps(fixture,sort_keys=True);bad=copy.deepcopy(fixture);bad['condition']['bound']=0
    try:replay.replay(bad,worker);raise AssertionError('accepted negative archive control')
    except ValueError:pass
    assert json.dumps(fixture,sort_keys=True)==before
    return dict(status='complete',positive_witnesses=len(checked),query_bindings_verified=True,negative_control_rejected=True,positive_fixture_not_mutated=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--results',default=evidence.ROOT/'research/results/phase2',type=pathlib.Path);a=p.parse_args()
    print(json.dumps(run(evidence.executable(a.build_dir,'permutation_worker'),a.results)))
