"""One finite group for the integrated campaign; writes only below its output."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, source_dir as _source_dir
import argparse
import json
import pathlib
from research.common import structure_records as evidence


def run(kind,worker,diff_worker,joint_worker,transition_worker,work,archives):
    _relocate(work).mkdir(parents=True, exist_ok=True)
    if kind=='baseline':
        from tests.research import check_execution as check_execution; from tests.research import check_dag as check_dag; from tests.research import check_counting as check_counting; from research.structural import local_constraints as local_constraints; from tests.research import check_constraints as check_constraints; from tests.research import check_decomposition as check_decomposition; from tests.research import check_repro as check_repro
        return dict(execution=check_execution.run(),dag=check_dag.run(worker),counting=check_counting.run(),
                    local=local_constraints.run(),constraints=check_constraints.run(worker),decomposition=check_decomposition.run(worker),repro=check_repro.run())
    if kind=='counts':
        from research.structural import count_events as count_events
        return count_events.run(worker,work/'queries')
    if kind=='constraints':
        from research.structural import solver_campaign as solver_campaign; from research.structural import scoped_bounds as scoped_bounds
        base=_source_dir(__file__)/'manifests'
        comparison=solver_campaign.run(worker, json.loads(_relocate(base / 'comparison.json').read_text()), work / 'comparison')
        longer=solver_campaign.run(worker, json.loads(_relocate(base / 'longer-conditions.json').read_text()), work / 'longer')
        return dict(comparison=comparison,longer=longer,scoped_counts=scoped_bounds.run(worker))
    if kind=='statistics':
        from research.differential import p3_confirmation as confirm
        return confirm.run(diff_worker, joint_worker, json.loads(_relocate(_source_dir(__file__) / 'manifests/confirmation.json').read_text()), work / 'chunks')
    if kind=='mode':
        from tests.research import check_modes as check_modes; from tests.research import check_framing as check_framing; from tests.research import check_mode_review as check_mode_review; from research.aead import usage_accounting as usage_accounting
        return dict(wide=check_modes.run(worker),framing=check_framing.run(transition_worker),
                    independent_review=check_mode_review.run(32),usage=usage_accounting.run())
    if kind=='performance':
        from research.evidence import replay_structure as archive
        return archive.performance_replay(archives)
    if kind=='replay':
        from research.evidence import replay_structure as archive
        return archive.run(worker,archives,transition_worker)
    raise ValueError('unknown campaign group')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['baseline','counts','constraints','statistics','mode','performance','replay'])
    for name in ['worker','diff-worker','joint-worker','transition-worker','work','output']:
        p.add_argument('--'+name,type=pathlib.Path,required=True)
    p.add_argument('--archives',type=pathlib.Path,default=evidence.ROOT/'research/results/phase3');a=p.parse_args()
    m=dict(input_model='integrated finite campaign group',group=a.kind,performance_policy='archive replay of completed step96; no repeated measurement used to change frozen decision')
    rec=evidence.Record('integrated-'+a.kind,m,[a.worker,a.diff_worker,a.joint_worker,a.transition_worker])
    result=run(a.kind,a.worker.resolve(),a.diff_worker.resolve(),a.joint_worker.resolve(),a.transition_worker.resolve(),a.work,a.archives)
    evidence.save(a.output,rec.finish(dict(result_kind='sample_observation',group_result=result)));print(a.kind,'complete')
