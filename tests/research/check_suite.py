"""Deterministic opt-in checks, with results outside historical evidence files."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import argparse
import pathlib
from research.common import structure_records as evidence


def run(suite,worker,transition):
    if suite=='structural':
        from tests.research import check_dag as check_dag; from tests.research import check_counting as check_counting; from research.structural import local_constraints as local_constraints; from tests.research import check_constraints as check_constraints; from tests.research import check_decomposition as check_decomposition
        return dict(dag=check_dag.run(worker),counting=check_counting.run(),local=local_constraints.run(),
                    incremental=check_constraints.run(worker),decomposition=check_decomposition.run(worker))
    if suite=='mode':
        from tests.research import check_modes as check_modes; from tests.research import check_framing as check_framing; from tests.research import check_mode_review as check_mode_review; from research.aead import mode_bounds as mode_bounds
        return dict(wide=check_modes.run(worker),framing=check_framing.run(transition),review=check_mode_review.run(1),bounds=mode_bounds.checks())
    if suite=='repro':
        from tests.research import check_execution as check_execution; from tests.research import check_repro as check_repro
        return dict(execution=check_execution.run(),real_processes=check_repro.run())
    if suite=='selection':
        from research.differential import selected_confirmation as selected_confirmation
        return selected_confirmation.run()
    if suite=='archive':
        from research.evidence import replay_structure as archive
        return dict(witnesses=archive.run(worker,evidence.ROOT/'research/results/phase3',transition),performance=archive.performance_replay(evidence.ROOT/'research/results/phase3'))
    if suite=='smoke':return {name:run(name,worker,transition) for name in ['structural','mode','repro','selection','archive']}
    raise ValueError('unknown deterministic suite')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite',choices=['structural','mode','repro','selection','archive','smoke'],required=True)
    p.add_argument('--worker',type=pathlib.Path,required=True);p.add_argument('--transition-worker',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    m=dict(input_model='finite deterministic regressions',suite=a.suite)
    r=evidence.Record('phase3-'+a.suite,m,[a.worker,a.transition_worker]);d=run(a.suite,a.worker.resolve(),a.transition_worker.resolve())
    evidence.save(a.output,r.finish(dict(result_kind='sample_observation',checks=d)));print(a.suite,'passed')
