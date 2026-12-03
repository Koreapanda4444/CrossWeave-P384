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
    p=argparse.ArgumentParser();p.add_argument('--suite',choices=['full','smoke','fixed','discovery','manifest'],required=True)
    p.add_argument('--build-dir',type=pathlib.Path,required=True);p.add_argument('--config',default='Release')
    p.add_argument('--manifest',type=pathlib.Path);p.add_argument('--output',required=True,type=pathlib.Path)
    p.add_argument('--resume',action='store_true');p.add_argument('--max-chunks',type=int)
    a=p.parse_args()
    if a.max_chunks is not None and a.max_chunks<0:p.error('--max-chunks must be nonnegative')
    if a.suite in ('full','smoke'):
        import orchestrate
        manifest=json.loads((a.manifest or pathlib.Path(__file__).with_name('default_manifest.json')).read_text())
        if a.suite=='smoke':manifest=orchestrate.smoke_manifest(manifest)
        result=orchestrate.run(a.build_dir,manifest,a.output,a.resume,a.max_chunks,config=a.config)
        print(json.dumps({k:result[k] for k in ('status','completed_count','elapsed_seconds','peak_memory_bytes')}))
        return 0 if result['status']=='complete' else 2
    manifest=json.loads(a.manifest.read_text()) if a.manifest else (campaign.fixed_manifest() if a.suite=='fixed' else campaign.discovery_manifest())
    r=campaign.run(executable(a.build_dir,'phase2_campaign_worker',a.config),manifest,a.output,resume=a.resume,max_chunks=a.max_chunks)
    print(json.dumps({k:r[k] for k in ('status','planned_count','completed_count','elapsed_seconds','stop_reason')}))

if __name__=='__main__':raise SystemExit(main())
