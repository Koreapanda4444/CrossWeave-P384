"""One finite group for the integrated campaign; writes only below its output."""
import argparse
import json
import pathlib
import evidence


def run(kind,worker,diff_worker,joint_worker,transition_worker,work,archives):
    work.mkdir(parents=True,exist_ok=True)
    if kind=='baseline':
        import check_execution,check_dag,check_counting,local_constraints,check_constraints,check_decomposition,check_repro
        return dict(execution=check_execution.run(),dag=check_dag.run(worker),counting=check_counting.run(),
                    local=local_constraints.run(),constraints=check_constraints.run(worker),decomposition=check_decomposition.run(worker),repro=check_repro.run())
    if kind=='counts':
        import count_events
        return count_events.run(worker,work/'queries')
    if kind=='constraints':
        import solver_campaign,scoped_bounds
        base=pathlib.Path(__file__).parent/'manifests'
        comparison=solver_campaign.run(worker,json.loads((base/'comparison.json').read_text()),work/'comparison')
        longer=solver_campaign.run(worker,json.loads((base/'longer-conditions.json').read_text()),work/'longer')
        return dict(comparison=comparison,longer=longer,scoped_counts=scoped_bounds.run(worker))
    if kind=='statistics':
        import confirm
        return confirm.run(diff_worker,joint_worker,json.loads((pathlib.Path(__file__).parent/'manifests/confirmation.json').read_text()),work/'chunks')
    if kind=='mode':
        import check_modes,check_framing,check_mode_review,usage_accounting
        return dict(wide=check_modes.run(worker),framing=check_framing.run(transition_worker),
                    independent_review=check_mode_review.run(32),usage=usage_accounting.run())
    if kind=='performance':
        import archive
        return archive.performance_replay(archives)
    if kind=='replay':
        import archive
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
