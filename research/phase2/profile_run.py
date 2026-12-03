import argparse
import hashlib
import json
import pathlib
import subprocess
import time
import evidence

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build-dir',required=True,type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args();begun=time.monotonic()
    exe=evidence.executable(a.build_dir,'phase2_profile');data=json.loads(subprocess.check_output([str(exe)],text=True,timeout=120))
    for row in data['rows']:
        assert row['p12_calls']==row['ad_bytes']//16+row['message_bytes']//16+2
        assert row['p16_calls']==2 and row['allocation_calls']==1 and row['validation_calls']==1
    manifest=dict(input_model='complete public one-shot AEAD encryption and successful decryption, AD32, sizes16/1024/16384/1048576',planned_count=8,options=dict(linker_wrappers=['cw_permute','cw_clean','cw_alloc','cw_free','cw_validate_aead'],timer='CLOCK_MONOTONIC'))
    r=evidence.record('phase2-complete-aead-profile',manifest,data,begun,
        limitations=['Instrumentation adds substantial overhead; wrapper timers are inclusive and overlap, so do not sum percentages','Permutation timer includes word serialization, rounds and internal cleanse; byte/word cost not individually resolved','Absorption, feedback and output-copy work is included in total/residual, not independently timed','Profile is not the uninstrumented performance comparison'])
    r['binary_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest();evidence.save(a.output,r);print('profile complete:8 conditions and exact permutation/allocation/validation counts')
