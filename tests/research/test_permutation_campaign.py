
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))

import argparse
from fractions import Fraction
import json
import math
import pathlib
import tempfile
from research.common import permutation_campaign as campaign
from research.common import exact_records as evidence
from research.common.statistics import binomial_log_p


def run(worker):
    for n in range(33):
        for k in range(n+1):
            tail=min(k,n-k)
            exact=min(Fraction(1),Fraction(2*sum(math.comb(n,j) for j in range(tail+1)),2**n))
            assert abs(binomial_log_p(k,n)-math.log(float(exact)))<1e-12
    for k in (0,1,131071,131072,262143,262144):
        assert math.isfinite(binomial_log_p(k,262144))
        assert binomial_log_p(k,262144)==binomial_log_p(262144-k,262144)
    c=campaign.case('smoke/differential/one',2,8193,campaign.differences()[383],1)
    manifest=dict(experiment_id='checkpoint-test',budget_seconds=30,statistical_family=1,cases=[c])
    with tempfile.TemporaryDirectory() as temp:
        base=pathlib.Path(temp)
        full=campaign.run(worker,manifest,base/'full')
        part=campaign.run(worker,manifest,base/'resume',max_chunks=1);assert part['status']=='incomplete'
        resumed=campaign.run(worker,manifest,base/'resume',resume=True)
        assert full['counts_or_witness']==resumed['counts_or_witness']
        bad=dict(manifest,budget_seconds=31)
        try:campaign.run(worker,bad,base/'resume',resume=True);raise AssertionError('mixed manifests')
        except ValueError:pass
    c=campaign.case('smoke/differential/all',2,17,campaign.differences()[383])
    raw=campaign.samples(c,0,17);got=campaign.worker_count(worker,c,raw,10)
    expected=[0]*384
    for j in range(17):
        x=raw[j*48:(j+1)*48];xp=bytes(a^b for a,b in zip(x,bytes.fromhex(c['delta_hex'])))
        diff=int.from_bytes(evidence.oracle(x,0,2),'little') ^ int.from_bytes(evidence.oracle(xp,0,2),'little')
        for bit in range(384):expected[bit]+=(diff>>bit)&1
    assert got['counts']==expected
    assert len(campaign.generator_input('abc',0,0,2,0))==21+12+3+20
    print('campaign checks: exact small-n tails, large-n symmetry, 384-bit count, interrupted resume, identity rejection')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);a=p.parse_args();run(a.worker.resolve())
