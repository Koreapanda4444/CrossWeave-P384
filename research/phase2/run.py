"""Bounded campaign entry point. Run independent components with frozen manifests."""
import argparse
import json
import pathlib
import campaign
import evidence


def executable(build,name,config='Release'):
    for path in (build/name,build/(name+'.exe'),build/'research'/'phase2'/name,build/'research'/'phase2'/(name+'.exe'),build/'research'/'phase2'/config/(name+'.exe')):
        if path.is_file():return path.resolve()
    raise FileNotFoundError(f'{name} not found under {build}; configure/build the optional phase2 tools')


def main():
    p=argparse.ArgumentParser();p.add_argument('--suite',choices=['fixed','discovery','manifest'],required=True)
    p.add_argument('--build-dir',type=pathlib.Path,required=True);p.add_argument('--config',default='Release')
    p.add_argument('--manifest',type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path)
    p.add_argument('--resume',action='store_true');p.add_argument('--max-chunks',type=int)
    a=p.parse_args()
    manifest=json.loads(a.manifest.read_text()) if a.manifest else (campaign.fixed_manifest() if a.suite=='fixed' else campaign.discovery_manifest())
    r=campaign.run(executable(a.build_dir,'phase2_campaign_worker',a.config),manifest,a.output,resume=a.resume,max_chunks=a.max_chunks)
    print(json.dumps({k:r[k] for k in ('status','planned_count','completed_count','elapsed_seconds','stop_reason')}))

if __name__=='__main__':main()
