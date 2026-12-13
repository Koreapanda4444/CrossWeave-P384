"""Independent C/Python replay of every intermediate original state pair."""
import subprocess
import sys
import evidence
sys.path.insert(0,str(evidence.ROOT/'tests'))
import reference


def create(value,delta,start,count,bound,worker):
    x=value.to_bytes(48,'little');xp=(value^delta).to_bytes(48,'little');a=reference.lanes(x);b=reference.lanes(xp)
    trace=[]
    for k in range(count+1):
        aa,bb=reference.serialize(a),reference.serialize(b)
        c=subprocess.check_output([str(worker),str(start),str(k),'0'],input=x+xp,timeout=5)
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
