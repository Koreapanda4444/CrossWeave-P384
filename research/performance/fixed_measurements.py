"""Frozen single-candidate ABBA measurements and paired bootstrap decision."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import json
import math
import os
import pathlib
import platform
import random
import statistics
import subprocess
import time
from research.common import structure_records as evidence


def quantile(x,p):
    x=sorted(x);i=(len(x)-1)*p;lo=int(i);hi=min(lo+1,len(x)-1)
    return x[lo]+(x[hi]-x[lo])*(i-lo)


def text_size(path):
    raw=subprocess.check_output(['size',str(_command_arg(path))],text=True)
    return int(raw.splitlines()[1].split()[0])


def intervals(blocks,plan):
    logs=[[math.log(c['ratio']) for c in block] for block in blocks]
    rng=random.Random(plan['bootstrap_seed']);samples=[[] for _ in range(8)];geo=[]
    for _ in range(plan['bootstrap_repetitions']):
        indices=[rng.randrange(len(blocks)) for _ in blocks]
        means=[sum(logs[j][i] for j in indices)/len(indices) for i in range(8)]
        for i,m in enumerate(means):samples[i].append(math.exp(m))
        geo.append(math.exp(sum(means)/8))
    alpha=(1-plan['confidence'])/2
    return [dict(condition=blocks[0][i]['condition'],point=math.exp(sum(row[i] for row in logs)/len(logs)),
                 interval=[quantile(samples[i],alpha),quantile(samples[i],1-alpha)]) for i in range(8)],dict(
                 point=math.exp(sum(map(sum,logs))/(8*len(logs))),interval=[quantile(geo,alpha),quantile(geo,1-alpha)])


def environment():
    affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else []
    selected=affinity[:1]
    if selected:os.sched_setaffinity(0,set(selected))
    info=pathlib.Path('/proc/cpuinfo');cpu=None
    if _relocate(info).exists():
        cpu=next((s.split(':', 1)[1].strip() for s in _relocate(info).read_text().splitlines() if s.startswith('model name')), None)
    clock=pathlib.Path(f'/sys/devices/system/cpu/cpu{selected[0]}/cpufreq/scaling_cur_freq') if selected else None
    governor=clock.with_name('scaling_governor') if clock else None
    return dict(platform=platform.platform(), cpu=cpu, available_affinity=affinity, requested_affinity=selected, observed_clock_khz=_relocate(clock).read_text().strip() if clock and _relocate(clock).exists() else None, governor=_relocate(governor).read_text().strip() if governor and _relocate(governor).exists() else None, load_average=os.getloadavg() if hasattr(os, 'getloadavg') else None, compiler=subprocess.check_output(['cc', '--version'], text=True).splitlines()[0], openssl=subprocess.check_output(['openssl', 'version'], text=True).strip())


def run(baseline,candidate,base_object,candidate_object,plan,phase,checkpoint=None):
    rec=evidence.Record('fixed-round-performance-'+phase,plan,[baseline,candidate]);begun=time.monotonic()
    env=environment();raw=[];blocks=[];binaries={'A':baseline,'B':candidate}
    def flush():
        if checkpoint:evidence.save(checkpoint,dict(rec.base,status='partial',phase=phase,completed_invocations=len(raw),blocks=blocks,raw_invocations=raw))
    flush()
    for block in range(plan['blocks']):
        measurements={label:{(n,op):[] for n in plan['message_bytes'] for op in plan['operations']} for label in binaries}
        for position,label in enumerate(plan['order']):
            for n in plan['message_bytes']:
                remaining=plan['run_seconds']-(time.monotonic()-begun)
                if remaining<=0:raise TimeoutError('frozen performance budget')
                case=f'performance-{phase}-block{block}-position{position}-message{n}'
                test_key=evidence.samples(case,0,0,0,0,1)[:16].hex()
                process_env=os.environ.copy();process_env['CW_P3_TEST_KEY_HEX']=test_key
                row=json.loads(subprocess.check_output([str(_command_arg(binaries[label])),'CrossWeave',str(_command_arg(plan['ad_bytes'])),str(_command_arg(n))],text=True,timeout=remaining,env=process_env))
                assert row['failure_output_unchanged'] and row['checksum']>0
                raw.append(dict(block=block,position=position,variant=label,input_case_id=case,test_key_hex=test_key,measurement=row))
                flush()
                for op in plan['operations']:measurements[label][(n,op)] += row[op+'_ns']
        rows=[]
        for n in plan['message_bytes']:
            for op in plan['operations']:
                a=statistics.median(measurements['A'][(n,op)]);b=statistics.median(measurements['B'][(n,op)])
                rows.append(dict(condition=dict(message_bytes=n,operation=op),baseline_ns=a,candidate_ns=b,ratio=a/b))
        blocks.append(rows)
    conditions,geo=intervals(blocks,plan);size_a=text_size(base_object);size_b=text_size(candidate_object)
    passed=geo['interval'][0]>=plan['geometric_lower_min'] and all(x['interval'][0]>=plan['condition_lower_min'] for x in conditions) and size_b<=plan['max_text_ratio']*size_a
    latencies={}
    for label,exe in binaries.items():
        latencies[label]={}
        for mode in ['P12','P16']:
            remaining=plan['run_seconds']-(time.monotonic()-begun)
            if remaining<=0:raise TimeoutError('performance deadline includes summaries and latency checks')
            latencies[label][mode]=json.loads(subprocess.check_output([str(_command_arg(exe)),mode,'0','0'],text=True,timeout=min(30,remaining)))
    return rec.finish(dict(result_kind='sample_observation',completed_count=len(raw),planned_count=plan['blocks']*4*len(plan['message_bytes']),
                          phase=phase,environment=env,blocks=blocks,conditions=conditions,geometric_ratio=geo,
                          object_text_bytes=dict(baseline=size_a,candidate=size_b),performance_gate_passed=passed,
                          decision_eligible=phase=='confirmation',raw_invocations=raw,permutation_latencies=latencies,
                          limitations=['Pilot never authorizes adoption','One shared host/compiler; observed affinity is not frequency isolation','Pointwise condition intervals are not simultaneous intervals','Paired-block bootstrap estimates uncertainty; no strict throughput guarantee']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=pathlib.Path,required=True);p.add_argument('--candidate',type=pathlib.Path,required=True)
    p.add_argument('--baseline-object',type=pathlib.Path,required=True);p.add_argument('--candidate-object',type=pathlib.Path,required=True)
    p.add_argument('--manifest',type=pathlib.Path,required=True);p.add_argument('--phase',choices=['pilot','confirmation'],required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--checkpoint',type=pathlib.Path,required=True);a=p.parse_args()
    d=run(a.baseline.resolve(), a.candidate.resolve(), a.baseline_object, a.candidate_object, json.loads(_relocate(a.manifest).read_text()), a.phase, a.checkpoint);evidence.save(a.output,d);print(d['geometric_ratio'],d['performance_gate_passed'])
