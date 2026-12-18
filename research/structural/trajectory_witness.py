"""Independent C/Python replay of every intermediate original state pair."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import subprocess
import sys
from research.common import structure_records as evidence

from tests import reference as reference


def create(value,delta,start,count,bound,worker):
    x=value.to_bytes(48,'little');xp=(value^delta).to_bytes(48,'little');a=reference.lanes(x);b=reference.lanes(xp)
    trace=[]
    for k in range(count+1):
        aa,bb=reference.serialize(a),reference.serialize(b)
        c=subprocess.check_output([str(_command_arg(worker)),str(_command_arg(start)),str(_command_arg(k)),'0'],input=x+xp,timeout=5)
        assert c==aa+bb
        trace.append(dict(round_boundary=start+k,state=aa.hex(),prime=bb.hex()))
        if k<count:
            a=reference.round_state(a,start+k);b=reference.round_state(b,start+k)
    hw=(int.from_bytes(aa,'little')^int.from_bytes(bb,'little')).bit_count();assert hw<=bound
    return dict(result_kind='sat_witness',input_hex=x.hex(),input_prime_hex=xp.hex(),delta_hex=delta.to_bytes(48,'little').hex(),
                round_start=start,round_count=count,bound=bound,output_hw=hw,output_hex=aa.hex(),output_prime_hex=bb.hex(),intermediates=trace,c_python_replayed=True)


def verify(w,worker):
    got=create(int.from_bytes(bytes.fromhex(w['input_hex']),'little'),int.from_bytes(bytes.fromhex(w['delta_hex']),'little'),w['round_start'],w['round_count'],w['bound'],worker)
    for k in ('input_prime_hex','output_hex','output_prime_hex','output_hw','intermediates'):assert w[k]==got[k],k
    return got
