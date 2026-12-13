"""Forward/inverse constraints join both original states at the same boundary."""
import counting
import dag


def join_equal(left,right):
    if len(left)!=2 or len(right)!=2:raise ValueError('state pairs')
    return left[0]==right[0] and left[1]==right[1]


def build(delta,start,count,split):
    if not 0<=split<=count:raise ValueError('split')
    g=dag.DAG();left=[g.permute(g.state(d),start,split,label=f'front{d}') for d in (0,delta)]
    ends=[]
    for side in range(2):ends.append([[g.node(('var',384+side*384+64*i+j)) for j in range(64)] for i in range(6)])
    right=[g.permute(s,start+split,count-split,inverse=True,label=f'back{side}') for side,s in enumerate(ends)]
    mismatches=[g.xor(a,b) for l,r in zip(left,right) for ll,rr in zip(l,r) for a,b in zip(ll,rr)]
    diff=[g.xor(a,b) for aa,bb in zip(*ends) for a,b in zip(aa,bb)]
    clauses,top=counting.encode(g,mismatches+diff);clauses += [[-(x+1)] for x in mismatches]
    return g,ends,mismatches,diff,clauses,top
