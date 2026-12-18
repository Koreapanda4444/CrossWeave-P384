
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import json
import os
import pathlib
import platform
import subprocess
import time
from research.common import exact_records as evidence


def run(build,output):
    begun=time.monotonic();plan=json.loads(_relocate(_REPO_ROOT / 'research/experiments/registrations/transcript/timing_manifest.json').read_text())
    env=os.environ.copy();affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else []
    if affinity:env['CW_AFFINITY_CPU']=str(_command_arg(affinity[0]))
    executable=evidence.executable(build,'scalar_timing')
    raw=subprocess.check_output([str(_command_arg(executable)),str(_command_arg(plan['observations_per_experiment']))],env=env,timeout=301,text=True)
    data=json.loads(raw);completed=sum(r['completed'] for r in data['experiments'])
    manifest=dict(plan,input_model='fixed public length/data, secret-key class or all-invalid tag mismatch class',planned_count=2*plan['observations_per_experiment'])
    result=evidence.record('phase2-timing',manifest,dict(measurement=data),begun,
        limitations=['Shared virtual host, scheduler/cache/frequency noise; one run; no formal timing-security conclusion','No detected signal is a negative observation under these conditions; a signal needs investigation, not an automatic exploit claim'])
    governor=pathlib.Path(f'/sys/devices/system/cpu/cpu{affinity[0]}/cpufreq/scaling_governor') if affinity else None
    result['environment']=dict(platform=platform.platform(), affinity_requested=affinity[:1], available_cpu_count=len(affinity), governor=_relocate(governor).read_text().strip() if governor and _relocate(governor).exists() else None, compiler=subprocess.check_output(['cc', '--version'], text=True).splitlines()[0], binary_sha256=__import__('hashlib').sha256(_relocate(executable).read_bytes()).hexdigest(), openssl=subprocess.check_output(['openssl', 'version'], text=True).strip())
    result.update(completed_count=completed,status='complete' if completed==manifest['planned_count'] else 'incomplete')
    evidence.save(output,result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args();r=run(a.build_dir,a.output);print(r['status'],r['completed_count'])
