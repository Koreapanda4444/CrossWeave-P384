"""Frozen paired-block ABBA protocol. A gate pass is conditional on correctness checks."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import hashlib
import json
import math
import pathlib
import random
import statistics
import subprocess
import time
from research.common import exact_records as evidence


def quantile(values,p):
    x=sorted(values);i=(len(x)-1)*p;lo=int(i);hi=min(lo+1,len(x)-1)
    return x[lo]+(x[hi]-x[lo])*(i-lo)


def object_text(path):
    raw=subprocess.check_output(['size',str(_command_arg(path))],text=True)
    return int(raw.splitlines()[1].split()[0])


def run(build):
    begun=time.monotonic();plan=json.loads(_relocate(_REPO_ROOT / 'research/experiments/registrations/transcript/performance_manifest.json').read_text());deadline=begun+plan['budget_seconds']
    binaries=dict(baseline=evidence.executable(build,'crossweave_benchmark'),candidate=evidence.executable(build,'scalar_candidate_benchmark'))
    blocks=[];raw=[]
    for index in range(plan['blocks']):
        samples={label:{(n,op):[] for n in plan['message_bytes'] for op in plan['operations']} for label in binaries}
        for label in plan['order_per_block']:
            for n in plan['message_bytes']:
                remaining=deadline-time.monotonic()
                if remaining<=0:raise TimeoutError('paired measurement budget exhausted')
                row=json.loads(subprocess.check_output([str(_command_arg(binaries[label])),'CrossWeave',str(_command_arg(plan['ad_bytes'])),str(_command_arg(n))],text=True,timeout=remaining))
                assert row['failure_output_unchanged'] and row['checksum']>0
                raw.append(dict(block=index,variant=label,measurement=row))
                for op in plan['operations']:samples[label][(n,op)]+=row[op+'_ns']
        block=[]
        for n in plan['message_bytes']:
            for op in plan['operations']:
                a=statistics.median(samples['baseline'][(n,op)]);b=statistics.median(samples['candidate'][(n,op)])
                block.append(dict(message_bytes=n,operation=op,baseline_ns=a,candidate_ns=b,ratio=a/b))
        blocks.append(block)
    rng=random.Random(plan['bootstrap_seed']);bootstrap=[[] for _ in range(8)];geo=[]
    logs=[[math.log(c['ratio']) for c in b] for b in blocks]
    for _ in range(plan['bootstrap_repetitions']):
        indices=[rng.randrange(len(blocks)) for _ in blocks]
        means=[sum(logs[j][i] for j in indices)/len(indices) for i in range(8)]
        for i,x in enumerate(means):bootstrap[i].append(math.exp(x))
        geo.append(math.exp(sum(means)/8))
    conditions=[]
    for i,c in enumerate(blocks[0]):
        ratios=[b[i]['ratio'] for b in blocks]
        conditions.append(dict(message_bytes=c['message_bytes'],operation=c['operation'],paired_ratios=ratios,
           ratio_geometric_mean=math.exp(sum(math.log(x) for x in ratios)/len(ratios)),median=statistics.median(ratios),
           log_ratio_variance=statistics.variance(math.log(x) for x in ratios),interval99=[quantile(bootstrap[i],.005),quantile(bootstrap[i],.995)]))
    size_base=object_text(build/'CMakeFiles/crossweave.dir/src/crossweave_p384.c.o')
    size_candidate=object_text(build/'CMakeFiles/scalar_candidate.dir/scalar_candidate.c.o')
    interval=[quantile(geo,.005),quantile(geo,.995)]
    passed=interval[0]>=1.05 and all(c['interval99'][0]>=.97 for c in conditions) and size_candidate<=2*size_base
    manifest=dict(plan,input_model='same host/compiler/API boundary; paired ABBA encryption and valid decryption',planned_count=plan['blocks']*len(plan['order_per_block'])*len(plan['message_bytes']))
    r=evidence.record('phase2-scalar-paired-performance',manifest,dict(conditions=conditions,blocks=blocks,geometric_ratio=math.exp(sum(sum(x) for x in logs)/(8*len(logs))),geometric_interval99=interval,object_text_bytes=dict(baseline=size_base,candidate=size_candidate),performance_gate_passed=passed,raw_invocations=raw),begun,
         limitations=['Bootstrap99% is a finite-sample estimate with9 blocks; shared-host drift/noise remains','Candidate only eligible after all independent correctness/negative/sanitizer checks','Object text includes read-only tables; different architectures and compilers may differ'])
    r['binary_sha256']={k:hashlib.sha256(_relocate(p).read_bytes()).hexdigest() for k,p in binaries.items()};return r

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args();r=run(a.build_dir);evidence.save(a.output,r);print('paired gate',r['counts_or_witness']['performance_gate_passed'],r['counts_or_witness']['geometric_interval99'])
