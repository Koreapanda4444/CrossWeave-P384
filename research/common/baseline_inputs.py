
# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, glob_paths as _glob_paths, command_arg as _command_arg
import hashlib,json,pathlib,struct,subprocess
ROOT=_REPO_ROOT
SEED=0x43574e4f56303926

def sample_input(label,rounds,delta_index,dataset_index):
    return b'CrossWeave/research/'+label.encode('ascii')+b'\0'+struct.pack('<QIII',SEED,rounds,delta_index,dataset_index)

def samples(label,rounds,delta_index,dataset_index,n):
    return hashlib.shake_256(sample_input(label,rounds,delta_index,dataset_index)).digest(48*n)

def identity():
    paths=sorted(list(_glob_paths(ROOT / 'src', '*', recursive=False)) + list(_glob_paths(ROOT / 'include', '*.h', recursive=False)))
    digest=hashlib.sha256()
    for p in paths:digest.update(str(_command_arg(p.relative_to(ROOT))).encode() + b'\x00' + _relocate(p).read_bytes())
    try:git_sha=subprocess.check_output(['git','-C',str(_command_arg(ROOT)),'rev-parse','HEAD'],text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError):git_sha=None
    return {'core_git_sha':git_sha,'core_source_sha256':digest.hexdigest(),'seed':hex(SEED)}

def save(path,data):
    path=pathlib.Path(path);_relocate(path.parent).mkdir(parents=True, exist_ok=True)
    _relocate(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
