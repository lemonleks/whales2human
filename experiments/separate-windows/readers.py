"""Use the two existing T-5218 readers in a temporary pinned checkout."""
import contextlib
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
import os
from pathlib import Path
from shutil import copyfile
from subprocess import check_output
from tempfile import TemporaryDirectory

STUDY = Path('experiments/echo-opportunities')
FROZEN = 'd6988d7ea09e5add7ec72f5912852089bfcd2ac4'
PIN = 'ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049'
READERS = {
    'audit': '91f8f32ba42b4e1ffef1f8656bab8391e8c6953721729258a20977b652f3ed81',
    'check': 'b1a27d5e4cf6e949dacae11c739f1cff0e34a8c1f2d3696204b7f3a351c0196a',
}


def load(name):
    path = (STUDY/(name+'.py')).resolve()
    if sha256(path.read_bytes()).hexdigest()!=READERS[name]:
        raise ValueError('unexpected T-5218 reader '+name)
    spec = spec_from_file_location(name,path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextlib.contextmanager
def pinned():
    if not __debug__:
        raise RuntimeError('Leave assertions enabled')
    ledger = Path('tools/known-faults.csv')
    raw = ledger.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raw = check_output(['git','show',FROZEN+':'+ledger.as_posix()])
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('unexpected T-5195 ledger')
    paths = [Path('experiments')/name for name in
             ('dual-echo-dive/plan.md','deep-gulf/positions.csv','gulf-fast-start/deployments.csv')]
    paths += [Path('experiments/group-turns')/group/(s+'.csv')
              for group in ('new','known') for s in ('encounters','moments','pieces')]
    paths += [STUDY/name for name in ('plan.md','audit.py','check.py','summary.txt')]
    with TemporaryDirectory() as tmp:
        for p in paths:
            (Path(tmp)/p).parent.mkdir(exist_ok=True,parents=True)
            copyfile(p,Path(tmp)/p)
        (Path(tmp)/ledger.parent).mkdir()
        (Path(tmp)/ledger).write_bytes(raw)
        cwd = Path.cwd()
        try:
            os.chdir(tmp)
            yield load('audit'),load('check')
        finally:
            os.chdir(cwd)
