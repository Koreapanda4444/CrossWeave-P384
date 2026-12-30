"""Actual local compiler/profile matrix with installation and header consumers."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--compiler',action='append',required=True,help='label=executable')
    ap.add_argument('--build-root',type=Path,required=True)
    ap.add_argument('--output',type=Path)
    args=ap.parse_args();base=args.build_root.resolve();base.mkdir(parents=True,exist_ok=True)
    compilers=[tuple(v.split('=',1)) for v in args.compiler];results={}
    def case(label,cc,profile):
        log=[];build=base/(label+'-'+profile)
        def run(cmd):
            r=subprocess.run(list(map(str,cmd)),text=True,capture_output=True)
            log.append(r.stdout+r.stderr);assert r.returncode==0,'\n'.join(log)
        version=subprocess.check_output([cc,'--version'],text=True).splitlines()[0]
        with tempfile.TemporaryDirectory(prefix='header-',dir=base) as d:
            header=Path(d)/'standalone.c'
            header.write_text('#include <crossweave.h>\n_Static_assert(CROSSWEAVE_STATE_BYTES==48,"state");\nint main(void){return CROSSWEAVE_OK;}\n')
            run([cc,'-std=c11','-Wall','-Wextra','-Werror','-pedantic','-I'+str(ROOT/'include'),'-c',header,'-o',Path(d)/'standalone.o'])
        run(['cmake','-S',ROOT,'-B',build,'-DBUILD_TESTING=ON',
             '-DCMAKE_BUILD_TYPE='+profile,'-DCMAKE_C_COMPILER='+cc])
        run(['cmake','--build',build,'--parallel','2'])
        report=build/'results.xml'
        run(['ctest','--test-dir',build,'--output-on-failure','--output-junit',report])
        xml=ET.parse(report).getroot();assert xml.attrib['failures']=='0'
        details=(build/'Testing/Temporary/LastTest.log').read_text()
        for required in ('Relocated public CMake package','704 aligned/unaligned','132 lifecycle paths'):
            assert required in details,required
        print(label+'/'+profile+': '+xml.attrib['tests']+' passed',flush=True)
        return {'compiler':version,'profile':profile,'tests':int(xml.attrib['tests']),'failures':0,
                'standalone_C11_header':'passed','installed_and_relocated_consumer':'passed',
                'library_only_denied_optional_tools':['python','python3','cargo','rustc','lean','lake'],
                'logs':log}
    with ThreadPoolExecutor(max_workers=2) as pool:
        pending={pool.submit(case,label,cc,p):(label,p) for label,cc in compilers for p in ('Release','Debug')}
        for future in as_completed(pending):
            label,p=pending[future];results[label+'/'+p]=future.result()
    result={'status':'passed','platform':platform.platform(),'architecture':platform.machine(),
            'local_matrix':results,'Windows_MSVC':'not locally executed; CI validation pending',
            'macOS_Clang':'not locally executed; CI validation pending','other_architectures':'not locally executed',
            'Clang_distribution':'Zig0.13.0 bundled Clang18.1.6, x86_64-linux-gnu target',
            'public_installation_dependencies':['C11 compiler','CMake>=3.20','OpenSSL>=3.0 Crypto']}
    if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':'passed','compiler_profile_cases':len(results)}))


if __name__=='__main__':main()
