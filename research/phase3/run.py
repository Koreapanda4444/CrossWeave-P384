"""Execute a frozen command manifest; full manifests are supplied explicitly."""
import argparse
import json
import pathlib
import execution

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite', choices=['smoke','full'], required=True)
    p.add_argument('--build-dir',type=pathlib.Path,required=True);p.add_argument('--config',default='Release')
    p.add_argument('--manifest',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--resume',action='store_true');a=p.parse_args()
    m=json.loads(a.manifest.read_text())
    if not m['tasks']: raise ValueError('empty research plan')
    print(json.dumps(execution.campaign(m,a.output,a.resume),indent=2))
