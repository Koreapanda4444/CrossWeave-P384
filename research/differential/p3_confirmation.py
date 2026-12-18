"""Frozen marginal confirmations and same-base joint distribution."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, source_dir as _source_dir, command_arg as _command_arg
import argparse
import json
import math
import pathlib
import subprocess
import sys
from research.common import structure_records as evidence

from research.common import statistics as stats


def fisher(cells):
    """Two-sided conditional hypergeometric test, normalized log recurrence."""
    n=sum(cells);a=cells[2]+cells[3];b=cells[1]+cells[3];observed=cells[3]
    lo=max(0,a+b-n);hi=min(a,b);terms=[0.]
    for x in range(lo,hi):
        terms.append(terms[-1]+math.log(a-x)+math.log(b-x)-math.log(x+1)-math.log(n-a-b+x+1))
    maximum=max(terms);weights=[math.exp(t-maximum) for t in terms]
    threshold=terms[observed-lo];selected=[w for t,w in zip(terms,weights) if t<=threshold+1e-10]
    logtotal=maximum+math.log(sum(weights))
    selected_logs=[t for t in terms if t<=threshold+1e-10];m=max(selected_logs)
    return dict(null='A and B independent on same base',test='two-sided Fisher exact conditional test; stable numerical recurrence',
                log_p=min(0.,m+math.log(sum(math.exp(t-m) for t in selected_logs))-logtotal),family=1,
                observed_11=observed,expected_11_if_independent=a*b/n)


def run(diff_worker,joint_worker,manifest,work,resume=False,max_chunks=None):
    rec=evidence.Record('p3-independent-confirmation',manifest,[diff_worker,joint_worker]);_relocate(work).mkdir(parents=True, exist_ok=True)
    checkpoint=work/'checkpoint.json';identity=dict(manifest=evidence.digest(manifest),fingerprints=evidence.fingerprints(),git=evidence.git(),binaries=rec.base['binaries'])
    if _relocate(checkpoint).exists():
        if not resume:raise ValueError('existing confirmation requires resume')
        state=json.loads(_relocate(checkpoint).read_text());assert state['identity']==identity,'confirmation resume identity'
    else:state=dict(identity=identity,marginals={},joint_cells=[0]*4,completed_chunks=[],input_stream_sha256={})
    chunks=0
    for case in manifest['marginals']+[manifest['joint']]:
        name=case['case_id'];joint='joint' in case
        for dataset in case['datasets']:
            cell=f'{name}:{dataset}'
            if not joint:state['marginals'].setdefault(cell,dict(case_id=name,dataset=dataset,n=0,k=0))
            for chunk in range((case['samples']+4095)//4096):
                key=f'{cell}:{chunk}'
                if key in state['completed_chunks']:continue
                if max_chunks is not None and chunks>=max_chunks:
                    evidence.save(checkpoint,state);return rec.finish(dict(result_kind='sample_observation',state=state),status='partial',reason='explicit chunk interruption')
                n=min(4096,case['samples']-chunk*4096);raw=evidence.samples(name,0,3,dataset,chunk,n)
                if joint:command=[joint_worker]
                else:command=[diff_worker,'diff','0','3',(1<<case['input_bit']).to_bytes(48,'little').hex(),str(_command_arg(case['output_bit']))]
                result=json.loads(subprocess.check_output([str(_command_arg(x)) for x in command],input=raw,timeout=30));assert result['n']==n
                if joint:state['joint_cells']=[a+b for a,b in zip(state['joint_cells'],result['cells'])]
                else:state['marginals'][cell]['n']+=n;state['marginals'][cell]['k']+=result['counts'][0]
                state['completed_chunks'].append(key);state['input_stream_sha256'][key]=__import__('hashlib').sha256(raw).hexdigest();chunks+=1
                if chunks%16==0:evidence.save(checkpoint,state)
    evidence.save(checkpoint,state)
    marg=[dict(cell=v,statistics=stats.summarize(v['k'],v['n'],8)) for v in state['marginals'].values()]
    joint=state['joint_cells'];assert sum(joint)==manifest['joint']['samples']
    return rec.finish(dict(result_kind='sample_observation',planned_pairs=8*manifest['marginals'][0]['samples'],completed_pairs=sum(v['n'] for v in state['marginals'].values()),
                          marginals=marg,joint=dict(base_states=sum(joint),difference_evaluations=2*sum(joint),cells=joint,independence=fisher(joint)),
                          input_chunks=len(state['completed_chunks']),input_digest_manifest_sha256=evidence.digest(state['input_stream_sha256']),
                          limitations=['No exact P3 probability is inferred from samples','Marginal family eight and independence family one are separate','Domains and counts fixed before execution']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('diff_worker',type=pathlib.Path);p.add_argument('joint_worker',type=pathlib.Path)
    p.add_argument('--manifest', type=pathlib.Path, default=_source_dir(__file__) / 'manifests/confirmation.json');p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--work',type=pathlib.Path,required=True);p.add_argument('--resume',action='store_true');a=p.parse_args()
    d=run(a.diff_worker.resolve(), a.joint_worker.resolve(), json.loads(_relocate(a.manifest).read_text()), a.work, a.resume);evidence.save(a.output,d);print(d.get('completed_pairs'),d.get('joint'))
