"""One disposable exact paired query; parent enforces a whole-process deadline."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
import json
import pathlib
import sys
import time
begun=time.monotonic()
if sys.platform.startswith('linux') and '--sanitizer-replay' not in sys.argv:
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(1536*1024**2,1536*1024**2))
import z3
from research.common import exact_records as evidence
from research.structural import bitvectors as model
from research.structural import replay as replay


def run(q,worker):
    delta=bytes.fromhex(q['delta_hex'])
    x,xp,y,yp,links=model.paired(delta,0,q['round_count'])
    bits=[(z3.Extract(j,j,a ^ b)==1,1) for a,b in zip(y,yp) for j in range(64)]
    solver=z3.Solver();solver.set(timeout=max(1,int((14.0-(time.monotonic()-begun))*1000)),random_seed=0,max_memory=1280)
    solver.add(*links,z3.PbLe(bits,q['weight_bound']))
    verdict=solver.check();reason=solver.reason_unknown() if verdict==z3.unknown else None
    status=str(_command_arg(verdict))
    if verdict==z3.unknown:
        status='memory_limit' if reason and 'memory' in reason.lower() else ('timeout' if reason and ('timeout' in reason.lower() or 'canceled' in reason.lower()) else 'unknown')
    result=dict(solver_result=status,reason_unknown=reason,query=q,elapsed_seconds=time.monotonic()-begun,solver_version=z3.get_full_version(),options=dict(random_seed=0,max_memory_mib=1280,whole_process_deadline_seconds=15,address_space_cap_mib=None if '--sanitizer-replay' in sys.argv else 1536))
    if verdict==z3.sat:
        m=solver.model()
        def pack(state):return b''.join(m.eval(v,model_completion=True).as_long().to_bytes(8,'little') for v in state).hex()
        witness=dict(input_model='xor_pair',round_start=0,round_count=q['round_count'],delta_hex=q['delta_hex'],input_hex=pack(x),input_prime_hex=pack(xp),output_hex=pack(y),output_prime_hex=pack(yp),condition=dict(kind='hamming_weight_le',bound=q['weight_bound']))
        result['replay']=replay.replay(witness,worker);result['witness']=witness
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--query',required=True);p.add_argument('--worker',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);p.add_argument('--sanitizer-replay',action='store_true');a=p.parse_args()
    try:r=run(json.loads(a.query),a.worker.resolve())
    except (MemoryError,z3.Z3Exception) as exc:
        if 'memory' not in str(_command_arg(exc)).lower() and not isinstance(exc,MemoryError):raise
        r=dict(solver_result='memory_limit',reason_unknown=str(_command_arg(exc)),elapsed_seconds=time.monotonic()-begun)
    evidence.save(a.output,r)
