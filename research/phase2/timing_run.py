import argparse
import json
import os
import pathlib
import platform
import subprocess
import time
import evidence


def run(build,output):
    begun=time.monotonic();plan=json.loads(pathlib.Path(__file__).with_name('timing_manifest.json').read_text())
    env=os.environ.copy();affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else []
    if affinity:env['CW_AFFINITY_CPU']=str(affinity[0])
    executable=evidence.executable(build,'phase2_timing')
    raw=subprocess.check_output([str(executable),str(plan['observations_per_experiment'])],env=env,timeout=301,text=True)
    data=json.loads(raw);completed=sum(r['completed'] for r in data['experiments'])
    manifest=dict(plan,input_model='fixed public length/data, secret-key class or all-invalid tag mismatch class',planned_count=2*plan['observations_per_experiment'])
    result=evidence.record('phase2-timing',manifest,dict(measurement=data),begun,
        limitations=['Shared virtual host, scheduler/cache/frequency noise; one run; no formal timing-security conclusion','No detected signal is a negative observation under these conditions; a signal needs investigation, not an automatic exploit claim'])
    governor=pathlib.Path(f'/sys/devices/system/cpu/cpu{affinity[0]}/cpufreq/scaling_governor') if affinity else None
    result['environment']=dict(platform=platform.platform(),affinity_requested=affinity[:1],available_cpu_count=len(affinity),
        governor=governor.read_text().strip() if governor and governor.exists() else None,
        compiler=subprocess.check_output(['cc','--version'],text=True).splitlines()[0],
        binary_sha256=__import__('hashlib').sha256(executable.read_bytes()).hexdigest(),
        openssl=subprocess.check_output(['openssl','version'],text=True).strip())
    result.update(completed_count=completed,status='complete' if completed==manifest['planned_count'] else 'incomplete')
    evidence.save(output,result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args();r=run(a.build_dir,a.output);print(r['status'],r['completed_count'])
