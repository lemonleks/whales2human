"""Shared by a3.py and a5.py: cached tag records, wrapped readers, displacement."""
import contextlib, csv, functools, hashlib, os, runpy
from pathlib import Path
import numpy as np, scipy.io
import core

REPO = Path(os.environ.get("W2H_REPO", Path(__file__).resolve().parents[2]))
DATA = Path(os.environ.get("W2H_DATA", "data"))
FS = 10
FIELDS = ("p", "pitch", "roll", "head", "A")
_loadmat, _sha256, _digest, _read = scipy.io.loadmat, hashlib.sha256, hashlib.file_digest, Path.read_bytes
LAST = []           # tag most recently read by the program
STATE = {}          # tag -> {field: array} handed to the program instead of the file's own


def tag_of(path):
    return Path(path).name.split("_")[1][:4]


def file_of(tag):
    return next((DATA / "S06").glob(f"sw??_{tag}prh10.mat"))


@functools.lru_cache(None)
def original(tag):
    d = _loadmat(file_of(tag), squeeze_me=True, variable_names=["fs", *FIELDS])
    assert d["fs"] == FS
    out = {k: np.asarray(d[k], float) for k in FIELDS}
    for v in out.values():
        v.flags.writeable = False
    return out


@functools.lru_cache(None)
def file_sha(path):
    return _sha256(_read(Path(path))).hexdigest()


class Known:
    """A digest computed once from the real bytes of the file."""
    def __init__(self, path):
        self.path = str(path)

    def hexdigest(self):
        return file_sha(self.path)


@contextlib.contextmanager
def readers():
    """While active, S06 arrays come from STATE and each file is hashed only once."""
    def loadmat(path, *a, variable_names=None, **k):
        tag = tag_of(path)
        LAST[:] = [tag]
        src = STATE.get(tag) or original(tag)
        return {"fs": FS, **{f: src[f].copy() for f in FIELDS
                             if f in src and (variable_names is None or f in variable_names)}}
    scipy.io.loadmat = loadmat
    hashlib.sha256 = lambda b=b"", **k: b if isinstance(b, Known) else _sha256(b, **k)
    hashlib.file_digest = lambda f, name, **k: Known(f.name) if name == "sha256" else _digest(f, name, **k)
    Path.read_bytes = lambda self: Known(self)
    try:
        yield
    finally:
        scipy.io.loadmat, hashlib.sha256 = _loadmat, _sha256
        hashlib.file_digest, Path.read_bytes = _digest, _read


def namespace(program):
    with readers():
        return runpy.run_path(str(program), run_name="w2h_library")


@functools.lru_cache(None)
def deployments():
    with (REPO / "experiments/behaviour-labels/deployments.csv").open() as f:
        return {r["tag"][-4:]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}


def span(tag, cut=None):
    """On-animal samples [lo, hi), also ended by the program's own release cut (seconds)."""
    on, off = deployments()[tag]
    n = len(original(tag)["p"])
    return int(np.ceil(on*FS)), min(n, int(FS*min(off, np.inf if cut is None else cut)))


def moved(tag, seconds, cut=None, fields=FIELDS):
    """The tag's record displaced inside its on-animal span; everything else is missing."""
    lo, hi = span(tag, cut)
    k = int(round(seconds*FS))
    out = {}
    for f in fields:
        v = original(tag)[f]
        w = np.full(v.shape, np.nan)
        w[lo:hi] = core.displace(v[lo:hi], k)
        out[f] = w
    return out
