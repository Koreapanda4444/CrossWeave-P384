"""Exact partial-event arithmetic; no operation limits from an incomplete theorem."""
import evidence
import mode_bounds


def run():
    m=dict(input_model='independent uniform128-bit user keys and one shared primitive table',targets=[32,48,64],complete_mode_theorem=False)
    rec=evidence.Record('usage-and-multiuser-accounting',m)
    collision=[dict(users=u,collision_union_bound=str(mode_bounds.independent_key_collision(u,128)),scope='same-key event only, not complete AEAD advantage') for u in [2,256,65536,1<<32]]
    assert collision[0]['collision_union_bound']==f'1/{1<<128}'
    assert mode_bounds.independent_key_collision(1,128)==0
    return rec.finish(dict(result_kind='conditional_theorem',key_collision_event_bounds=collision,
                          key_lifetime_inversion=dict(result_kind='not_run',targets={str(t):'not_run: complete privacy/authenticity bound unavailable' for t in m['targets']}),
                          operating_limits_issued=False,actual_r_model_bound='unknown',ideal_iq_complete_bound='unknown',ideal_ipq_complete_bound='unknown',
                          shared_table_accounting='P-table assignments d<=qP+sigma; qQ separately counts randomQ in I-PQ; users share all primitive tables',
                          limitations=['The16MiB per-input API limit is not a per-key security budget','Key-collision bounds alone do not authorize any qE/qV/sigma usage allowance','Unknown event terms remain unknown']))


if __name__=='__main__':
    d=run();evidence.save('research/results/phase3/usage-accounting.json',d);print(d['key_lifetime_inversion'])
