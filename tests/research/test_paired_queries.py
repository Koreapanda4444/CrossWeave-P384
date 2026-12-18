"""Bounded exact paired queries, SMT-LIB retention and mandatory witness replay."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import copy
import hashlib
import pathlib
import time
import z3
from research.common import exact_records as evidence
from research.structural import bitvectors as model
from research.structural import replay as replay

QUERIES = (
    dict(id='p0-consistent',round_start=0,round_count=0,delta_bit=0,output_bit=0,value=1,timeout_ms=5000),
    dict(id='p0-inconsistent',round_start=0,round_count=0,delta_bit=0,output_bit=0,value=0,timeout_ms=5000),
    dict(id='p2-bit1-zero',round_start=0,round_count=2,delta_bit=383,output_bit=1,value=0,timeout_ms=5000),
    dict(id='p2-bit1-one',round_start=0,round_count=2,delta_bit=383,output_bit=1,value=1,timeout_ms=5000),
    dict(id='p16-bounded-probe',round_start=0,round_count=16,delta_bit=383,output_bit=1,value=1,timeout_ms=1),
)


def classification(result, reason):
    if result==z3.sat:
        return 'sat'
    if result==z3.unsat:
        return 'unsat'
    reason=reason.lower()
    if 'timeout' in reason or 'canceled' in reason:
        return 'timeout'
    if 'memory' in reason:
        return 'memory_limit'
    return 'unknown'


def solve(query, directory, worker):
    delta=(1<<query['delta_bit']).to_bytes(48,'little')
    x,xp,y,yp,link=model.paired(delta,query['round_start'],query['round_count'])
    bit=query['output_bit'];condition=z3.Extract(bit%64,bit%64,y[bit//64] ^ yp[bit//64]) == query['value']
    solver=z3.Solver();solver.set(timeout=query['timeout_ms'],random_seed=0,max_memory=1024)
    solver.add(*link,condition)
    # SMT-LIB includes the exact query and effective per-query options.
    smt=f'(set-option :timeout {query["timeout_ms"]})\n(set-option :random-seed 0)\n; API replay: solver.set(max_memory=1024) in MiB\n'+solver.to_smt2()
    path=directory/(query['id']+'.smt2');_relocate(path).write_text(smt)
    # Reject non-portable or invalid option serialization before accepting a result.
    parsed=z3.Solver();parsed.set(timeout=query['timeout_ms'],random_seed=0,max_memory=1024)
    parsed.from_string(smt)
    begun=time.monotonic()
    try:
        result=solver.check();reason=solver.reason_unknown() if result==z3.unknown else None
        verdict=classification(result,reason or '')
    except z3.Z3Exception as exc:
        if 'memory' not in str(_command_arg(exc)).lower():
            raise
        result=z3.unknown;verdict='memory_limit';reason=str(_command_arg(exc))
    row=dict(query=query,solver_result=verdict,reason_unknown=reason,elapsed_seconds=time.monotonic()-begun,
             smt_reparsed=True,smt_file=path.name,smt_sha256=hashlib.sha256(smt.encode()).hexdigest(),witness_file=None)
    if result==z3.sat:
        m=solver.model()
        def pack(expr):
            return b''.join(m.eval(v,model_completion=True).as_long().to_bytes(8,'little') for v in expr).hex()
        witness=dict(input_model='xor_pair',round_start=query['round_start'],round_count=query['round_count'],
            delta_hex=delta.hex(),input_hex=pack(x),input_prime_hex=pack(xp),output_hex=pack(y),output_prime_hex=pack(yp),
            condition=dict(kind='output_xor_bit',bit=bit,value=query['value']))
        row['replay']=replay.replay(witness,worker)
        row['witness_file']=query['id']+'.witness.json'
        evidence.save(directory/row['witness_file'],witness)
    return row


def run(worker, directory):
    begun=time.monotonic();_relocate(directory).mkdir(parents=True, exist_ok=True)
    rows=[solve(q,directory,worker) for q in QUERIES]
    assert [r['solver_result'] for r in rows[:4]]==['sat','unsat','sat','sat']
    # A bounded probe may be resolved by another machine: preserve actual status.
    witness=__import__('json').loads(_relocate(directory / 'p2-bit1-one.witness.json').read_text())
    mutations=[]
    w=copy.deepcopy(witness);w['input_prime_hex']=(int(w['input_prime_hex'],16)^1).to_bytes(48,'big').hex();mutations.append(w)
    w=copy.deepcopy(witness);w['output_hex']='00'*48;mutations.append(w)
    w=copy.deepcopy(witness);w['condition']['value']^=1;mutations.append(w)
    w=copy.deepcopy(witness);w['input_hex']=w['input_hex'][:-2];mutations.append(w)
    w=copy.deepcopy(witness);w['round_start']=15;w['round_count']=2;mutations.append(w)
    rejected=0
    for w in mutations:
        try:
            replay.replay(w,worker)
        except (ValueError,KeyError):
            rejected+=1
    assert rejected==len(mutations)
    # Deterministic parser contracts as distinct tests, not measured solver outcomes.
    assert classification(z3.unknown,'incomplete theory')=='unknown'
    assert classification(z3.unknown,'timeout')=='timeout'
    assert classification(z3.unknown,'max. memory exceeded')=='memory_limit'
    manifest=dict(input_model='six shared BV64 inputs plus explicitly XOR-linked six primed inputs',dataset_id='paired-query-v1',
                  round_start=None,round_count=None,planned_count=len(QUERIES),queries=list(QUERIES),
                  options=dict(random_seed=0,max_memory_mib=1024,timeout='per query; final probe 1ms'))
    return evidence.record('phase2-paired-replay',manifest,dict(queries=rows,rejected_mutations=rejected),begun,
            queries=len(rows),solver=z3.get_full_version(),limitations=['SAT proves existence, not frequency or attack cost',
            'P0 UNSAT applies only to that contradictory bit condition; unresolved bounded probe is not evidence of security',
            'Z3 max_memory=1024 MiB is solver-local; peak excludes child processes and external allocator overhead',
            'Classification parser tests are synthetic; query rows are actual solver results'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path)
    a=p.parse_args();d=run(a.worker.resolve(),a.output.parent/'paired-queries');evidence.save(a.output,d)
    print('phase2 pairs:',[(r['query']['id'],r['solver_result']) for r in d['counts_or_witness']['queries']])
