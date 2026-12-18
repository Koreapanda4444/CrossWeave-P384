
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, source_dir as _source_dir, command_arg as _command_arg
import argparse
import json
import pathlib
import sys
from research.common import structure_records as evidence
from research.common import execution as execution


def run(worker,output):
    plan=json.loads(_relocate(_source_dir(__file__) / 'manifests/counts.json').read_text())
    rec=evidence.Record('p3-event-counts',plan,[worker]);_relocate(output).mkdir(parents=True, exist_ok=True);rows=[]
    for task in plan['queries']:
        target=output/(task['id']+'.json')
        target.unlink(missing_ok=True)
        cmd=[sys.executable,_REPO_ROOT / 'research/structural/count_child.py',str(_command_arg(task['event'])),task['mode'],worker,target]
        result=execution.bounded(cmd,task['seconds'],1536*1024**2,output/(task['id']+'.log'))
        rows.append(dict(query=task, execution=result, result=json.loads(_relocate(target).read_text()) if _relocate(target).exists() else None))
    return rec.finish(dict(result_kind='certified_interval',planned_count=len(plan['queries']),completed_count=len(rows),queries=rows,
                           pac={'status':'not_run','reason':'Optional PAC backend not installed or validated; no epsilon/delta estimate claimed'},
                           limitations=['An execution timeout is not an exact count','Narrow probability bounds are not promised; unclassified mass remains explicit']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    d=run(a.worker.resolve(),a.worker.resolve().parent/'phase3-count-runs');evidence.save(a.output,d);print([(r['query']['id'],r['execution']['status']) for r in d['queries']])
