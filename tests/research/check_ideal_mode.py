"""Bounded independent toy checks and actual finite fresh-output fibre counts."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
from collections import Counter
from fractions import Fraction
import json
import pathlib
from research.aead import ideal_mode as toy


def run(tables=32):
    records=[];checked=0;false_tags=0
    inputs=[(0,0),(1,1),(2,2),(5,3)]
    for model in ['I-Q','I-PQ']:
        for index in range(tables):
            # Distinct reproducible table domains; no cryptographic randomness claim.
            seed=int.from_bytes(__import__('hashlib').shake_256(b'CrossWeave/phase3/toy/'+model.encode()+index.to_bytes(4,'little')).digest(16),'little')
            p=toy.Primitive(model,seed);mode=toy.ToyMode(p)
            for key in range(4):
                for nonce in range(4):
                    for ad,al in inputs:
                        for message,ml in inputs:
                            c,t=mode.encrypt(key,nonce,ad,al,message,ml)
                            assert mode.decrypt(key,nonce,ad,al,c,ml,t)==message
                            for wrong in range(4):
                                if wrong!=t:assert mode.decrypt(key,nonce,ad,al,c,ml,wrong) is None;false_tags+=1
                            checked+=1
            inverse_order_counterexample=None
            for x in range(256):
                a=p.apply(x,public=True);assert p.apply(a,inverse=True,public=True)==x
                b=p.apply(x,long=True,public=True);assert p.apply(b,long=True,inverse=True,public=True)==x
                assert b==p.Q(a)
                wrong=p.Q(p.p.call(b,True),True)
                if wrong!=x:inverse_order_counterexample=dict(x=x,wrong=wrong)
            assert inverse_order_counterexample is not None
            assert len(p.p.forward)==len(p.p.backward)==256
            game=toy.LRGame(mode,1,1);c,t=game.challenge(0,0,0,0,1,1)
            try:game.challenge(0,0,0,0,1,1)
            except ValueError:pass
            else:raise AssertionError('nonce reuse allowed')
            try:game.verify(0,0,0,c,1,t)
            except ValueError:pass
            else:raise AssertionError('exact response accepted')
            assert game.verify(0,0,0,c,1,t^1) is None
            records.append(dict(model=model,index=index,seed=hex(seed),p_table_entries=len(p.p.forward),q_random=p.q is not None,
                                internal_permutation_calls=p.sigma,public_queries=p.q_public,
                                incorrect_inverse_order_rejected=inverse_order_counterexample))
    # Actual count of every possible tag fibre after removing deterministic used outputs.
    fibres=[]
    for used_count in [0,1,7,63,127]:
        remaining=[y for y in range(256) if y>=used_count]
        for key in range(4):
            h=Counter((toy.fixed_q(y)&3)^key for y in remaining)
            assert max(h.values())<=64
            fibres.append(dict(used_outputs=used_count,key=key,counts=dict(h),upper=str(_command_arg(Fraction(64,256-used_count)))))
    return dict(status='complete',result_kind='sample_observation',toy_state_bits=8,random_table_pairs=2*tables,
                independently_seeded_p_tables=2*tables,independently_seeded_q_tables=tables,completed_short_transcripts=checked,wrong_tags_rejected=false_tags,
                table_records=records,fresh_fibre_exhaustive_counts=fibres,
                limitations=['Deterministic finite toy instantiations are not a proof at384 bits','Fixed toy Q is rotate3 XORa7, not the real four-round Q','No privacy/authenticity advantage is inferred from these controls'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--tables',type=int,default=32);p.add_argument('--output',type=pathlib.Path);a=p.parse_args();d=run(a.tables)
    if a.output:_relocate(a.output).write_text(json.dumps(d, indent=2) + '\n')
    print(d['completed_short_transcripts'])
