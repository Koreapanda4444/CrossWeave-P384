"""Exact paired-state Boolean constraints; bounds are temporary assumptions."""
import time
from pysat.card import ITotalizer
from pysat.solvers import Solver
import counting
import dag


class Exact:
    def __init__(self,delta,start,count,max_bound=64):
        self.delta=delta;self.start=start;self.count=count
        self.g=dag.DAG();self.x=self.g.state();self.xp=self.g.state(delta)
        a=self.g.permute(self.x,start,count,label='x');b=self.g.permute(self.xp,start,count,label='xp')
        self.diff=[self.g.xor(x,y) for aa,bb in zip(a,b) for x,y in zip(aa,bb)]
        clauses,top=counting.encode(self.g,self.diff)
        self.totalizer=ITotalizer(lits=[n+1 for n in self.diff],ubound=max_bound,top_id=top)
        clauses+=self.totalizer.cnf.clauses
        self.variables=max(top,self.totalizer.top_id);self.clauses=len(clauses)
        self.solver=Solver(name='m22',bootstrap_with=clauses,use_timer=True)

    def bound(self,w):
        if w<0:return [1] # node0 is forced false
        if w>=384:return []
        if w>=len(self.totalizer.rhs):raise ValueError('bound outside constructed totalizer')
        return [-self.totalizer.rhs[w]]

    def solve(self,w,seconds=10,fixed=None):
        from count_child import limited
        assumptions=self.bound(w)
        if fixed is not None:assumptions += [(n+1)*(1 if (fixed>>i)&1 else -1) for i,n in enumerate(self.g.inputs)]
        begun=time.monotonic();ans=limited(self.solver,assumptions,seconds)
        result=dict(verdict='sat' if ans is True else 'unsat' if ans is False else 'unknown',search_seconds=time.monotonic()-begun,
                    solver_reason='timer interruption of solve_limited' if ans is None else 'solver decision')
        if ans:
            values=set(self.solver.get_model());result['input_value']=sum(int(n+1 in values)<<i for i,n in enumerate(self.g.inputs))
        return result

    def close(self):
        self.solver.delete();self.totalizer.delete()
