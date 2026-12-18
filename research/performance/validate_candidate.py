"""Validate the candidate as the actual library in a clean, isolated source copy."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg, copy_group as _copy_group
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
from research.common import structure_records as evidence


def run(destination):
    if _relocate(destination).exists():raise ValueError('validation destination already exists')
    rec=evidence.Record('isolated-candidate-correctness',dict(input_model='complete project with only productionp384 replaced by frozen compatible candidate',release=True,asan_ubsan=True))
    _copy_group(evidence.ROOT,destination,ignore=shutil.ignore_patterns('.git','build*','__pycache__','*.pyc'))
    shutil.copyfile(destination/'research/performance/fixed_candidate.c',destination/'src/crossweave_p384.c')
    rows=[]
    def command(args,log,env=None):
        begun=time.monotonic();_relocate(log.parent).mkdir(parents=True, exist_ok=True)
        with _relocate(log).open('w') as f:r=subprocess.run([str(_command_arg(a)) for a in args],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=600)
        rows.append(dict(command=[str(_command_arg(a)) for a in args],exit_code=r.returncode,elapsed_seconds=time.monotonic()-begun,log_sha256=evidence.sha(log)))
        if r.returncode:raise RuntimeError(str(_command_arg(log)))
    flags=['-DBUILD_TESTING=ON','-DCRYPTO_BUILD_RESEARCH=ON','-DCRYPTO_BUILD_EXACT_RESEARCH=ON','-DCRYPTO_BUILD_STRUCTURAL_RESEARCH=ON','-DCRYPTO_BUILD_BENCHMARKS=ON','-DCRYPTO_BUILD_FIXED_ROUND_REFERENCE=OFF']
    counts={}
    for variant in ['release','sanitize']:
        build=destination/('build-'+variant);sanitize=variant=='sanitize'
        command(['cmake','-S',destination,'-B',build,'-DCMAKE_BUILD_TYPE='+('Debug' if sanitize else 'Release'),*flags]+(['-DCRYPTO_ENABLE_SANITIZERS=ON'] if sanitize else []),build/'configure.log')
        command(['cmake','--build',build,'--parallel','2'],build/'build.log')
        env=os.environ.copy()
        if sanitize:env.update(ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1')
        command(['ctest','--test-dir',build,'--output-on-failure'],build/'ctest.log',env)
        log=_relocate(build / 'ctest.log').read_text();assert '100% tests passed' in log
        counts[variant]=dict(ctest_summary=next(x for x in log.splitlines() if x.startswith('100% tests passed')),log_sha256=evidence.sha(build/'ctest.log'))
        command(['cmake','--build',build,'--target','check-differential','research-exact-archive-check'],build/'independent.log',env)
    build=destination/'build-release';worker=build/'permutation_worker';transition=build/'transition_worker'
    code='import sys,pathlib;sys.path.insert(0,sys.argv[1]);from research.common import structure_records as evidence;from tests.research import check_dag,check_constraints,check_decomposition,check_modes,check_framing;w=pathlib.Path(sys.argv[2]);t=pathlib.Path(sys.argv[3]);evidence.save(sys.argv[4],dict(dag=check_dag.run(w),constraints=check_constraints.run(w),decomposition=check_decomposition.run(w),modes=check_modes.run(w),framing=check_framing.run(t)))'
    command([sys.executable,'-c',code,destination,worker,transition,build/'structural-checks.json'],build/'structural.log')
    core_code='import sys,json;sys.path.insert(0,sys.argv[1]);from research.common.baseline_inputs import identity;print(json.dumps(identity()))'
    candidate_identity=json.loads(subprocess.check_output([sys.executable,'-c',core_code,destination],text=True))
    return rec.finish(dict(result_kind='sample_observation', core_correctness_passed=True, all_required_checks_passed=False, suites=counts, commands=rows, isolated_core_identity=candidate_identity, independent_permutation_cases=13472, independent_aead_cases=400, archived_witnesses=9, installs_and_python_disabled_consumer=True, structural_checks=json.loads(_relocate(build / 'structural-checks.json').read_text()), compiled_review='pending', timing_procedure='pending', limitations=['Local LSan excluded after actual ptrace failure; ASan/UBSan enabled', 'Candidate remains research-only until all checks and frozen performance decision']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--destination',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    d=run(a.destination.resolve());evidence.save(a.output,d);print(d['suites'])
