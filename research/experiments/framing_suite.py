
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse,hashlib,json,pathlib,subprocess,time
from research.common.baseline_inputs import identity, save
from research.structural import local_relations as local_relations; from research.differential import fixed_hypothesis as fixed_hypothesis; from research.differential import baseline_sampling as experiments; from research.aead import framing as framing

def run(args):
    start=time.monotonic();deadline=start+min(1800,max(0,args.budget));full=args.mode=='full'
    folder=args.output.parent;_relocate(folder).mkdir(parents=True, exist_ok=True)
    result=dict(**identity(),status='incomplete',mode=args.mode,budget_seconds=min(1800,max(0,args.budget)),components={},runner_sha256={})
    for p in (args.worker,args.local_runner,args.framing_runner,args.omitted_ad):result['runner_sha256'][p.name]=hashlib.sha256(_relocate(p).read_bytes()).hexdigest()
    def flush():result['elapsed_seconds']=time.monotonic()-start;save(args.output,result)
    def remaining():
        left=deadline-time.monotonic()
        if left<=0:raise TimeoutError('overall research budget exhausted')
        return left
    flush()
    try:
        result['components']['omitted_ad']=json.loads(subprocess.check_output([str(_command_arg(args.omitted_ad))],timeout=remaining()))
        result['components']['local']=local_relations.run(args.local_runner,full,deadline,folder/('local-'+args.mode+'.json'));flush()
        if result['components']['local']['status']!='complete':raise TimeoutError('local component incomplete')
        remaining()
        result['components']['fixed']=fixed_hypothesis.run(args.worker,deadline,full,folder/('fixed-'+args.mode+'.json'));flush()
        if full:
            result['components']['search']=experiments.search(args.worker,deadline,folder/'search-full.json');flush()
        framing.selftest();remaining()
        result['components']['framing']=framing.run(args.framing_runner,deadline,full,folder/('framing-'+args.mode+'.json'));flush()
        result['components']['nonce_reuse']=framing.nonce_reuse(args.aead_runner);remaining()
        result['status']='complete' if all(c.get('status','complete')=='complete' for c in result['components'].values()) else 'incomplete'
    except (TimeoutError,subprocess.TimeoutExpired,KeyboardInterrupt) as e:result['interruption']=str(_command_arg(e)) or 'keyboard interruption'
    flush();return result

def selected(result):
    out=json.loads(json.dumps(result));local=out['components'].get('local',{})
    if 'rows' in local:
        rows=local.pop('rows');local['checked_positions']=len(rows)
        local['all_position_histogram_totals']={key:[sum(row['counts'][key][j] for row in rows) for j in range(2)] for key in ('a','b')}
        local['full_rows_location']='Reproduce with research-full; complete raw result is written under build/'
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['smoke','full'],required=True)
    for name in ('worker','local-runner','framing-runner','omitted-ad','aead-runner'):p.add_argument('--'+name,type=pathlib.Path,required=True)
    p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--selected',type=pathlib.Path);p.add_argument('--budget',type=float,default=1800);a=p.parse_args()
    result=run(a)
    if a.selected:save(a.selected,selected(result))
    print(json.dumps({'status':result['status'],'mode':a.mode,'elapsed_seconds':result['elapsed_seconds'],'components':list(result['components'])}))
    raise SystemExit(0 if result['status']=='complete' else 2)
