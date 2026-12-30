"""Portable public-library CI, independent references and source assurance."""
import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--build-root',type=Path,default=ROOT/'build-native')
    ap.add_argument('--profile',action='append',choices=['Release','Debug'])
    args=ap.parse_args();base=args.build_root.resolve();base.mkdir(parents=True,exist_ok=True)
    logs={};cases={}
    def run(name,cmd):
        r=subprocess.run(list(map(str,cmd)),cwd=ROOT,text=True,capture_output=True)
        logs[name]=r.stdout+r.stderr
        assert r.returncode==0,name+'\n'+logs[name]
        print(name+': passed',flush=True)
    for profile in args.profile or ['Release','Debug']:
        build=base/profile
        cmd=['cmake','-S',ROOT,'-B',build,'-DBUILD_TESTING=ON','-DCMAKE_BUILD_TYPE='+profile]
        if os.name=='nt':cmd+=['-A','x64']
        if os.environ.get('OPENSSL_ROOT_DIR'):cmd+=['-DOPENSSL_ROOT_DIR='+os.environ['OPENSSL_ROOT_DIR']]
        run(profile+'_configure',cmd)
        run(profile+'_build',['cmake','--build',build,'--config',profile,'--parallel','2'])
        report=build/'results.xml'
        run(profile+'_ctest',['ctest','--test-dir',build,'-C',profile,'--output-on-failure','--output-junit',report])
        xml=ET.parse(report).getroot();assert xml.attrib['failures']=='0'
        metadata=next((build/'CMakeFiles').glob('*/CMakeCCompiler.cmake')).read_text()
        identity={key:re.search(r'set\('+key+r' "([^"]*)"\)',metadata).group(1)
                  for key in ('CMAKE_C_COMPILER_ID','CMAKE_C_COMPILER_VERSION')}
        environment=build/(profile+'/environment.exe' if os.name=='nt' else 'environment')
        cases[profile]={'tests':int(xml.attrib['tests']),'failures':0,'compiler':identity,
                        'linked_OpenSSL':subprocess.check_output([str(environment)],text=True).strip()}
    run('source_refinement',[sys.executable,'tests/formal/check_refinement.py'])
    run('source_dataflow',[sys.executable,'tests/formal/check_flow.py'])
    run('Rust_KAT',[sys.executable,'tests/formal/check_rust.py','--output',base/'rust.json'])
    exe=base/'Release'/('Release/interop_runner.exe' if os.name=='nt' else 'interop_runner')
    rust=ROOT/'reference/rust/target/release'/('crossweave-reference.exe' if os.name=='nt' else 'crossweave-reference')
    run('interoperability',[sys.executable,'tests/formal/check_interoperability.py',
        '--c-runner',exe,'--rust-runner',rust,'--output',base/'interoperability.json'])
    result={'status':'passed','os':platform.system(),'architecture':platform.machine(),
            'CMake':subprocess.check_output(['cmake','--version'],text=True).splitlines()[0],
            'Python':sys.version,'C_profiles':cases,'Rust_KAT':'passed','three_language_interoperability':'passed','logs':logs}
    (base/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='logs'}))


if __name__=='__main__':main()
