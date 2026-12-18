"""Small deterministic manifests; measurements and source identities kept separate."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import hashlib
import json
import pathlib
import platform
import subprocess
import sys
import time

ROOT = _REPO_ROOT

from research.common.baseline_inputs import identity

from tests import reference as reference

SEED = 0x4357504832303236


def digest_files(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.relative_to(ROOT).as_posix().encode() + b'\x00' + _relocate(p).read_bytes())
    return h.hexdigest()


def tool_fingerprint():
    from research.common.layout import tool_sources
    return digest_files(tool_sources() + [ROOT / 'tests/reference.py'])


def record(experiment, manifest, counts, begun, *, queries=0, limitations=(), solver=None):
    core = identity()
    # ru_maxrss is a per-process maximum; no claim about the process tree.
    try:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak *= 1 if sys.platform == 'darwin' else 1024
    except ImportError:
        peak = None
    return dict(schema_version=1, experiment_id=experiment,
                manifest_hash=hashlib.sha256(json.dumps(manifest,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                manifest=manifest, git_sha=core['core_git_sha'], core_fingerprint=core['core_source_sha256'],
                tool_fingerprint=tool_fingerprint(), round_start=manifest.get('round_start'), round_count=manifest.get('round_count'),
                input_model=manifest['input_model'], dataset_id=manifest.get('dataset_id'), seed=hex(SEED),
                planned_count=manifest['planned_count'], completed_count=manifest['planned_count'], query_count=queries,
                status='complete', stop_reason='finite manifest completed', elapsed_seconds=time.monotonic()-begun,
                peak_memory_bytes=peak, compiler_or_solver_version=dict(solver=solver,python=platform.python_version()),
                options=manifest.get('options',{}), counts_or_witness=counts, statistical_family=None, log_p=None,
                limitations=list(limitations)+['Peak memory measures this Python process, not child C processes; unavailable on Windows',
                                              'No full-round security or AEAD attack claim'])


def save(path, data):
    p = pathlib.Path(path)
    _relocate(p.parent).mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix+'.tmp')
    _relocate(tmp).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    tmp.replace(p)


def c_batch(worker, states, start, count, inverse=False):
    raw = subprocess.check_output([str(_command_arg(worker)),str(_command_arg(start)),str(_command_arg(count)),str(_command_arg(int(inverse)))], input=b''.join(states),timeout=30)
    if len(raw) != len(states)*48:
        raise AssertionError('C runner record count')
    return [raw[i:i+48] for i in range(0,len(raw),48)]


def oracle(data, start, count, inverse=False):
    s = reference.lanes(data)
    rounds = range(start,start+count)
    for r in reversed(rounds) if inverse else rounds:
        s = reference.round_state(s,r,inverse)
    return reference.serialize(s)


def states():
    values = [bytes(48), b'\xff'*48]
    for lane in range(6):
        values.append((1 << (64*lane)).to_bytes(48,'little'))
        values.append((1 << (64*lane+63)).to_bytes(48,'little'))
        values.append(((1 << (64*lane+63)) - (1 << (64*lane))).to_bytes(48,'little'))
    for i in range(8):
        values.append(hashlib.shake_256(b'CrossWeave/phase2/model-check\0'+SEED.to_bytes(8,'little')+i.to_bytes(4,'little')).digest(48))
    return values


def executable(build,name,config='Release'):
    build=pathlib.Path(build)
    for path in (build/name,build/(name+'.exe'),build/config/(name+'.exe'),build/'research'/'phase2'/name,build/'research'/'phase2'/(name+'.exe'),build/'research'/'phase2'/config/(name+'.exe')):
        if _relocate(path).is_file():return path.resolve()
    raise FileNotFoundError(f'{name} not found under {build}; configure/build the optional exact research tools')
