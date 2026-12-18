
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
import argparse
import pathlib
import subprocess
from research.common import structure_records as evidence
from research.aead import framing_lemmas as framing_lemmas
from research.aead import wide_mode as wide_mode


def pre_map(state,cipher,n,full):
    s=bytearray(state);s[:n]=cipher[:n]
    if not full:s[n]^=0x80
    s[47]^=0x21 if full else 0x22
    return bytes(s)


def run(worker):
    m=dict(input_model='arbitrary original384-bit pre-states and ciphertext fragments, not hidden-key reachable histories',planned_count=256,lengths=[0,1,15,16],states=64)
    rec=evidence.Record('framing-transition-lemmas',m,[worker]);raw=evidence.samples('message-prestate-controls',0,12,0,0,64)
    ciphertext=evidence.samples('message-cipher-controls',0,12,0,0,64);checked=0
    for i in range(64):
        state=raw[48*i:48*i+48];cipher=ciphertext[48*i:48*i+16]
        for n in m['lengths']:
            full=int(n==16);actual=subprocess.check_output([str(_command_arg(worker)),str(_command_arg(n)),str(_command_arg(full))],input=state+cipher,timeout=5)
            assert actual==wide_mode.reference.permute(pre_map(state,cipher,n,full),12);checked+=1
    a=bytes(48);b=bytearray(48);b[0]=0x80;b[47]=0x03;b=bytes(b);c=bytes(16)
    aa=pre_map(a,c,16,True);bb=pre_map(b,c,0,False);assert aa==bb
    ca=subprocess.check_output([str(_command_arg(worker)),'16','1'],input=a+c,timeout=5)
    cb=subprocess.check_output([str(_command_arg(worker)),'0','0'],input=b+c,timeout=5)
    assert ca==cb==wide_mode.reference.permute(aa,12)
    counter=dict(first_prestate=a.hex(),first_length=16,first_full=True,first_cipher=c.hex(),
                 second_prestate=b.hex(),second_length=0,second_full=False,second_cipher='',
                 identical_primitive_input=aa.hex(),identical_poststate=ca.hex(),
                 scope='single message-full vs message-tail transition, freely chosen pre-states',
                 hidden_key_history_reachability='not established',complete_aead_transcript_collision=False,forgery_claim=False)
    return rec.finish(dict(result_kind='exact_identity',completed_count=checked,actual_width_cases=checked,independent_small_model=framing_lemmas.run(),
                          free_state_counterexample=counter,
                          algebraic_lemmas=['For fixed K, initialization maps distinct N to distinct full states by bijection and fixed XOR',
                          'AD maps merge iff their original state XOR framed absorption inputs are equal',
                          'Message maps sharing P12 merge iff overwritten/padded rate coordinates and domain-adjusted surviving capacity coordinates are equal, including unequal lengths',
                          'For fixed K, full final-state transition is injective; tag truncation is not'],
                          limitations=['Canonical external framing does not imply hidden primitive-input path injectivity','No hidden capacity reachability or whole-AEAD forgery follows from free-state coalescence']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();d=run(a.worker.resolve());evidence.save(a.output,d);print(d['actual_width_cases'],d['independent_small_model'])
