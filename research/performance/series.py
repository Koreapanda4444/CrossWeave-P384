"""One bounded pilot/confirmation series; low performance is never retried."""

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
import sys
import time
from research.common import structure_records as evidence
from research.common import execution as execution


def run(build,results):
    plan_path=_source_dir(__file__)/'manifests/performance.json';plan=json.loads(_relocate(plan_path).read_text())
    binding=json.loads(_relocate(plan_path.parent / 'performance-confirmation-binaries.json').read_text())
    work=build/'performance-series';_relocate(work).mkdir(parents=True, exist_ok=True);begun=time.monotonic();rows=[]
    for phase in ['pilot','confirmation']:
        for name,sha in binding['benchmark_binaries'].items():assert evidence.sha(build/name)==sha
        output=results/('performance-'+phase+'.json')
        if _relocate(output).exists():raise ValueError('performance result exists; no automatic repetition')
        command=[sys.executable,_REPO_ROOT / 'research/performance/fixed_measurements.py','--baseline',build/'fixed_baseline_benchmark',
                 '--candidate',build/'fixed_candidate_benchmark','--baseline-object',build/'CMakeFiles/fixed_baseline.dir/baseline_p384.c.o',
                 '--candidate-object',build/'CMakeFiles/fixed_candidate.dir/fixed_candidate.c.o','--manifest',plan_path,'--phase',phase,'--output',output,'--checkpoint',work/(phase+'.checkpoint.json')]
        remaining=plan['candidate_total_measurement_seconds']-(time.monotonic()-begun)
        r=execution.bounded(command,min(plan['run_seconds'],remaining),4*1024**3,work/(phase+'.log'));rows.append(dict(phase=phase,execution=r))
        evidence.save(work/'series.json',dict(executions=rows,elapsed_seconds=time.monotonic()-begun))
        if r['status']!='complete':raise RuntimeError('bounded performance series did not complete; partial raw checkpoint preserved')
        print(phase,'complete',flush=True)
    return dict(status='complete',executions=rows,elapsed_seconds=time.monotonic()-begun,
                measurement_repetition_after_low_performance=False,selection_source='confirmation only')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',type=pathlib.Path,required=True);p.add_argument('--results',type=pathlib.Path,default=evidence.ROOT/'research/results/phase3');a=p.parse_args()
    d=run(a.build_dir.resolve(),a.results.resolve());evidence.save(a.results/'performance-series.json',d);print(d['elapsed_seconds'])
