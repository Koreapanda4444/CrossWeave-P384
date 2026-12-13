"""Uniform post-even coordinates are a bijective change of original variables."""
import dag

CASES=((186,299),(187,300))


def finish_first(g,s):
    s=[list(x) for x in s]
    for i in (1,3,5):s[i]=[g.xor(x,y) for x,y in zip(s[i],g.local(s[(i+1)%6],s[(i+3)%6],0,i))]
    g.constants(s,0)
    return [g.rol(s[dag.PERM[i]],dag.ROT[i]) for i in range(6)]


def joint():
    # Preserve the original P3 certificate representation; long models use width8.
    g=dag.DAG(xor_limit=None);a=g.permute(finish_first(g,g.state()),1,2,label='base')
    roots=[]
    for bit,target in CASES:
        b=g.permute(finish_first(g,g.state(1<<bit)),1,2,label=str(bit))
        roots.append(g.xor(a[target//64][target%64],b[target//64][target%64]))
    return g,roots


def original(g,value):
    """Invert the first three even lane updates, an involution for fixed odds."""
    # Integer independent reference is deliberately separate from DAG evaluation.
    import sys
    import evidence
    sys.path.insert(0,str(evidence.ROOT/'tests'))
    import reference
    lanes=[(value>>(64*i))&((1<<64)-1) for i in range(6)]
    for i in (0,2,4):lanes[i]^=reference.f(lanes[(i+1)%6],lanes[(i+3)%6],0,i)
    return reference.serialize(lanes)
