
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
from research.common import structure_records as evidence
from research.aead import wide_mode as wide_mode
from tests.research import check_ideal_mode as check_ideal_mode


def run(worker):
    m=dict(input_model='R/I-Q/I-PQ actual384-bit mode; finite boundary regressions; independent8-bit toy controls',planned_count=3*36,models=['R','I-Q','I-PQ'],lengths=[0,1,15,16,17,32])
    aead=worker.parent/('aead_runner.exe' if worker.suffix=='.exe' else 'aead_runner')
    if not _relocate(aead).is_file():aead=worker.parents[2]/'aead_runner'
    rec=evidence.Record('correlated-ideal-model-contract', m, [worker] + ([aead] if _relocate(aead).is_file() else []));rows=[];c_aead=0
    raw=evidence.samples('actual-Q-controls',12,4,0,0,64)
    c=subprocess.check_output([str(_command_arg(worker)),'12','4','0'],input=raw,timeout=10)
    for i in range(64):
        x=int.from_bytes(raw[48*i:48*i+48],'little');y=wide_mode.actual_q(x)
        assert y.to_bytes(48,'little')==c[48*i:48*i+48] and wide_mode.actual_q(y,True)==x
    for label in m['models']:
        mode=wide_mode.Mode(label,0x4357504833303236);checks=0
        for ai,a in enumerate(m['lengths']):
            for mi,n in enumerate(m['lengths']):
                case=f'wide-{label}-ad{a}-message{n}'
                generated=evidence.samples(case,0,16,0,0,1);key=generated[:16];nonce=generated[16:32]
                ad=bytes(range(a));message=bytes((i*7+3)&255 for i in range(n));before=mode.primitive.sigma
                c,t=mode.encrypt(key,nonce,ad,message)
                assert mode.primitive.sigma-before==a//16+n//16+4
                assert mode.decrypt(key,nonce,ad,c,t)==message
                bad=bytes([t[0]^1])+t[1:];assert mode.decrypt(key,nonce,ad,c,bad) is None
                assert mode.decrypt(key,nonce,ad,c,bad) is None # repeated failed verification is allowed
                if label=='R':
                    assert (c,t)==wide_mode.reference.encrypt(key,nonce,ad,message)
                    if _relocate(aead).is_file():
                        actual=subprocess.check_output([str(_command_arg(aead)),key.hex(),nonce.hex(),ad.hex(),message.hex()],text=True,timeout=5).splitlines()
                        assert actual==[c.hex(),t.hex(),message.hex()];c_aead+=1
                checks+=1
        game=wide_mode.Game(mode,bytes(16),1);c,t=game.challenge(bytes(16),b'',b'a',b'b')
        for action in [lambda:game.challenge(bytes(16),b'',b'a',b'b'),lambda:game.verify(bytes(16),b'',c,t),lambda:game.challenge(bytes([1])*16,b'',b'',b'a')]:
            try:action()
            except ValueError:pass
            else:raise AssertionError('game boundary not enforced')
        assert game.verify(bytes(16),b'',c,bytes([t[0]^1])+t[1:]) is None
        rows.append(dict(model=label,cases=checks,internal_sigma=mode.primitive.sigma))
    return rec.finish(dict(result_kind='sample_observation',completed_count=108,actual_q_c_python_cases=64,r_c_python_aead_cases=c_aead,models=rows,toy_controls=check_ideal_mode.run(1),
                          limitations=['Actual-width R is independently compared with the established Python oracle; C correctness baseline is separate','Ideal experiments use deterministic test instantiations of uniform-rank lazy sampling','No complete mode security theorem follows from round trips']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();d=run(a.worker.resolve());evidence.save(a.output,d);print(d['completed_count'])
