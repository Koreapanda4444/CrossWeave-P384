"""One complete bounded component. Called in an isolated process group by orchestrate."""
import argparse
import json
import pathlib
import time
import campaign
import evidence


def run(kind,build,plan,output,resume,config="Release"):
    output.mkdir(parents=True,exist_ok=True);w=evidence.executable(build,'phase2_campaign_worker',config);a=evidence.executable(build,'phase2_analysis_worker',config);p=evidence.executable(build,'phase2_worker',config)
    smoke=plan['profile']=='smoke';begun=time.monotonic();b=plan['component_budgets_seconds'][kind]
    parent=output.parent
    def stream(worker,manifest,path,**kwargs):
        if smoke:manifest.pop('worker_memory_limit_bytes',None)
        return campaign.run(worker,manifest,path,**kwargs)
    if kind=='exact':
        import check_model,check_local,check_pairs,certify_p2
        records=[check_model.run(p),check_local.run(),check_pairs.run(p,output/'paired-queries'),certify_p2.run(p,output/'p2-certificate')]
        for i,r in enumerate(records):evidence.save(output/f'check-{i}.json',r)
        return dict(status='complete',planned_count=4,completed_count=4,records=[{k:r[k] for k in ('experiment_id','status','planned_count','completed_count')} for r in records])
    if kind=='fixed':
        m=campaign.fixed_manifest(plan['fixed_samples'],b)
        return stream(w,m,output,resume=resume,max_chunks=int(__import__('os').environ['CW_MAX_CHUNKS']) if 'CW_MAX_CHUNKS' in __import__('os').environ else None)
    if kind=='discovery':
        import selection
        m=campaign.discovery_manifest(plan['discovery_samples'],b)
        if smoke:m['cases']=[c for c in m['cases'] if c['delta_id'] in (0,63,186,383)]
        r=stream(w,m,output,resume=resume,max_chunks=int(__import__('os').environ['CW_MAX_CHUNKS']) if 'CW_MAX_CHUNKS' in __import__('os').environ else None)
        if r['status']=='complete':evidence.save(output/'selection.json',selection.select_discovery(r,expected_n=plan['discovery_samples']))
        return r
    if kind=='holdout':
        import selection
        s=json.loads((parent/'discovery'/'selection.json').read_text());m=selection.holdout_manifest(s,plan['holdout_samples'],b)
        return stream(w,m,output,resume=resume,max_chunks=int(__import__('os').environ['CW_MAX_CHUNKS']) if 'CW_MAX_CHUNKS' in __import__('os').environ else None)
    if kind=='constraints':
        import trails
        s=json.loads((parent/'discovery'/'selection.json').read_text());m=trails.make_manifest(s);m['total_budget_seconds']=b;m['workers']=plan['workers']
        if smoke:
            m['queries']=[dict(id='smoke-p0-sat',delta_hex=(1).to_bytes(48,'little').hex(),round_count=0,weight_bound=1),dict(id='smoke-p0-unsat',delta_hex=(1).to_bytes(48,'little').hex(),round_count=0,weight_bound=0)]
        return trails.run(p,m,output,resume=resume and (output/'trail-identity.json').exists())
    if kind=='linear':
        import analysis_campaigns as linear
        d=stream(a,linear.linear_manifest(plan['linear_discovery_samples']),output/'discovery',resume=resume and (output/'discovery'/'identity.json').exists())
        if d['status']!='complete':return d
        s=linear.linear_selection(d);evidence.save(output/'selection.json',s)
        h=stream(a,linear.linear_holdout_manifest(s,plan['linear_holdout_samples']),output/'holdout',resume=resume and (output/'holdout'/'identity.json').exists())
        return dict(status=h['status'],planned_count=d['planned_count']+h['planned_count'],completed_count=d['completed_count']+h['completed_count'],selection_hash=s['selection_hash'])
    if kind=='cubes':
        import cubes
        if smoke:cubes.check(a);return dict(status='complete',planned_count=48,completed_count=48,classification='small exact cube contract')
        return cubes.run(a)
    if kind=='rotation':
        import rotation
        d=stream(a,rotation.discovery_manifest(plan['rotation_discovery_samples']),output/'discovery',resume=resume and (output/'discovery'/'identity.json').exists())
        if d['status']!='complete':return d
        s=rotation.select(d);evidence.save(output/'selection.json',s)
        h=stream(a,rotation.holdout_manifest(s,n=plan['rotation_holdout_samples']),output/'holdout',resume=resume and (output/'holdout'/'identity.json').exists())
        return dict(status=h['status'],planned_count=d['planned_count']+h['planned_count'],completed_count=d['completed_count']+h['completed_count'],selection_hash=s['selection_hash'])
    if kind=='mode':
        import mode_checks,aead_game
        r=mode_checks.run(p);r['counts_or_witness']['oracle_contract']=aead_game.check();return r
    raise ValueError('unknown component')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--kind',required=True);p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--manifest',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);p.add_argument('--resume',action='store_true');p.add_argument('--config',default='Release');a=p.parse_args()
    try:
        r=run(a.kind,a.build_dir,json.loads(a.manifest.read_text()),a.output,a.resume,a.config)
        evidence.save(a.output/'result.json',r)
    except Exception as exc:
        evidence.save(a.output/'error.json',dict(status='error',error_type=type(exc).__name__,message=str(exc)));raise
    print(a.kind,r['status'],r['completed_count'],flush=True)
