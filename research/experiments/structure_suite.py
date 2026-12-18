"""Execute a frozen command manifest; full manifests are supplied explicitly."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import argparse
import json
import pathlib
import sys
from research.common import structure_records as evidence
from research.common import execution as execution


def resolve(template,suite,build,output,config):
    context=dict(python=sys.executable,source=str(_command_arg(evidence.ROOT)),build=str(_command_arg(build.resolve())),output=str(_command_arg(output.resolve())),config=config)
    binaries=[]
    for name in ['worker','diff_worker','joint_worker','transition_worker']:
        base=build;stem=dict(worker='permutation_worker', diff_worker='campaign_worker', joint_worker='joint_worker', transition_worker='transition_worker')[name]
        choices=[base/stem,base/(stem+'.exe'),base/config/(stem+'.exe')]
        path=next((p.resolve() for p in choices if _relocate(p).is_file()), None)
        if path is None:raise FileNotFoundError(stem)
        context[name]=str(_command_arg(path));binaries.append(str(_command_arg(path)))
    tasks=template['tasks'] if suite=='full' else template['smoke_tasks']
    return dict(source_manifest_sha256=evidence.digest(template), suite=suite, wall_seconds=template['wall_seconds'] if suite == 'full' else template['smoke_wall_seconds'], memory_bytes=template['memory_bytes'], max_workers=2, binaries=binaries, archive_files={p.name: evidence.sha(p) for p in _glob_paths(evidence.ROOT / 'research/results/phase3', '*.json', recursive=False)}, tasks=[dict(id=t['id'], seconds=t['seconds'], command=[str(_relocate(pathlib.Path(s.format_map(context)))) if s.format_map(context).startswith(str(evidence.ROOT) + '/') else s.format_map(context) for s in t['command']]) for t in tasks])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite', choices=['smoke','full'], required=True)
    p.add_argument('--build-dir',type=pathlib.Path,required=True);p.add_argument('--config',default='Release')
    p.add_argument('--manifest',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--resume',action='store_true');a=p.parse_args()
    template=json.loads(_relocate(a.manifest).read_text());m=resolve(template,a.suite,a.build_dir,a.output,a.config)
    if not m['tasks']: raise ValueError('empty research plan')
    rec=evidence.Record('integrated-'+a.suite,m,m['binaries'])
    state=execution.campaign(m,a.output,a.resume)
    successful=sum(x['status']=='complete' for x in state['results'])
    status='complete' if successful==state['planned_count'] else 'partial'
    evidence.save(a.output/'summary.json',rec.finish(dict(result_kind='sample_observation',planned_count=state['planned_count'],completed_count=state['completed_count'],
                  successful_group_count=successful,group_executions=state['results'],canonical_manifest_sha256=evidence.digest(template)),status=status,reason='finite integrated dispatch ended'))
    print(json.dumps(dict(status=status,completed=state['completed_count'],successful=successful,planned=state['planned_count'])))
    if status!='complete':raise SystemExit(1)
