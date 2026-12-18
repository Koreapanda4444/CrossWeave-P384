"""Evaluate the frozen candidate precondition before any longer-round sampling."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import json
from research.common import local_import as local_import
selection=local_import.module('selection')
from research.common import structure_records as evidence


def controls():
    # Synthetic records test ordering/filtering only, never a cipher relation.
    items=[dict(round_count=r,kind='exact_projection_relation',delta_hex=(1<<bit).to_bytes(48,'little').hex(),
                mask_hex=(1<<300).to_bytes(48,'little').hex(),fixture_only=True) for r in selection.ROUNDS for bit in range(5)]
    selected,rejected=selection.select(list(reversed(items)),lambda x:x.get('fixture_only') is True)
    assert len(selected)==20 and not rejected
    assert all(sum(x['round_count']==r for x in selected)==4 for r in selection.ROUNDS)
    assert selected==selection.select(items,lambda x:True)[0]
    invalid=dict(items[0],kind='isolated_sat_assignment');assert not selection.select([invalid],lambda x:True)[0]
    assert not selection.select([items[0]],lambda x:False)[0]
    return dict(cap_and_deterministic_ties=True,point_only_rejected=True,unverified_provenance_rejected=True,
                synthetic_records_are_not_research_candidates=True)


def run():
    path=evidence.ROOT/'research/phase3/manifests/selected-projections.json';m=json.loads(_relocate(path).read_text());rec=evidence.Record('selected-longer-round-confirmation',m)
    checks=controls()
    if m['selected']:raise ValueError('Nonempty candidate plan requires its actual verified projection evaluator')
    assert m['family_cells']==0 and m['planned_pairs']==0
    return rec.finish(dict(result_kind='not_run',planned_count=0,completed_count=0,statistical_family=None,
                          reason='No structurally supported projection hypothesis at any frozen longer round',
                          selection_controls=checks,random_filler_used=False,
                          limitations=['No longer-round non-significance or security claim is made from zero tests']))


if __name__=='__main__':
    d=run();evidence.save('research/results/phase3/selected-confirmation.json',d);print(d['result_kind'],d['reason'])
