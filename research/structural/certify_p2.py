"""Exact P2 projected-bit mechanism, shared-carry counts and rare full-state replay."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
from fractions import Fraction
import hashlib
from itertools import product
import pathlib
import time
import z3
from research.algebraic import carry_dp as carry_dp
from research.common import exact_records as evidence
from research.structural import bitvectors as model
from research.structural import replay as replay

EXPECTED = Fraction(279168614401,562949953421312)
MOMENTS = dict(A=Fraction(1,2**17),B=Fraction(1,2**11),C=Fraction(1,2**32),Z=Fraction(1,2),
               AZ=Fraction(1,2**18),AB=Fraction(1,2**28),ZC=Fraction(1,2**33),AZC=Fraction(1,2**50),C_without_B=Fraction(0))


def bit(value,index):
    return z3.Extract(index,index,value)


def symbolic_relations():
    u0,u2,u4,v1,v3,v5=z3.BitVecs('u0 u2 u4 v1 v3 v5',64)
    x=[u0 ^ model.local(v1,v3,0,0),v1,u2 ^ model.local(v3,v5,0,2),v3,
       u4 ^ model.local(v5,v1,0,4),v5]
    xp=list(x);xp[5]=xp[5] ^ (1<<63)
    u2p=u2 ^ (1<<26) ^ (1<<63) ^ (z3.ZeroExt(63,bit(v3,10)) << 10)
    u4p=u4 ^ (1<<28) ^ (z3.ZeroExt(63,bit(v1,52) ^ 1) << 63)
    even=list(x);evenp=list(xp)
    for i in (0,2,4):
        even[i]=even[i] ^ model.local(even[(i+1)%6],even[(i+3)%6],0,i)
        evenp[i]=evenp[i] ^ model.local(evenp[(i+1)%6],evenp[(i+3)%6],0,i)
    A=bit((u2+u4) ^ (u2p+u4p),45)
    B=bit((u4+u0) ^ (u4p+u0),39)
    C=bit((u4+u0) ^ (u4p+u0),60)
    Z=bit(u4,33)
    dw1=model.local(u2,u4,0,1) ^ model.local(u2p,u4p,0,1)
    dw3=model.local(u4,u0,0,3) ^ model.local(u4p,u0,0,3)
    y,yp=model.permute(x,0,2),model.permute(xp,0,2)
    D=bit(y[0] ^ yp[0],1)
    return (
        ('even-coordinate-differences',z3.Or(even[0] != u0,even[2] != u2,even[4] != u4,
             evenp[0] != u0,evenp[2] != u2p,evenp[4] != u4p)),
        ('local-projected-terms',z3.Or(bit(dw1,45) != A,bit(dw3,39) != B,bit(dw3,60) != C,bit(dw3,7) != 0)),
        ('full-p2-projected-path',D != A ^ B ^ (Z & C)),
        ('C-implies-B',z3.And(C == 1,B == 0)),
    )


def prove(name, counterexample, directory):
    solver=z3.Solver();solver.set(timeout=10000,random_seed=0,max_memory=1024)
    solver.add(counterexample)
    smt='(set-option :timeout 10000)\n(set-option :random-seed 0)\n; API replay: solver.set(max_memory=1024) in MiB\n'+solver.to_smt2()
    path=directory/(name+'.smt2');_relocate(path).write_text(smt)
    parsed=z3.Solver();parsed.from_string(smt)
    begun=time.monotonic();verdict=solver.check()
    if verdict != z3.unsat:
        raise AssertionError(f'{name}: {verdict}; {solver.reason_unknown()}')
    return dict(id=name,status='unsat',elapsed_seconds=time.monotonic()-begun,smt_file=path.name,
                smt_sha256=hashlib.sha256(smt.encode()).hexdigest(),smt_reparsed=True)


def components(data):
    s=evidence.reference.lanes(data);sp=list(s);sp[5] ^= 1<<63
    u=list(s);up=list(sp)
    for i in (0,2,4):
        u[i] ^= evidence.reference.f(u[(i+1)%6],u[(i+3)%6],0,i)
        up[i] ^= evidence.reference.f(up[(i+1)%6],up[(i+3)%6],0,i)
    mask=(1<<64)-1
    first=((u[2]+u[4])&mask) ^ ((up[2]+up[4])&mask)
    second=((u[4]+u[0])&mask) ^ ((up[4]+up[0])&mask)
    a,b,c,z=(first>>45)&1,(second>>39)&1,(second>>60)&1,(u[4]>>33)&1
    return dict(A=a,B=b,C=c,Z=z,D=a ^ b ^ (z & c))


def rare_fixtures(worker, directory):
    records=[]
    for number,u2 in enumerate((0,((1<<45)-(1<<28)) ^ (1<<33)),1):
        u4=1<<33;u0=((1<<60)-(1<<28)) ^ u4;v1=1<<52;v3=v5=0
        f=evidence.reference.f
        state=evidence.reference.serialize([u0 ^ f(v1,v3,0,0),v1,u2 ^ f(v3,v5,0,2),v3,u4 ^ f(v5,v1,0,4),v5])
        prime=(int.from_bytes(state,'little') ^ (1<<383)).to_bytes(48,'little')
        terms=components(state)
        assert terms==dict(A=number-1,B=1,C=1,Z=1,D=number-1)
        expected=[evidence.oracle(s,0,2) for s in (state,prime)]
        assert evidence.c_batch(worker,[state,prime],0,2)==expected
        assert [model.concrete(s,0,2) for s in (state,prime)]==expected
        witness=dict(input_model='xor_pair',round_start=0,round_count=2,delta_hex=(1<<383).to_bytes(48,'little').hex(),
                     input_hex=state.hex(),input_prime_hex=prime.hex(),output_hex=expected[0].hex(),output_prime_hex=expected[1].hex(),
                     condition=dict(kind='output_xor_bit',bit=1,value=number-1))
        replay.replay(witness,worker)
        x,xp,y,yp,link=model.paired((1<<383).to_bytes(48,'little'),0,2,name=f'rare{number}')
        solver=z3.Solver();solver.set(timeout=5000,random_seed=0,max_memory=1024);solver.add(*link)
        solver.add(*[lane==value for lane,value in zip(x,evidence.reference.lanes(state))])
        solver.add(bit(y[0] ^ yp[0],1)==number-1)
        assert solver.check()==z3.sat
        m=solver.model()
        for expr,actual in ((y,expected[0]),(yp,expected[1])):
            assert evidence.reference.serialize([m.eval(v).as_long() for v in expr])==actual
        path=directory/f'rare-{number}.witness.json';evidence.save(path,witness)
        records.append(dict(case=number,components=terms,witness_file=path.name,python_c_z3=True,
                            constrained_solver_status='sat',coordinates={k:hex(v) for k,v in dict(u0=u0,u2=u2,u4=u4,v1=v1,v3=v3,v5=v5).items()}))
    return records


def run(worker, directory):
    begun=time.monotonic();_relocate(directory).mkdir(parents=True, exist_ok=True)
    proofs=[prove(name,expr,directory) for name,expr in symbolic_relations()]
    certificates=[]
    for a,b,c in product((0,1),repeat=3):
        cert=carry_dp.certificate(carry_dp.count_window((a,b,c,c)))
        assert cert['denominator']==2**96
        assert Fraction(cert['reduced_fraction'])==EXPECTED
        assert {k:Fraction(v) for k,v in cert['moments'].items()}==MOMENTS
        moments={k:Fraction(v) for k,v in cert['moments'].items()}
        p=moments['A']+moments['B']-2*moments['AB']-moments['ZC']+2*moments['AZC']
        assert p==EXPECTED
        certificates.append(cert)
    fixtures=rare_fixtures(worker,directory)
    samples=evidence.states()+[hashlib.shake_256(b'CrossWeave/phase2/P2-path-check\0'+
        evidence.SEED.to_bytes(8,'little')+i.to_bytes(4,'little')).digest(48) for i in range(128)]
    primes=[(int.from_bytes(s,'little') ^ (1<<383)).to_bytes(48,'little') for s in samples]
    outputs=evidence.c_batch(worker,samples,0,2);output_primes=evidence.c_batch(worker,primes,0,2)
    for x,xp,y,yp in zip(samples,primes,outputs,output_primes):
        assert evidence.oracle(x,0,2)==y and evidence.oracle(xp,0,2)==yp
        assert components(x)['D']==((y[0] ^ yp[0])>>1)&1
    manifest=dict(input_model='uniform full 384-bit state, XOR E383; P2 output projection bit1',
                  dataset_id='p2-exact-certificate-v1',round_start=0,round_count=2,
                  planned_count=len(proofs)+len(certificates)+len(fixtures)+len(samples),
                  options=dict(random_seed=0,proof_timeout_ms=10000,max_memory_mib=1024,
                               carry_start=28,carry_stop=60,initial_conditions=8,fixture_solver_timeout_ms=5000))
    counts=dict(probability=str(_command_arg(EXPECTED)),probability_float=float(EXPECTED),projected_correlation=str(_command_arg(1-2*EXPECTED)),
                proof_queries=proofs,carry_certificates=certificates,rare_fixtures=fixtures,path_pair_replays=len(samples),
                formula='2^-11 + 2^-17 - 2^-27 - 2^-33 + 2^-49')
    return evidence.record('phase2-p2-exact-certificate',manifest,counts,begun,queries=len(proofs)+len(fixtures),
        solver=z3.get_full_version(),limitations=['Exact count applies to uniform full-state P2, start r0, XOR E383 and bit1 projection only',
        'DP preserves shared u4; no independence product between the adders or round Markov assumption',
        'Rare fixtures exercise C=1 but do not estimate its frequency',
        'E383 is in the fixed IV area of the AEAD initial state; nonce choice does not directly realize this difference',
        'No P12/P16 distinguisher, key recovery, forgery or AEAD security bound follows'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path)
    a=p.parse_args();d=run(a.worker.resolve(),a.output.parent/'p2-certificate');evidence.save(a.output,d)
    print('P2 exact certificate:',d['status'],d['counts_or_witness']['probability'])
