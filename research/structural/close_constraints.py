"""Closing replay: finite existing regression corpus; direct assignments, not new SMT searches."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate
import argparse
import copy
import hashlib
import json
import pathlib
import time
from research.common import exact_records as evidence
from research.structural import bitvectors as model
from research.structural import replay as replay


def run(build,source,output):
    begun=time.monotonic();deadline=begun+30;_relocate(output).mkdir(parents=True, exist_ok=True)
    data=json.loads(_relocate(source).read_text());rows=data['counts_or_witness']['queries'];states=evidence.states()
    grouped={}
    for row in rows:
        q=row['query'];grouped.setdefault((q['delta_hex'],q['round_count']),[]).append(row)
    assert len(grouped)==28 and len(rows)==112
    worker=evidence.executable(build,'permutation_worker');screened=0;certificates=[];witnesses=[];summary=[]
    for (delta_hex,rounds),questions in grouped.items():
        if time.monotonic()>=deadline:break
        delta=bytes.fromhex(delta_hex);primes=[bytes(a^b for a,b in zip(s,delta)) for s in states]
        values=evidence.c_batch(worker,states+primes,0,rounds);n=len(states)
        weights=[(int.from_bytes(values[i],'little')^int.from_bytes(values[i+n],'little')).bit_count() for i in range(n)]
        index=min(range(n),key=lambda i:(weights[i],i));screened+=n
        summary.append(dict(delta_hex=delta_hex,round_count=rounds,corpus_pairs=n,minimum_weight=weights[index],selected_input_index=index))
        eligible=[row for row in questions if weights[index]<=row['query']['weight_bound']]
        if not eligible:continue
        x,xp=states[index],primes[index];y,yp=values[index],values[index+n]
        assert evidence.oracle(x,0,rounds)==y and evidence.oracle(xp,0,rounds)==yp
        assert model.concrete(x,0,rounds)==y and model.concrete(xp,0,rounds)==yp
        base=dict(input_model='xor_pair',round_start=0,round_count=rounds,delta_hex=delta_hex,input_hex=x.hex(),input_prime_hex=xp.hex(),output_hex=y.hex(),output_prime_hex=yp.hex())
        witnesses.append(dict(round_count=rounds,delta_hex=delta_hex,input_index=index,hamming_weight=weights[index]))
        for row in eligible:
            q=row['query'];assert row['solver_result']!='unsat','direct assignment contradicts UNSAT'
            w=dict(base,condition=dict(kind='hamming_weight_le',bound=q['weight_bound']))
            checked=replay.replay(w,worker)
            filename=q['id']+'.witness.json';assert pathlib.Path(filename).name==filename
            evidence.save(output/filename,w)
            certificates.append(dict(query=q,solver_result=row['solver_result'],resolution='sat_by_checked_assignment',
                witness_file=filename,observed_weight=weights[index],replay=checked,bv_concrete_evaluation=True))
    manifest=dict(input_model='existing28 deterministic model-check states per delta/round; minimum full-output HW, first input index breaks ties', planned_count=28 * 28, dataset_id='closing-replay-existing-model-corpus', options=dict(budget_seconds=30, additional_smt_solver_queries=0), source_query_result_sha256=hashlib.sha256(_relocate(source).read_bytes()).hexdigest())
    r=evidence.record('phase2-direct-constraint-witness-replay',manifest,dict(screening=summary,queries=certificates,unique_satisfying_pairs=witnesses,
        resolved_query_count=len(certificates),unresolved_after_scan=112-len(certificates),smt_solver_queries=0),begun,queries=2*screened+2*len(certificates),solver=__import__('z3').get_full_version(),limitations=[
        'Original solver verdicts remain unchanged; assignments were verified by independent Python, production C and concrete BV64 evaluation',
        'A checked assignment proves satisfiability only, not probability, optimum weight, AEAD attack or absence of witnesses in unresolved cases',
        'Existing regression inputs are reused for existence checks; they are not new independent statistical samples'])
    r.update(completed_count=screened,status='complete' if screened==784 else 'incomplete')
    evidence.save(output/'result.json',r);return r

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--source',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args();r=run(a.build_dir,a.source,a.output);print(r['status'],r['counts_or_witness']['resolved_query_count'])
