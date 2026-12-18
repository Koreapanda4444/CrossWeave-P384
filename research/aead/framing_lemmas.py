"""Independent bitwise transition relation and finite framing counterexamples."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

from itertools import product
from research.aead import ideal_mode as toy


def overwrite(state,cipher,length,pad,domain,bits=6):
    mask=(1<<length)-1
    value=(state&~mask)|(cipher&mask)
    if pad:value^=1<<length
    return value^(domain<<(bits-3))


def bitwise_equal(sa,sb,ca,cb,la,lb,pa,pb,da,db):
    # Independent coordinate predicate; no call to overwrite().
    if ((sa>>2)^(da<<1))!=((sb>>2)^(db<<1)):return False
    for j in range(2):
        a=(ca>>j)&1 if j<la else ((sa>>j)&1)^(int(pa and j==la))
        b=(cb>>j)&1 if j<lb else ((sb>>j)&1)^(int(pb and j==lb))
        if a!=b:return False
    return True


def run():
    variants=[(2,False,3),(0,True,4),(1,True,4)];checked=0
    for sa,sb in product(range(64),repeat=2):
        for (la,pa,da),(lb,pb,db) in product(variants,repeat=2):
            for ca,cb in [(0,0),(0,3),(3,0),(3,3)]:
                actual=overwrite(sa,ca,la,pa,da)==overwrite(sb,cb,lb,pb,db)
                assert actual==bitwise_equal(sa,sb,ca,cb,la,lb,pa,pb,da,db)
                checked+=1
    seen={};framed=0
    for al in range(5):
        for a in range(1<<al):
            for ml in range(5):
                for m in range(1<<ml):
                    frame=tuple(toy.frames(a,al,'AD')+toy.frames(m,ml,'M'))
                    assert frame not in seen;seen[frame]=(a,al,m,ml);framed+=1
    return dict(exhaustive_transition_pairs=checked,injective_external_frames=framed,
                transition_scope='6-bit states, rate2, three message variants and four ciphertext pairs, arbitrary pre-states',
                framing_scope='AD/message lengths0..4 and every bit string, explicit labels/indices/consumed lengths; not hidden state path injectivity',
                limitations=['Finite independent controls accompany algebraic full-width lemma','External frame injectivity does not imply distinct primitive inputs or reachable histories'])


if __name__=='__main__':print(run())
