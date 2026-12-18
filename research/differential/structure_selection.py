"""Require an interval-specific structural relation before new confirmation."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import json
import pathlib
from research.common import structure_records as evidence

ROUNDS=(4,6,8,12,16)
KINDS=('exact_projection_relation','checked_intermediate_condition')


def select(candidates,verify):
    eligible=[];rejected=[]
    for item in candidates:
        reason=None
        if item.get('round_count') not in ROUNDS:reason='outside frozen round set'
        elif item.get('kind') not in KINDS:reason='isolated point or unsupported heuristic is not a structural projection relation'
        elif not verify(item):reason='structural provenance verification failed'
        else:
            delta=int.from_bytes(bytes.fromhex(item['delta_hex']),'little');mask=int.from_bytes(bytes.fromhex(item['mask_hex']),'little')
            if len(bytes.fromhex(item['delta_hex']))!=48 or len(bytes.fromhex(item['mask_hex']))!=48 or delta==0 or mask==0:reason='invalid full-state delta/mask'
        if reason:rejected.append(dict(candidate=item,reason=reason))
        else:eligible.append(item)
    eligible.sort(key=lambda x:(x['round_count'],KINDS.index(x['kind']),int.from_bytes(bytes.fromhex(x['delta_hex']),'little'),int.from_bytes(bytes.fromhex(x['mask_hex']),'little')))
    chosen=[]
    for r in ROUNDS:chosen.extend([x for x in eligible if x['round_count']==r][:4])
    return chosen,rejected


def run():
    paths=[evidence.ROOT/'research/results/phase3'/name for name in ['p3-reductions.json','solver-comparison.json','solver-longer.json','scoped-bounds.json']]
    m=dict(input_model='uniform original states; delta/output-mask parity',rounds=ROUNDS,max_per_round=4,
           datasets=[0,1,2,3],samples_per_cell=1<<20,source_sha256={p.name:evidence.sha(p) for p in paths},
           criterion='an exact projected relation or verified intermediate condition at the selected actual interval; no isolated full-state assignment')
    rec=evidence.Record('structural-projection-selection',m)
    # No solved long-interval relation was produced. Finite subspace minima are
    # individual examples, and the P3 relation stops before all selected rounds.
    candidates=[]
    for path in paths[1:3]:
        data=json.loads(_relocate(path).read_text())
        for row in data['queries']:
            result=row.get('result')
            if result and result.get('projection_relation'):candidates.append(result['projection_relation'])
    chosen,rejected=select(candidates,lambda x:False)
    assert not chosen
    return rec.finish(dict(result_kind='heuristic_candidate',planned_count=20,completed_count=0,selected=chosen,rejected=rejected,
                          available_relation_count=len(candidates),family_cells=0,planned_confirmation_pairs=0,
                          counts_by_round={str(_command_arg(r)):0 for r in ROUNDS},
                          reasons=['P3 exact-coordinate relation does not supply a round4/6/8/12/16 projection relation',
                                   '80 exact solver attempts yielded no satisfying path or proved projected condition',
                                   'Scoped exhaustive minima are specific inputs, not uniform-input projection evidence'],
                          limitations=['Zero candidates is a valid finite selection outcome','No random padding candidates or repeated406-delta scan']))


if __name__=='__main__':
    d=run();evidence.save('research/phase3/manifests/selected-projections.json',dict(d['manifest'],selected=d['selected'],family_cells=0,planned_pairs=0))
    evidence.save('research/results/phase3/projection-selection.json',d);print(d['counts_by_round'])
