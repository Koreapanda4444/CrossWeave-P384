"""Local lazy-permutation lemmas and unresolved global bad-event accounting."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from fractions import Fraction


def fresh_tag(state_bits,tag_bits,assigned_outputs):
    if not 0<=assigned_outputs<(1<<state_bits) or not 0<tag_bits<=state_bits:raise ValueError('fresh table domain')
    return min(Fraction(1),Fraction(1<<(state_bits-tag_bits),(1<<state_bits)-assigned_outputs))


def fresh_projection_tv(state_bits,assigned_outputs):
    if not 0<=assigned_outputs<(1<<state_bits):raise ValueError('remaining table')
    return Fraction(assigned_outputs,1<<state_bits)


def independent_key_collision(users,key_bits):
    if users<0 or key_bits<1:raise ValueError('multi-user parameters')
    return min(Fraction(1),Fraction(users*(users-1),2*(1<<key_bits)))


def checks():
    # Complete small output universes, all tag guesses and two fixed bijections.
    for bits in (4,6,8):
        size=1<<bits;tag_bits=2;cap=size//4
        for d in (0,1,size//4,size//2):
            remaining=range(d,size)
            for mask in range(4):
                histogram=[0]*4
                for y in remaining:histogram[((y^13)&(size-1))%4^mask]+=1
                assert all(Fraction(k,size-d)<=fresh_tag(bits,tag_bits,d) for k in histogram)
            # Full-distribution total variation before any deterministic projection.
            tv=Fraction(1,2)*(d*Fraction(1,size)+(size-d)*abs(Fraction(1,size-d)-Fraction(1,size)))
            assert tv==fresh_projection_tv(bits,d)
    from itertools import product
    collision=sum(len(set(keys))<3 for keys in product(range(4),repeat=3))
    assert Fraction(collision,4**3)<=independent_key_collision(3,2)
    try:fresh_tag(8,2,256)
    except ValueError:pass
    else:raise AssertionError('exhausted table accepted')
    return dict(fresh_fibre_lemma=True,total_variation_lemma=True,key_collision_union_bound=True,
                complete_mode_bound=False,usage_inversion='not_run: complete privacy/authenticity bounds are not established',
                unresolved_terms=['adaptive hidden-key input hits after AEAD observations','state/capacity coalescence under hidden reachable histories',
                                  'reused final primitive entries including repeated failed verification','shared-table multi-user cross events'],
                limitations=['Local fresh-output lemmas do not bound the probability of their premises','No unknown term is replaced by zero'])


if __name__=='__main__':print(checks())
