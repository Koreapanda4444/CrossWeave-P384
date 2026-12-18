"""Pointwise Wilson99 and stable exact-binomial tail recurrence for p0=1/2."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import math
Z99=2.5758293035489004

def binomial_log_p(k,n):
    if type(n) is not int or type(k) is not int or n<0 or not 0<=k<=n:
        raise ValueError('binomial counts')
    if n==0 or 2*min(k,n-k)>=n-1:
        return 0.0
    k=min(k,n-k)
    log_term=math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)-n*math.log(2)
    term,total=1.0,1.0
    for j in range(k,0,-1):
        term*=j/(n-j+1);total+=term
        if term<total*1e-17:
            break
    return min(0.0,math.log(2)+log_term+math.log(total))

def summarize(k,n,family):
    if n<=0 or family<1:
        raise ValueError('nonempty count/family')
    p=k/n;z2=Z99**2;den=1+z2/n
    center=(p+z2/(2*n))/den
    half=Z99*math.sqrt(p*(1-p)/n+z2/(4*n*n))/den
    logp=binomial_log_p(k,n);adjusted=min(0.0,logp+math.log(family))
    return dict(n=n,k=k,rate=p,correlation=1-2*p,wilson_pointwise_99=[max(0,center-half),min(1,center+half)],
                log_p=logp,bonferroni_log_p=adjusted,bonferroni_family=family,
                significant_fwer_001=adjusted<math.log(.01),null_probability=.5)
