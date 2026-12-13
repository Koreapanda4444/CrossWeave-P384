"""Deterministic opt-in checks, with results outside historical evidence files."""
import argparse
import pathlib
import evidence


def run(suite,worker,transition):
    if suite=='structural':
        import check_dag,check_counting,local_constraints,check_constraints,check_decomposition
        return dict(dag=check_dag.run(worker),counting=check_counting.run(),local=local_constraints.run(),
                    incremental=check_constraints.run(worker),decomposition=check_decomposition.run(worker))
    if suite=='mode':
        import check_modes,check_framing,check_mode_review,mode_bounds
        return dict(wide=check_modes.run(worker),framing=check_framing.run(transition),review=check_mode_review.run(1),bounds=mode_bounds.checks())
    if suite=='repro':
        import check_execution,check_repro
        return dict(execution=check_execution.run(),real_processes=check_repro.run())
    if suite=='selection':
        import selected_confirmation
        return selected_confirmation.run()
    if suite=='archive':
        import archive
        return dict(witnesses=archive.run(worker,evidence.ROOT/'research/results/phase3',transition),performance=archive.performance_replay(evidence.ROOT/'research/results/phase3'))
    if suite=='smoke':return {name:run(name,worker,transition) for name in ['structural','mode','repro','selection','archive']}
    raise ValueError('unknown deterministic suite')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite',choices=['structural','mode','repro','selection','archive','smoke'],required=True)
    p.add_argument('--worker',type=pathlib.Path,required=True);p.add_argument('--transition-worker',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    m=dict(input_model='finite deterministic regressions',suite=a.suite)
    r=evidence.Record('phase3-'+a.suite,m,[a.worker,a.transition_worker]);d=run(a.suite,a.worker.resolve(),a.transition_worker.resolve())
    evidence.save(a.output,r.finish(dict(result_kind='sample_observation',checks=d)));print(a.suite,'passed')
