"""Fast deterministic contracts, separate from statistical significance and timing gates."""
import argparse
import json
import pathlib
import tempfile
import os
import subprocess
import sys
import time
import orchestrate
import evidence
import check_campaign
import analysis_campaigns
import rotation
import cubes
import mode_checks
import aead_game
import trails


def run(build):
    if sys.platform.startswith('linux'):
        before=orchestrate.tree_rss(os.getpid())
        child=subprocess.Popen([sys.executable,'-c','import time; a=bytearray(33554432); print("ready",flush=True); time.sleep(5)'],stdout=subprocess.PIPE,text=True)
        try:
            assert child.stdout.readline().strip()=='ready'
            assert orchestrate.tree_rss(os.getpid())>=before+24*1024**2
        finally:child.terminate();child.wait()
    worker=evidence.executable(build,'phase2_campaign_worker');analysis=evidence.executable(build,'phase2_analysis_worker');interval=evidence.executable(build,'phase2_worker')
    check_campaign.run(worker);analysis_campaigns.check(analysis);rotation.check(analysis);cubes.check(analysis)
    r=mode_checks.run(interval);assert r['completed_count']==1512
    assert aead_game.check()['oracle_contract_checks']==12
    with tempfile.TemporaryDirectory() as temp:
        m=dict(experiment_id='exact-HW-contract',workers=1,total_budget_seconds=35,input_model='known P0 pair',queries=[dict(id='sat',delta_hex=(1).to_bytes(48,'little').hex(),round_count=0,weight_bound=1),dict(id='unsat',delta_hex=(1).to_bytes(48,'little').hex(),round_count=0,weight_bound=0)])
        r=trails.run(interval,m,pathlib.Path(temp));assert [x['solver_result'] for x in r['counts_or_witness']['queries']]==['sat','unsat']
    print('integrated deterministic phase2 contracts passed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);a=p.parse_args();run(a.build_dir)
