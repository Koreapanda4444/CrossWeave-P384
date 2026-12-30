"""Build the independent safe-Rust reference and check immutable KATs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
RUST = ROOT / 'reference/rust'


def packet(op, key, nonce, ad, data, tag=b''):
    return bytes([op]) + key + nonce + struct.pack('<QQ', len(ad), len(data)) + ad + data + tag


def invoke(executable, data, expected_status=0):
    r = subprocess.run([str(executable)], input=data, capture_output=True)
    assert r.returncode == expected_status, (executable, r.returncode, r.stderr[:512])
    if expected_status:
        assert not r.stdout, 'failure released output'
    return r.stdout


def build(cargo='cargo'):
    cargo = shutil.which(cargo)
    assert cargo, 'cargo unavailable'
    env = dict(os.environ)
    env['PATH'] = str(Path(cargo).parent) + os.pathsep + env.get('PATH', '')
    logs = {}
    version = subprocess.check_output([str(Path(cargo).with_name('rustc')), '--version'], text=True).strip()
    assert version.startswith('rustc 1.85.1 '), version
    for profile in ('debug', 'release'):
        cmd = [cargo, 'test', '--locked', '--offline'] + (['--release'] if profile == 'release' else [])
        r = subprocess.run(cmd, cwd=RUST, env=env, text=True, capture_output=True)
        logs[profile] = r.stdout + r.stderr
        assert r.returncode == 0 and '4 passed; 0 failed' in r.stdout, logs[profile]
    subprocess.run([cargo, 'build', '--locked', '--offline', '--release'], cwd=RUST, env=env, check=True)
    suffix = '.exe' if os.name == 'nt' else ''
    return RUST / ('target/release/crossweave-reference' + suffix), version, logs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cargo', default='cargo')
    ap.add_argument('--output', type=Path)
    args = ap.parse_args()
    subprocess.run([sys.executable, str(RUST / 'generate_constants.py')], check=True)
    exe, version, logs = build(args.cargo)
    vectors = json.loads((ROOT / 'tests/vectors.json').read_text())
    count_p = count_aead = 0
    for row in vectors['permutation']:
        for op, name in enumerate(('p12', 'p16')):
            assert invoke(exe, bytes([op]) + bytes.fromhex(row['input'])).hex() == row[name]
            count_p += 1
    for row in vectors['aead_fixed'] + vectors['aead_boundary']:
        key, nonce, ad, p, c, t = [bytes.fromhex(row[f]) for f in ('key','nonce','ad','plaintext','ciphertext','tag')]
        assert invoke(exe, packet(2, key, nonce, ad, p)) == c + t
        assert invoke(exe, packet(3, key, nonce, ad, c, t)) == p
        bad = bytes([t[0] ^ 1]) + t[1:]
        invoke(exe, packet(3, key, nonce, ad, c, bad), 7)
        count_aead += 1
    result = {'status':'passed', 'rustc':version, 'external_crates':0, 'C_FFI':False,
              'unit_tests_per_profile':4, 'profiles':['debug','release'], 'logs':logs,
              'fixed_permutation_outputs':count_p, 'fixed_aead_records':count_aead,
              'fixed_aead_operations_per_record':['encrypt','decrypt','modified-tag rejection'],
              'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted((RUST / 'src').glob('*.rs'))},
              'scope':'test-only functional reference; no Rust zeroization or constant-time assurance'}
    if args.output: args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','fixed_permutation_outputs','fixed_aead_records')}))


if __name__ == '__main__': main()
