"""Deterministic Tseitin encoding and bounded, projected exact counting."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from collections import Counter
from fractions import Fraction
from itertools import product
from pysat.solvers import Solver


def xor_gate(a,b,z):
    return [[-a,-b,-z],[a,b,-z],[a,-b,z],[-a,b,z]]


def encode(g,roots):
    cone=g.cone(roots);clauses=[[-1],[2]];top=len(g.nodes)
    for n in sorted(cone):
        op,*args=g.nodes[n];z=n+1
        if op in ('const','var'):continue
        if op=='and':
            a,b=(v+1 for v in args);clauses += [[-z,a],[-z,b],[z,-a,-b]]
        else:
            prev=args[0]+1
            for i,a in enumerate(args[1:]):
                if i==len(args)-2:out=z
                else:top+=1;out=top
                clauses += xor_gate(prev,a+1,out);prev=out
    return clauses,top


def projected(g,root,*,max_models=4096,assumptions=()):
    """Block ORIGINAL support variables only; auxiliaries never enter denominator."""
    clauses,top=encode(g,[root]);support=g.support([root]);projection=[g.inputs[i]+1 for i in support]
    count=0
    with Solver(name='m22',bootstrap_with=clauses+[[root+1]]) as solver:
        while count<max_models:
            sat=solver.solve(assumptions=list(assumptions))
            if not sat:break
            model=set(solver.get_model());count+=1
            solver.add_clause([-x if x in model else x for x in projection])
        else:
            sat=solver.solve(assumptions=list(assumptions))
    return dict(result_kind='exact_count' if not sat else 'unknown',projected_models=count,
                support_bits=len(support),free_original_bits=6*g.width-len(support),
                full_numerator=count*(1<<(6*g.width-len(support))),denominator=1<<(6*g.width),
                auxiliary_variables=top-6*g.width,complete=not sat)


def eliminate(g,root,max_width=12):
    """Packed truth factor, then integer variable elimination; bounded width."""
    support=g.support([root]);n=len(support)
    if n>max_width:
        return dict(result_kind='unknown',stop_reason='factor width cap',support_bits=n,max_intermediate_width=n,cap=max_width)
    size=1<<n;mask=(1<<size)-1;values={0:0,1:mask};position={x:i for i,x in enumerate(support)}
    for node in sorted(g.cone([root])):
        op,*a=g.nodes[node]
        if op=='const':continue
        if op=='var':values[node]=sum(((i>>position[a[0]])&1)<<i for i in range(size))
        elif op=='and':values[node]=values[a[0]]&values[a[1]]
        else:
            v=0
            for x in a:v^=values[x]
            values[node]=v
    factor=[(values[root]>>i)&1 for i in range(size)]
    for _ in support:factor=[factor[2*i]+factor[2*i+1] for i in range(len(factor)//2)]
    num=factor[0]*(1<<(6*g.width-n))
    return dict(result_kind='exact_count',numerator=num,denominator=1<<(6*g.width),probability=str(_command_arg(Fraction(num,1<<(6*g.width)))),
                elimination_order=support,max_intermediate_width=n,max_factor_entries=size,free_original_bits=6*g.width-n)


def shared_carry(initial,start=28,stop=60,z_bit=33,b_bit=39,a_bit=45):
    """Integer factor elimination over a shared Y and two adder-pair carries."""
    states={tuple(initial)+(0,0,0):1};widths=[]
    for bit in range(start,stop):
        nxt=Counter()
        for key,weight in states.items():
            c0,c1,c2,c3,a,b,z=key
            if bit==a_bit:a=c0^c1
            if bit==b_bit:b=c2^c3
            for x,y,t in product((0,1),repeat=3):
                yp=y^(bit==start)
                zz=y if bit==z_bit else z
                carries=((x+y+c0)//2,(x+yp+c1)//2,(y+t+c2)//2,(yp+t+c3)//2)
                nxt[carries+(a,b,zz)]+=weight
        states=nxt;widths.append(len(states));assert sum(states.values())==8**(bit-start+1)
    histogram=Counter()
    for (c0,c1,c2,c3,a,b,z),weight in states.items():histogram[(a,b,c2^c3,z)]+=weight
    num=sum(w for (a,b,c,z),w in histogram.items() if a^b^(z&c))
    return dict(numerator=num,denominator=8**(stop-start),probability=str(_command_arg(Fraction(num,8**(stop-start)))),
                max_factor_states=max(widths),elimination_order=list(range(start,stop)),histogram=histogram)
