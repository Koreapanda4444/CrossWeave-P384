"""Phase-three provenance, canonical inputs and atomic evidence writes."""
import hashlib
import importlib.metadata
import json
import pathlib
import platform
import struct
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research'))
from common import identity

SEED = 0x4357504833303236


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def files_digest(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.relative_to(ROOT).as_posix().encode() + b'\0' + p.read_bytes())
    return h.hexdigest()


def fingerprints():
    paths = [p for p in (ROOT/'research/phase3').rglob('*') if p.suffix in ('.py', '.c', '.txt')]
    paths += [ROOT/'CMakeLists.txt', ROOT/'tests/reference.py', ROOT/'research/phase2/model.py']
    return dict(core=identity()['core_source_sha256'], tool=files_digest(paths),
                model=files_digest([p for p in paths if p.name in ('dag.py', 'constraints.py', 'model.py')]))


def git():
    try:
        return subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'], text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def save(path, data):
    p = pathlib.Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    tmp.replace(p)


def samples(case, start, count, dataset, chunk, n):
    if not case or '\0' in case or n < 0 or n > 4096:
        raise ValueError('invalid canonical sample domain')
    prefix = b'CrossWeave/phase3/'+case.encode('ascii')+b'\0'
    prefix += struct.pack('<QIIIQ', SEED, start, count, dataset, chunk)
    return hashlib.shake_256(prefix).digest(48*n)


class Record:
    def __init__(self, experiment, manifest, binaries=()):
        self.begun = time.monotonic()
        self.base = dict(schema_version=1, experiment_id=experiment, manifest=manifest,
                         manifest_sha256=digest(manifest), fingerprints=fingerprints(),
                         binaries={str(p):sha(p) for p in binaries}, start_git_sha=git(),
                         start_time=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                         seed=hex(SEED), versions={'python':platform.python_version(),
                           'z3-solver':importlib.metadata.version('z3-solver'),
                           'python-sat':importlib.metadata.version('python-sat')},
                         memory_method='not measured by this record; associated external execution records explicitly report any sampled tree RSS')

    def finish(self, data, status='complete', reason='finite plan completed'):
        return dict(self.base, end_git_sha=git(), end_time=datetime.now(timezone.utc).isoformat(),
                    elapsed_seconds=time.monotonic()-self.begun, status=status, stop_reason=reason, **data)
