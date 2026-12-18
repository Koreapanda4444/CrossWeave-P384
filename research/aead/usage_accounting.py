"""Exact partial-event arithmetic; no operation limits from an incomplete theorem."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from research.common import structure_records as evidence
from research.aead import mode_bounds as mode_bounds


def run():
    m=dict(input_model='independent uniform128-bit user keys and one shared primitive table',targets=[32,48,64],complete_mode_theorem=False)
    rec=evidence.Record('usage-and-multiuser-accounting',m)
    collision=[dict(users=u,collision_union_bound=str(_command_arg(mode_bounds.independent_key_collision(u,128))),scope='same-key event only, not complete AEAD advantage') for u in [2,256,65536,1<<32]]
    assert collision[0]['collision_union_bound']==f'1/{1<<128}'
    assert mode_bounds.independent_key_collision(1,128)==0
    return rec.finish(dict(result_kind='conditional_theorem',key_collision_event_bounds=collision,
                          key_lifetime_inversion=dict(result_kind='not_run',targets={str(_command_arg(t)):'not_run: complete privacy/authenticity bound unavailable' for t in m['targets']}),
                          operating_limits_issued=False,actual_r_model_bound='unknown',ideal_iq_complete_bound='unknown',ideal_ipq_complete_bound='unknown',
                          shared_table_accounting='P-table assignments d<=qP+sigma; qQ separately counts randomQ in I-PQ; users share all primitive tables',
                          limitations=['The16MiB per-input API limit is not a per-key security budget','Key-collision bounds alone do not authorize any qE/qV/sigma usage allowance','Unknown event terms remain unknown']))


if __name__=='__main__':
    d=run();evidence.save('research/results/phase3/usage-accounting.json',d);print(d['key_lifetime_inversion'])
