"""Replay positive evidence, bindings, and the frozen performance decision."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import argparse
import copy
import json
import math
import pathlib
import subprocess
import sys
from research.common import structure_records as evidence
from research.structural import trajectory_witness as witness


def performance_replay(root):
    from research.common import local_import as local_import
    performance=local_import.module('performance')
    pilot=json.loads(_relocate(root / 'performance-pilot.json').read_text());confirm=json.loads(_relocate(root / 'performance-confirmation.json').read_text())
    validation=json.loads(_relocate(root / 'performance-validation.json').read_text());decision=json.loads(_relocate(root / 'performance-decision.json').read_text())
    assert validation['all_required_checks_passed']
    for data in [pilot,confirm]:
        plan=data['manifest'];conditions,geo=performance.intervals(data['blocks'],plan)
        assert len(data['raw_invocations'])==144 and len(data['blocks'])==9
        assert all(row['measurement']['checksum']>0 and row['measurement']['failure_output_unchanged'] for row in data['raw_invocations'])
        assert len({r['test_key_hex'] for r in data['raw_invocations']})==144
        for row in data['raw_invocations']:
            assert row['test_key_hex']==evidence.samples(row['input_case_id'],0,0,0,0,1)[:16].hex()
        for actual,expected in zip(geo['interval'],data['geometric_ratio']['interval']):assert abs(actual-expected)<1e-10
        for actual,expected in zip(conditions,data['conditions']):
            assert actual['condition']==expected['condition']
            assert all(abs(a-b)<1e-10 for a,b in zip(actual['interval'],expected['interval']))
        sizes=data['object_text_bytes']
        gate=geo['interval'][0]>=1.10 and all(c['interval'][0]>=.97 for c in conditions) and sizes['candidate']<=2*sizes['baseline']
        assert gate==data['performance_gate_passed']
    assert pilot['phase']=='pilot' and not pilot['decision_eligible']
    assert confirm['phase']=='confirmation' and confirm['decision_eligible']
    assert (decision['decision']=='adopted')==confirm['performance_gate_passed']
    return dict(status='complete',result_kind='exact_identity',actual_measurement_repeated=False,
                replayed_invocations=288,decision=decision['decision'],confirmation_gate=confirm['performance_gate_passed'],
                limitations=['Recomputes archived statistics and criteria; it is not a new timing/performance measurement'])


def run(worker,root,transition_worker=None):
    from research.structural import count_child as count_child; from research.structural import projection_reductions as reductions; from research.differential import p3_confirmation as confirm
    # Qualified packages allow both proof models to coexist without module shadowing.
    from research.evidence.replay_permutation import run as replay_permutation
    legacy = replay_permutation(worker, evidence.ROOT / 'research/results/phase2')
    assert legacy['positive_witnesses']==9
    g,events=count_child.roots();points=0
    counts=json.loads(_relocate(root / 'p3-counts.json').read_text())
    for row in counts['queries']:
        data=row.get('result')
        if not data or data['result_kind']!='certified_interval':continue
        index=row['query']['event'];support=g.support([events[index]])
        assert len(support)==data['support_bits']
        assert len(data['regions'])==16
        for region in data['regions']:
            assert region['true_numerator']+region['false_numerator']+region['unclassified_numerator']==region['total_numerator']
            seen=set()
            for point in region['points']:
                value=int.from_bytes(bytes.fromhex(point['value_hex']),'little')
                assignment=tuple((value>>i)&1 for i in support);assert assignment not in seen;seen.add(assignment)
                assert sum(((value>>i)&1)<<j for j,i in enumerate(support[:4]))==region['prefix']
                assert point['mass_numerator']==1<<(384-len(support))
                assert g.evaluate(value)[events[index]]==point['event_value']
                ab=count_child.replay(g,value,worker);assert ab==[point['A'],point['B']]
                points+=1
    replayed=0
    for name in ['solver-comparison.json','solver-longer.json']:
        d=json.loads(_relocate(root / name).read_text())
        for row in d['queries']:
            result=row.get('result')
            if not result or result.get('verdict')!='sat':continue
            w=result['witness'];q=row['query'];assert w['round_start']==q.get('round_start',0) and w['round_count']==q['round_count'] and w['bound']==q['bound']
            assert int.from_bytes(bytes.fromhex(w['delta_hex']),'little')==1<<q['delta_bit']
            witness.verify(w,worker);replayed+=1
    scoped=json.loads(_relocate(root / 'scoped-bounds.json').read_text())
    for row in scoped['conditions']:witness.verify(row['minimum_example'],worker);replayed+=1
    positive=scoped['conditions'][0]['minimum_example'];before=evidence.digest(positive);bad=copy.deepcopy(positive);bad['bound']=positive['output_hw']-1
    try:witness.verify(bad,worker)
    except AssertionError:pass
    else:raise AssertionError('invalid negative witness accepted')
    assert evidence.digest(positive)==before
    confirmation=json.loads(_relocate(root / 'p3-confirmation.json').read_text());assert confirmation['completed_pairs']==8388608
    assert sum(confirmation['joint']['cells'])==1048576
    fisher=confirm.fisher(confirmation['joint']['cells']);assert abs(fisher['log_p']-confirmation['joint']['independence']['log_p'])<1e-6
    record_hashes=0
    def check_manifest(obj):
        nonlocal record_hashes
        if isinstance(obj,dict):
            if 'manifest_sha256' in obj and 'manifest' in obj:assert evidence.digest(obj['manifest'])==obj['manifest_sha256'];record_hashes+=1
            for value in obj.values():check_manifest(value)
        elif isinstance(obj,list):
            for value in obj:check_manifest(value)
    for path in _glob_paths(root, '*.json', recursive=False):check_manifest(json.loads(_relocate(path).read_text()))
    framing=None
    if transition_worker:
        from tests.research import check_framing as check_framing
        original=json.loads(_relocate(root / 'framing-lemmas.json').read_text())['free_state_counterexample']
        a=bytes.fromhex(original['first_prestate']);b=bytes.fromhex(original['second_prestate']);cipher=bytes.fromhex(original['first_cipher'])
        x=subprocess.check_output([str(_command_arg(transition_worker)),'16','1'],input=a+cipher,timeout=5)
        y=subprocess.check_output([str(_command_arg(transition_worker)),'0','0'],input=b+bytes(16),timeout=5)
        assert x==y==bytes.fromhex(original['identical_poststate']);framing=True
    return dict(status='complete',result_kind='exact_identity',legacy_witnesses=9,p3_fixed_support_points=points,
                new_trajectory_witnesses=replayed,negative_control_rejected=True,positive_fixture_preserved=True,
                statistical_counts_and_fisher_recomputed=True,manifest_records_verified=record_hashes,actual_free_state_transition_replayed=framing,
                limitations=['Historical source identities stay historical; current binary replays semantic witnesses','Archived subspace certificates require the original P3 expression representation'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--worker',type=pathlib.Path,required=True);p.add_argument('--results',type=pathlib.Path,default=evidence.ROOT/'research/results/phase3');p.add_argument('--transition-worker',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path);a=p.parse_args()
    d=run(a.worker.resolve(),a.results,a.transition_worker)
    if a.output:evidence.save(a.output,d)
    print(json.dumps(d))
