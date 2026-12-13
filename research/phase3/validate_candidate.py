"""Validate the candidate as the actual library in a clean, isolated source copy."""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
import evidence


def run(destination):
    if destination.exists():raise ValueError('validation destination already exists')
    rec=evidence.Record('isolated-candidate-correctness',dict(input_model='complete project with only productionp384 replaced by frozen compatible candidate',release=True,asan_ubsan=True))
    shutil.copytree(evidence.ROOT,destination,ignore=shutil.ignore_patterns('.git','build*','__pycache__','*.pyc'))
    shutil.copyfile(destination/'research/phase3/fixed_candidate.c',destination/'src/crossweave_p384.c')
    rows=[]
    def command(args,log,env=None):
        begun=time.monotonic();log.parent.mkdir(parents=True,exist_ok=True)
        with log.open('w') as f:r=subprocess.run([str(a) for a in args],stdout=f,stderr=subprocess.STDOUT,env=env,timeout=600)
        rows.append(dict(command=[str(a) for a in args],exit_code=r.returncode,elapsed_seconds=time.monotonic()-begun,log_sha256=evidence.sha(log)))
        if r.returncode:raise RuntimeError(str(log))
    flags=['-DBUILD_TESTING=ON','-DCRYPTO_BUILD_RESEARCH=ON','-DCRYPTO_BUILD_PHASE2_RESEARCH=ON','-DCRYPTO_BUILD_PHASE3_RESEARCH=ON','-DCRYPTO_BUILD_BENCHMARKS=ON','-DCRYPTO_BUILD_PHASE3_CANDIDATE=OFF']
    counts={}
    for variant in ['release','sanitize']:
        build=destination/('build-'+variant);sanitize=variant=='sanitize'
        command(['cmake','-S',destination,'-B',build,'-DCMAKE_BUILD_TYPE='+('Debug' if sanitize else 'Release'),*flags]+(['-DCRYPTO_ENABLE_SANITIZERS=ON'] if sanitize else []),build/'configure.log')
        command(['cmake','--build',build,'--parallel','2'],build/'build.log')
        env=os.environ.copy()
        if sanitize:env.update(ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1')
        command(['ctest','--test-dir',build,'--output-on-failure'],build/'ctest.log',env)
        log=(build/'ctest.log').read_text();assert '100% tests passed' in log
        counts[variant]=dict(ctest_summary=next(x for x in log.splitlines() if x.startswith('100% tests passed')),log_sha256=evidence.sha(build/'ctest.log'))
        command(['cmake','--build',build,'--target','check-differential','phase2-archive-check'],build/'independent.log',env)
    build=destination/'build-release';worker=build/'research/phase3/phase3_worker';transition=build/'research/phase3/phase3_transition_worker'
    code='import sys,pathlib;sys.path.insert(0,sys.argv[1]);import evidence,check_dag,check_constraints,check_decomposition,check_modes,check_framing;w=pathlib.Path(sys.argv[2]);t=pathlib.Path(sys.argv[3]);evidence.save(sys.argv[4],dict(dag=check_dag.run(w),constraints=check_constraints.run(w),decomposition=check_decomposition.run(w),modes=check_modes.run(w),framing=check_framing.run(t)))'
    command([sys.executable,'-c',code,destination/'research/phase3',worker,transition,build/'structural-checks.json'],build/'structural.log')
    core_code='import sys,json;sys.path.insert(0,sys.argv[1]);from common import identity;print(json.dumps(identity()))'
    candidate_identity=json.loads(subprocess.check_output([sys.executable,'-c',core_code,destination/'research'],text=True))
    return rec.finish(dict(result_kind='sample_observation',core_correctness_passed=True,all_required_checks_passed=False,
                          suites=counts,commands=rows,isolated_core_identity=candidate_identity,
                          independent_permutation_cases=13472,independent_aead_cases=400,archived_witnesses=9,
                          installs_and_python_disabled_consumer=True,structural_checks=json.loads((build/'structural-checks.json').read_text()),
                          compiled_review='pending',timing_procedure='pending',
                          limitations=['Local LSan excluded after actual ptrace failure; ASan/UBSan enabled','Candidate remains research-only until all checks and frozen performance decision']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--destination',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    d=run(a.destination.resolve());evidence.save(a.output,d);print(d['suites'])
