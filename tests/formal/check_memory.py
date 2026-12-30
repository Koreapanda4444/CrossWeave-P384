"""Public C regressions and ASan/UBSan; distinguish LSan runtime support."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--build-root',required=True,type=Path)
    ap.add_argument('--cc',default='cc')
    ap.add_argument('--allow-unavailable-leaks',action='store_true')
    ap.add_argument('--output',type=Path)
    args=ap.parse_args();build=args.build_root.resolve();build.mkdir(parents=True,exist_ok=True)
    logs={}
    def run(name,cmd,env=None):
        r=subprocess.run(list(map(str,cmd)),text=True,capture_output=True,env=env)
        logs[name]=r.stdout+r.stderr
        assert r.returncode==0,name+'\n'+logs[name]
        print(name+': passed',flush=True)
        return r
    with tempfile.TemporaryDirectory(prefix='lsan-probe-',dir=build) as d:
        d=Path(d);source=d/'probe.c';binary=d/'probe'
        source.write_text('int main(void) { return 0; }\n')
        run('leak_probe_build',[args.cc,'-fsanitize=address','-g',source,'-o',binary])
        env=dict(os.environ);env['ASAN_OPTIONS']='detect_leaks=1'
        r=subprocess.run([str(binary)],text=True,capture_output=True,env=env)
        logs['leak_probe_run']=r.stdout+r.stderr
        if r.returncode!=0:
            assert args.allow_unavailable_leaks and 'LeakSanitizer' in r.stderr and 'ptrace' in r.stderr,logs['leak_probe_run']
            leak='UNAVAILABLE_PTRACE'
        else:
            source.write_text('#include <stdlib.h>\nstatic void *volatile slot;\nint main(void) { slot=malloc(64);slot=0;return 0; }\n')
            run('leak_negative_control_build',[args.cc,'-fsanitize=address','-g',source,'-o',binary])
            r=subprocess.run([str(binary)],text=True,capture_output=True,env=env)
            logs['leak_negative_control_run']=r.stdout+r.stderr
            assert r.returncode!=0 and '64 byte(s) leaked' in r.stderr,logs['leak_negative_control_run']
            leak='AVAILABLE_NEGATIVE_CONTROL_DETECTED'
    suites={}
    for profile,sanitized in [('release',False),('sanitize',True)]:
        directory=build/profile
        run(profile+'_configure',['cmake','-S',ROOT,'-B',directory,'-DBUILD_TESTING=ON',
            '-DCMAKE_BUILD_TYPE='+('Debug' if sanitized else 'Release'),'-DCMAKE_C_COMPILER='+args.cc,
            '-DCRYPTO_ENABLE_SANITIZERS='+('ON' if sanitized else 'OFF')])
        run(profile+'_build',['cmake','--build',directory,'--parallel','2'])
        env=dict(os.environ);env['UBSAN_OPTIONS']='halt_on_error=1'
        env['ASAN_OPTIONS']='detect_leaks='+('0' if leak=='UNAVAILABLE_PTRACE' else '1')
        report=directory/'results.xml'
        run(profile+'_ctest',['ctest','--test-dir',directory,'--output-on-failure','--output-junit',report],env)
        tree=ET.parse(report).getroot();suites[profile]={'tests':int(tree.attrib['tests']),
            'failures':int(tree.attrib['failures']),'ASan_UBSan':sanitized,
            'leak_detection':sanitized and leak!='UNAVAILABLE_PTRACE'}
        assert int(tree.attrib['failures'])==0
        details=(directory/'Testing/Temporary/LastTest.log').read_text()
        assert '704 aligned/unaligned packed in-place cases' in details
        logs[profile+'_packed_case_summary']=[line for line in details.splitlines() if 'packed in-place cases' in line][0]
    result={'status':'passed','compiler':subprocess.check_output([args.cc,'--version'],text=True).splitlines()[0],
            'leak_runtime':leak,'suites':suites,'new_packed_layout_cases':704,
            'existing_contracts':['argument_contracts','allocation_failures','tampering','boundaries','permutation_api'],
            'production_sources_changed':False,'scope':'finite live-object tests and sanitizers; no proof of all C behavior',
            'logs':logs}
    if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','leak_runtime','suites')}))


if __name__=='__main__':main()
