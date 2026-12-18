"""Shared Boolean SSA. Reachability is an upper bound on logical support."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import hashlib

ORDER=(0,2,4,1,3,5)
PERM=(2,5,1,4,0,3)
ROT=(1,7,19,31,43,57)


class DAG:
    def __init__(self, width=64, xor_limit=8):
        if not 1<=width<=64: raise ValueError('width')
        self.width=width;self.xor_limit=xor_limit;self.nodes=[('const',0),('const',1)];self.unique={}
        self.inputs=[self.node(('var',i)) for i in range(6*width)]
        self.boundaries={}

    def node(self,key):
        if key not in self.unique:
            self.unique[key]=len(self.nodes);self.nodes.append(key)
        return self.unique[key]

    def xor(self,*args):
        parity=set();stack=list(args)
        while stack:
            x=stack.pop()
            if x==0: continue
            # Preserve exact XOR nodes when flattening would create wide factors.
            # This changes representation only; it prevents long-interval blowup.
            if self.nodes[x][0]=='xor' and (self.xor_limit is None or len(stack)+len(parity)+len(self.nodes[x])-1<=self.xor_limit):
                stack.extend(self.nodes[x][1:]);continue
            if x in parity:parity.remove(x)
            else:parity.add(x)
        if not parity:return 0
        if len(parity)==1:return next(iter(parity))
        return self.node(('xor',*sorted(parity)))

    def land(self,a,b):
        if a==0 or b==0:return 0
        if a==1:return b
        if b==1 or a==b:return a
        return self.node(('and',*sorted((a,b))))

    def add(self,a,b):
        carry=0;out=[]
        for x,y in zip(a,b):
            xy=self.xor(x,y);out.append(self.xor(xy,carry))
            carry=self.xor(self.land(x,y),self.land(xy,carry))
        return out

    def rol(self,a,n):
        n%=self.width
        return a[-n:]+a[:-n] if n else list(a)

    def local(self,a,b,r,i):
        ar=self.rol(a,(7*i+3*r)%63+1);br=self.rol(b,(13*i+5*r)%63+1)
        andb=self.rol(b,11);ab=self.add(a,b)
        return [self.xor(ar[j],br[j],self.land(a[j],andb[j]),ab[j]) for j in range(self.width)]

    def round(self,state,r,inverse=False,*,parallel=False,omit_rc=False):
        if len(state)!=6 or not 0<=r<16:raise ValueError('state/round')
        s=[list(x) for x in state]
        if inverse:
            s=[None]*6
            for i in range(6):s[PERM[i]]=self.rol(state[i],-ROT[i])
        if inverse and not omit_rc:self.constants(s,r)
        original=[list(x) for x in s]
        for i in reversed(ORDER) if inverse else ORDER:
            t=original if parallel else s
            f=self.local(t[(i+1)%6],t[(i+3)%6],r,i)
            s[i]=[self.xor(a,b) for a,b in zip(s[i],f)]
        if inverse:return s
        if not omit_rc:self.constants(s,r)
        return [self.rol(s[PERM[i]],ROT[i]) for i in range(6)]

    def constants(self,s,r):
        for lane in (0,3):
            rc=int.from_bytes(hashlib.shake_256(f'cw-p384/round-{r}/lane-{lane}'.encode()).digest(8),'little')
            s[lane]=[self.xor(x,(rc>>j)&1) for j,x in enumerate(s[lane])]

    def state(self,delta=0):
        return [[self.xor(self.inputs[self.width*i+j],(delta>>(self.width*i+j))&1) for j in range(self.width)] for i in range(6)]

    def permute(self,state,start=0,count=3,inverse=False,label='state',**kwargs):
        if not 0<=start<=16 or not 0<=count<=16-start:raise ValueError('interval')
        s=state;self.boundaries[(label,start if not inverse else start+count)]=s
        for r in reversed(range(start,start+count)) if inverse else range(start,start+count):
            s=self.round(s,r,inverse,**kwargs);self.boundaries[(label,r if inverse else r+1)]=s
        return s

    def cone(self,roots):
        seen=set();todo=list(roots)
        while todo:
            n=todo.pop()
            if n in seen:continue
            seen.add(n)
            if self.nodes[n][0] in ('xor','and'):todo.extend(self.nodes[n][1:])
        return seen

    def support(self,roots):
        return sorted(self.nodes[n][1] for n in self.cone(roots) if self.nodes[n][0]=='var')

    def evaluate(self,value):
        vals=[]
        for op,*args in self.nodes:
            if op=='const':v=args[0]
            elif op=='var':v=(value>>args[0])&1
            elif op=='and':v=vals[args[0]]&vals[args[1]]
            else:
                v=0
                for x in args:v^=vals[x]
            vals.append(v)
        return vals

    def output(self,state,value):
        vals=self.evaluate(value)
        return sum(vals[n]<<(i*self.width+j) for i,lane in enumerate(state) for j,n in enumerate(lane))


def event(bit,target):
    g=DAG();a=g.permute(g.state(),label='x');b=g.permute(g.state(1<<bit),label='xp')
    root=g.xor(a[target//64][target%64],b[target//64][target%64])
    return g,root
