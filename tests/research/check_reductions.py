
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import pathlib
import subprocess
import sys
import z3
from research.structural import dag as dag
from research.common import structure_records as evidence
from research.structural import projection_reductions as reductions

from research.structural import bitvectors as model

from tests import reference as reference


def bridges(directory):
    y=[z3.BitVec(f'Y{i}',64) for i in range(6)];x=list(y)
    for i in (0,2,4):x[i]=x[i]^model.local(x[(i+1)%6],x[(i+3)%6],0,i)
    proofs=[]
    for delta in (0,1<<186,1<<187):
        xx=[v^z3.BitVecVal((delta>>(64*i))&((1<<64)-1),64) for i,v in enumerate(x)]
        yy=[v^z3.BitVecVal((delta>>(64*i))&((1<<64)-1),64) for i,v in enumerate(y)]
        for i in (0,2,4):xx[i]=xx[i]^model.local(xx[(i+1)%6],xx[(i+3)%6],0,i)
        s=z3.Solver();s.set(timeout=5000);s.add(z3.Or(*[a!=b for a,b in zip(xx,yy)]))
        path=directory/f'coordinate-{delta.bit_length()}.smt2';_relocate(path).write_text(s.to_smt2());verdict=str(_command_arg(s.check()));assert verdict=='unsat'
        proofs.append(dict(delta=hex(delta),verdict=verdict,file=path.name,sha256=evidence.sha(path),independently_checked_proof=False))
    return proofs


def run(worker,directory):
    _relocate(directory).mkdir(parents=True, exist_ok=True)
    m=dict(planned_count=2*134,input_model='uniform post-even coordinates; bijective original 384-bit state',cases=reductions.CASES)
    rec=evidence.Record('reduced-p3-expressions',m,[worker]);proofs=bridges(directory)
    g,roots=reductions.joint();raw=evidence.samples('coordinate-validation',0,3,0,0,128)
    values=[int.from_bytes(raw[i:i+48],'little') for i in range(0,len(raw),48)]+[1<<(64*i+63) for i in range(6)]
    inputs=[reductions.original(g,y) for y in values]
    base=subprocess.check_output([str(_command_arg(worker)),'0','3','0'],input=b''.join(inputs),timeout=30)
    result=[]
    for index,(bit,target) in enumerate(reductions.CASES):
        prime=[(int.from_bytes(x,'little')^(1<<bit)).to_bytes(48,'little') for x in inputs]
        paired=subprocess.check_output([str(_command_arg(worker)),'0','3','0'],input=b''.join(prime),timeout=30)
        for j,y in enumerate(values):
            expected=((int.from_bytes(base[48*j:48*j+48],'little')^int.from_bytes(paired[48*j:48*j+48],'little'))>>target)&1
            assert g.evaluate(y)[roots[index]]==expected
            assert model.concrete(inputs[j],0,3)==base[48*j:48*j+48]
        og,ori=dag.event(bit,target)
        result.append(dict(input_bit=bit,output_bit=target,original_nodes=len(og.cone([ori])),original_support=len(og.support([ori])),
                           reduced_nodes=len(g.cone([roots[index]])),reduced_support=len(g.support([roots[index]])),
                           absent_coordinates=sorted(set(range(384))-set(g.support([roots[index]])))))
    counter=None
    for j,y in enumerate(values):
        vals=g.evaluate(y);a,b=(vals[r] for r in roots)
        if a!=b:counter=dict(input_hex=inputs[j].hex(),A=a,B=b);break
    assert counter is not None
    return rec.finish(dict(result_kind='exact_identity',completed_count=len(values)*2,coordinate_bridge_queries=proofs,
        expressions=result,same_input_event_identity=False,identity_counterexample=counter,
        algebraic_argument='Even coordinates U_i=X_i XOR f(odd neighbours) are involutive for fixed odds, preserve E186/E187, and preserve uniform measure; finish the actual odd updates then r1/r2.',
        limitations=['Gate semantics and coordinate bridge establish the reduction; finite C/BV checks are additional controls','UNSAT bridge results have no independent proof checker','Unequal events do not establish unequal marginal probabilities or absence of another symmetry']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    d=run(a.worker.resolve(),a.output.parent/'coordinate-proofs');evidence.save(a.output,d);print(d['expressions'])
