"""Audit unchanged historical evidence and current assurance claims/references."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from research.common.layout import verify
INDEX=ROOT/'research/results/validation/assurance-evidence-index.json'
CLASSES={'PROVED','MACHINE_CHECKED','CONDITIONAL','TESTED','REVIEWED','OPEN','NOT_EVALUATED'}


def current_files():
    fixed=['CMakeLists.txt','README.md','README.ko.md','tests/check_install.py',
           'docs/security_ko.md','docs/validation_ko.md','docs/api_ko.md','docs/implementation_ko.md',
           'docs/performance_ko.md','docs/spec_ko.md',
           'proofs/lean-toolchain','proofs/lakefile.toml','proofs/lake-manifest.json']
    patterns=['.github/workflows/*.yml','docs/formal/*.md','docs/formal/*.json',
              'docs/reports/*.md','proofs/**/*.lean','reference/rust/src/*.rs',
              'reference/rust/*.toml','reference/rust/Cargo.lock','reference/rust/*.md',
              'reference/rust/*.py','tests/formal/*.py','tests/formal/*.c','tests/assurance/*.[ch]']
    paths={ROOT/p for p in fixed}
    for pattern in patterns:paths.update(ROOT.glob(pattern))
    return sorted(p for p in paths if p.is_file() and '.lake' not in p.parts)


def hash_files():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in current_files()}


def references():
    count=0
    for p in [*ROOT.glob('README*.md'),*ROOT.glob('docs/**/*.md'),*ROOT.glob('reference/**/*.md')]:
        for link in re.findall(r'\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)',p.read_text()):
            if link.startswith(('https:','http:','mailto:','#')):continue
            target=link.split('#',1)[0]
            if not target:continue
            assert (p.parent/target).exists(),str(p.relative_to(ROOT))+': '+link
            count+=1
    return count


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    ap.add_argument('--output',type=Path)
    args=ap.parse_args()
    historical=verify()
    registry=json.loads((ROOT/'docs/formal/claims.json').read_text())
    for c in registry['claims']:
        assert c['classification'] in CLASSES,c['id']
        for name in c['evidence']:assert (ROOT/name).is_file(),(c['id'],name)
    audit=json.loads((ROOT/'research/results/validation/formal-assumption-audit.json').read_text())
    names=[]
    for p in (ROOT/'proofs/CrossWeave').glob('*.lean'):
        names+=re.findall(r'^(?:@\[[^\n]*\]\s*)?theorem (\w+)',p.read_text(),re.M)
    assert len(names)==audit['public_theorems']==229
    assert sum(map(len,audit['inventory'].values()))==229
    history=json.loads((ROOT/'research/results/validation/progress.json').read_text())
    for row in history:
        sha=row['sha']
        if sha:
            message=subprocess.check_output(['git','show','-s','--format=%s',sha],cwd=ROOT,text=True).strip()
            assert message==row['message'].splitlines()[0],(row['step'],sha)
    links=references();actual=hash_files()
    if args.write:
        INDEX.write_text(json.dumps({'schema':1,'scope':'current assurance code/docs and dependency pins; historical evidence independently verified; mutable progress and verification records excluded','files':actual},indent=2)+'\n')
    else:
        expected=json.loads(INDEX.read_text())['files']
        assert actual==expected,'assurance source/document fingerprints changed; regenerate with --write after review'
    result={'status':'passed','historical':historical,'assurance_files':len(actual),
            'claims':len(registry['claims']),'public_theorems':229,'local_markdown_links':links,
            'recorded_progress_entries':len(history),'original_results_rewritten':False,
            'scope':'integrity and reference consistency; no new cryptanalytic conclusions'}
    if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':main()
