"""Exact shared-input carry automaton. Integer path weights, no Markov product."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from collections import defaultdict
from fractions import Fraction
from itertools import product


def majority(x, y, carry):
    return (x & y) | (x & carry) | (y & carry)


def count_window(initial, *, start=28, stop=60, z_bit=33, b_bit=39, a_bit=45):
    if len(initial) != 4 or any(c not in (0,1) for c in initial) or initial[2] != initial[3]:
        raise ValueError('four binary carries; second adder initially equal')
    if not start < z_bit < b_bit < a_bit < stop:
        raise ValueError('observation order')
    # State = four carries, A, B, Z. -1 means not observed yet.
    states = {tuple(initial) + (-1,-1,-1): 1}
    levels = []
    for j in range(start,stop):
        nxt = defaultdict(int)
        for key,weight in states.items():
            c0,c1,c2,c3,a,b,z = key
            if j == a_bit:
                a = c0 ^ c1
            if j == b_bit:
                b = c2 ^ c3
            for x,y,t in product((0,1),repeat=3):
                yp = y ^ int(j == start)
                zp = y if j == z_bit else z
                carries = (majority(x,y,c0), majority(x,yp,c1), majority(y,t,c2), majority(yp,t,c3))
                nxt[carries + (a,b,zp)] += weight
        states = nxt
        mass = sum(states.values())
        assert mass == 8**(j-start+1)
        levels.append(dict(bit=j,live_states=len(states),total_weight=mass))
    histogram = defaultdict(int)
    for key,weight in states.items():
        c0,c1,c2,c3,a,b,z = key
        histogram[(a,b,c2 ^ c3,z)] += weight
    return dict(initial=list(initial),denominator=8**(stop-start),histogram=dict(histogram),levels=levels)


def probability(result, predicate):
    return Fraction(sum(w for event,w in result['histogram'].items() if predicate(*event)),result['denominator'])


def certificate(result):
    hist = result['histogram']
    p = probability(result,lambda a,b,c,z: a ^ b ^ (z & c))
    predicates = dict(A=lambda a,b,c,z:a, B=lambda a,b,c,z:b, C=lambda a,b,c,z:c,
                      Z=lambda a,b,c,z:z, AZ=lambda a,b,c,z:a & z,
                      AB=lambda a,b,c,z:a & b, ZC=lambda a,b,c,z:z & c,
                      AZC=lambda a,b,c,z:a & z & c, C_without_B=lambda a,b,c,z:c & (1 ^ b))
    return dict(initial=result['initial'],denominator=result['denominator'],
                numerator=sum(w for (a,b,c,z),w in hist.items() if a ^ b ^ (z & c)),
                reduced_fraction=str(_command_arg(p)),moments={name:str(_command_arg(probability(result,fn))) for name,fn in predicates.items()},
                histogram=[dict(A=a,B=b,C=c,Z=z,weight=w) for (a,b,c,z),w in sorted(hist.items())],
                levels=result['levels'])


def brute_window(initial, width=5, z_bit=1, b_bit=2, a_bit=3):
    """Independent reduced-width enumeration using integer sums, no carry recurrence."""
    a,b,c,cp = initial
    assert c == cp
    histogram = defaultdict(int)
    for x,y,t in product(range(1 << width),repeat=3):
        yp = y ^ 1
        first = (x+y+a) ^ (x+yp+b)
        second = (y+t+c) ^ (yp+t+c)
        histogram[((first >> a_bit)&1,(second >> b_bit)&1,(second >> width)&1,(y >> z_bit)&1)] += 1
    return dict(histogram)
