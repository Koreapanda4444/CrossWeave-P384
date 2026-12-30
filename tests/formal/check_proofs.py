"""Clean Lean build, KAT execution, public theorem inventory and transitive axiom audit.

No proof cache or external Lean package is imported from the working checkout.
The printed trust set is enforced rather than treating a successful build as sufficient.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound', 'Lean.ofReduceBool'}
FORBIDDEN = re.compile(r'\b(sorry|admit|axiom|unsafe|partial|implemented_by|extern)\b')


def scan(source):
    # Project Lean sources contain no nested block comments or multiline strings.
    assert not re.search(r'/\-(?:(?!\-/).)*?/\-', source, re.S), 'review nested comment'
    code = re.sub(r'/\-.*?\-/|--[^\n]*|"(?:\\.|[^"\\])*"', '', source, flags=re.S)
    assert FORBIDDEN.search(code) is None, 'uncompleted proof or project trust extension'
    return code


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lake', default='lake')
    ap.add_argument('--output', type=Path)
    args = ap.parse_args()
    lake = shutil.which(args.lake)
    assert lake, 'lake executable unavailable'
    sources = sorted((ROOT / 'proofs').rglob('*.lean'))
    sources = [p for p in sources if '.lake' not in p.parts]
    inventory, hashes, private_count = {}, {}, 0
    for p in sources:
        code = scan(p.read_text())
        namespaces = re.findall(r'^namespace ([\w.]+)', code, re.M)
        assert len(namespaces) <= 1, 'inventory requires explicit namespace review'
        namespace = namespaces[0] + '.' if namespaces else ''
        names = re.findall(r'^(?:@\[[^\n]*\]\s*)?theorem (\w+)', code, re.M)
        inventory[str(p.relative_to(ROOT))] = [namespace + n for n in names]
        private_count += len(re.findall(r'^private theorem ', code, re.M))
        hashes[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    controls = []
    for invalid in ('theorem hole : True := by sorry', 'axiom target : True',
                    'unsafe def escape : Nat := 0'):
        try:
            scan(invalid)
        except AssertionError:
            controls.append('rejected')
        else:
            raise AssertionError('negative trust control accepted')
    logs = {}
    with tempfile.TemporaryDirectory(prefix='cw-proof-audit-') as d:
        work = Path(d) / 'proofs'
        shutil.copytree(ROOT / 'proofs', work, ignore=shutil.ignore_patterns('.lake'))
        def run(name, argv):
            r = subprocess.run(argv, cwd=work, text=True, capture_output=True)
            logs[name] = r.stdout + r.stderr
            assert r.returncode == 0, name + '\n' + logs[name]
            assert 'warning:' not in logs[name].lower(), name + ': review Lean warning'
            print(name + ': passed', flush=True)
            return logs[name]
        version = run('version', [lake, 'env', 'lean', '--version']).strip()
        assert 'version 4.19.0,' in version, version
        run('clean_build', [lake, 'build'])
        run('model_KAT', [lake, 'exe', 'spec-check'])
        names = [n for group in inventory.values() for n in group]
        audit = work / 'Audit.lean'
        audit.write_text('import CrossWeave\n' + ''.join('#print axioms ' + n + '\n' for n in names))
        raw = run('transitive_axioms', [lake, 'env', 'lean', str(audit)])
        matches = re.findall(r"'([^']+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^]]*)\])", raw)
        assert [n for n, _ in matches] == names, 'theorem audit coverage mismatch'
        axioms = {n: [a.strip() for a in ax.split(',') if a.strip()] for n, ax in matches}
        for name, used in axioms.items():
            assert set(used) <= ALLOWED, (name, used)
    result = {'status': 'passed', 'toolchain': version, 'clean_cache': True,
              'public_theorems': len(names), 'private_helpers_transitively_checked': private_count,
              'inventory': inventory, 'source_sha256': hashes,
              'transitive_axioms': axioms, 'allowed_trust_set': sorted(ALLOWED),
              'negative_controls': controls, 'model_KAT': {'permutation': 8, 'aead': 2},
              'logs': logs,
              'manual_not_machine_checked': ['adaptive privacy/authenticity game coupling',
                  'full probability-game/ghost correspondence', 'restricted C source bridge'],
              'not_proved': ['small quantitative separation beta', 'security of fixedR',
                             'whole C memory/compiler correctness', 'physical side channels']}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': 'passed', 'public_theorems': len(names), 'negative_controls': 3}))


if __name__ == '__main__':
    main()
