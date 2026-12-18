"""Finite three-way checks: solver expressions, independent Python, production C."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
import argparse
import pathlib
import re
import subprocess
import time
import z3
from research.common import exact_records as evidence
from research.structural import bitvectors as model


def run(worker):
    begun = time.monotonic()
    samples = evidence.states()
    cases = [(0,n) for n in range(17)] + [(12,4),(12,0),(15,1),(16,0)]
    count = 0
    for start,n in cases:
        for inverse in (False,True):
            expected = [evidence.oracle(s,start,n,inverse) for s in samples]
            assert evidence.c_batch(worker,samples,start,n,inverse) == expected
            for s,answer in zip(samples,expected):
                assert model.concrete(s,start,n,inverse) == answer
                assert evidence.oracle(answer,start,n,not inverse) == s
                count += 1
    constants = re.findall('UINT64_C\\(0x([0-9a-fA-F]+)\\)', _relocate(evidence.ROOT / 'src' / 'crossweave_constants.c').read_text())
    actual = [int(x,16) for x in constants[:32]]
    assert actual == [model.rc(r,lane).as_long() for r in range(16) for lane in (0,3)]
    # Fixed-width wrap, unsigned ordering and full-word rotation semantics.
    for width in (4,8,64):
        high = z3.BitVecVal((1 << width)-1,width)
        assert z3.simplify(high + 1).as_long() == 0
        assert z3.is_true(z3.simplify(z3.UGT(high,z3.BitVecVal(0,width))))
        assert z3.simplify(z3.RotateLeft(high, width)).as_long() == (1 << width)-1
    for start,n in ((-1,1),(0,17),(12,5),(17,0),(0,-1)):
        try:
            model.interval(start,n)
            raise AssertionError('accepted invalid interval')
        except ValueError:
            pass
        assert subprocess.run([str(_command_arg(worker)),str(_command_arg(start)),str(_command_arg(n)),'0'],input=b'',stdout=subprocess.PIPE).returncode != 0
    assert subprocess.run([str(_command_arg(worker)),'0','1','0'],input=bytes(47),stdout=subprocess.PIPE).returncode != 0
    manifest = dict(input_model='fixed boundary/carry and domain-separated deterministic full-state inputs; BV64',
                    dataset_id='model-check-v1',round_start=None,round_count=None,intervals=cases,
                    planned_count=len(samples)*len(cases)*2,options=dict(solver='concrete simplification; no SAT query'))
    return evidence.record('phase2-model-check',manifest,dict(three_way_states=count,constants_checked=32,
        invalid_interval_cases=5,truncated_record_rejected=True),begun,solver=z3.get_full_version(),
        limitations=['Finite implementation comparison, not a universal equivalence proof',
                     'Widths 4/8 only validate arithmetic semantics, not cipher strength'])


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',type=pathlib.Path);p.add_argument('--output',required=True)
    a=p.parse_args();d=run(a.worker.resolve());evidence.save(a.output,d)
    print('phase2 model:',d['status'],d['counts_or_witness'])
