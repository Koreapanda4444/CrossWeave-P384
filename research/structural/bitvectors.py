"""Exact BV64 model. Reduced widths are exclusively a tool-validation variant."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import hashlib
import z3

WIDTH = 64
ORDER = (0, 2, 4, 1, 3, 5)
PERM = (2, 5, 1, 4, 0, 3)
ROT = (1, 7, 19, 31, 43, 57)


def interval(start, count):
    if type(start) is not int or type(count) is not int or not 0 <= start <= 16 or not 0 <= count <= 16 - start:
        raise ValueError('invalid round interval')
    return range(start, start + count)


def rc(r, lane, width=WIDTH):
    raw = hashlib.shake_256(f'cw-p384/round-{r}/lane-{lane}'.encode('ascii')).digest(8)
    return z3.BitVecVal(int.from_bytes(raw, 'little'), width)


def local(a, b, r, i):
    if a.size() != b.size() or not 0 <= r < 16 or not 0 <= i < 6:
        raise ValueError('local operands/position')
    alpha, beta = (7*i + 3*r) % 63 + 1, (13*i + 5*r) % 63 + 1
    return z3.RotateLeft(a, alpha) ^ z3.RotateLeft(b, beta) ^ (a & z3.RotateLeft(b, 11)) ^ (a + b)


def round_state(state, r, inverse=False):
    if len(state) != 6 or not 0 <= r < 16 or len({x.size() for x in state}) != 1:
        raise ValueError('state/round')
    width = state[0].size()
    if inverse:
        s = [None]*6
        for i in range(6):
            s[PERM[i]] = z3.RotateRight(state[i], ROT[i])
        s[0], s[3] = s[0] ^ rc(r, 0, width), s[3] ^ rc(r, 3, width)
        for i in reversed(ORDER):
            s[i] = s[i] ^ local(s[(i+1) % 6], s[(i+3) % 6], r, i)
        return s
    s = list(state)
    for i in ORDER:
        s[i] = s[i] ^ local(s[(i+1) % 6], s[(i+3) % 6], r, i)
    s[0], s[3] = s[0] ^ rc(r, 0, width), s[3] ^ rc(r, 3, width)
    return [z3.RotateLeft(s[PERM[i]], ROT[i]) for i in range(6)]


def permute(state, start=0, count=16, inverse=False):
    rounds = interval(start, count)
    s = list(state)
    if len(s) != 6 or any(x.size() != WIDTH for x in s):
        raise ValueError('normative model requires six BV64 lanes')
    for r in reversed(rounds) if inverse else rounds:
        s = round_state(s, r, inverse)
    return s


def concrete(data, start=0, count=16, inverse=False):
    if len(data) != 48:
        raise ValueError('state length')
    s = [z3.BitVecVal(int.from_bytes(data[i:i+8], 'little'), WIDTH) for i in range(0, 48, 8)]
    rounds = interval(start, count)
    for r in reversed(rounds) if inverse else rounds:
        s = [z3.simplify(x) for x in round_state(s, r, inverse)]
    return b''.join(z3.simplify(x).as_long().to_bytes(8, 'little') for x in s)


def paired(delta, start=0, count=16, name='x'):
    if len(delta) != 48:
        raise ValueError('difference length')
    x = [z3.BitVec(f'{name}_{i}', WIDTH) for i in range(6)]
    xp = [z3.BitVec(f'{name}_prime_{i}', WIDTH) for i in range(6)]
    constraints = [xp[i] == x[i] ^ z3.BitVecVal(int.from_bytes(delta[8*i:8*i+8], 'little'), WIDTH) for i in range(6)]
    return x, xp, permute(x, start, count), permute(xp, start, count), constraints
