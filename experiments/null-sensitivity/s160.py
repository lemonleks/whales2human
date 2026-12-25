"""Shared by b1.py and b2.py: the Norway 2019 minute table, displaced and planted in memory."""
import contextlib, hashlib, io, os, runpy, warnings
from pathlib import Path
import numpy as np
import rdata
import core

REPO = Path(os.environ.get("W2H_REPO", Path(__file__).resolve().parents[2]))
DATA = Path(os.environ.get("W2H_DATA", "data")) / "s160w" / "Supplementary_data.Rdata"
HERE = Path(__file__).resolve().parent
PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]   # second tag is displaced
SONAR = {"241a", "244a", "255b"}      # pairs (by first tag) that hold a tag of sonar-recheck/exposed.txt
DOMINANT = "241a"                     # 29 August 2019: most scored cases in both real outputs
MINUTE = 60.0

_read = rdata.read_rda
_raw = {}


def original():
    if not _raw:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            d = _read(DATA)
        m = d["mtab"]
        _raw.update(d)
        _raw["names"] = m.index.copy()
        _raw["plain"] = m.reset_index(drop=True)
        ind = m.ind.astype(str).to_numpy()
        _raw["where"] = {t: np.flatnonzero(ind == "sw19_" + t) for p in PAIRS for t in p}
        for w in _raw["where"].values():
            assert np.all(np.diff(w) == 1)
    return _raw


class Tag:
    """One tag's arrays after displacement: start time, depth, buzz flag, control mask."""
    def __init__(self, frame, base, w):
        self.w = w
        self.t = frame.datetime.to_numpy()[w]
        self.p = frame.depth_first.to_numpy(float)[w].copy()
        self.buzz = frame.BUZZ_pres.to_numpy(float)[w].copy()
        self.base = base[w].copy()


def displaced(shifts):
    """Fresh (mtab, mask) with the second tag of pair i moved by shifts[i] minutes.
    Clock, tag name and row name stay; every other column and the mask move together.
    Minutes with no source are missing and outside the mask."""
    o = original()
    src = np.arange(len(o["plain"]))
    for (_, tag), k in zip(PAIRS, shifts):
        w = o["where"][tag]
        s = np.arange(len(w)) - int(k)
        src[w] = np.where((s >= 0) & (s < len(w)), w[0] + s, -1)
    base = np.where(src >= 0, np.asarray(o["fitBool_baseline"], bool)[src], False)
    if (src == np.arange(len(src))).all():
        m = o["plain"].copy()
    else:
        m = o["plain"].reindex(src)
        for c in ("datetime", "ind"):
            m[c] = o["plain"][c].to_numpy() if c == "datetime" else o["plain"][c].array
    m.index = o["names"]
    return m, base


def tags_of(m, base):
    return {t: Tag(m, base, w) for t, w in original()["where"].items()}


def put(m, column, tags, field):
    v = m[column].to_numpy(float).copy()
    for t in tags.values():
        v[t.w] = getattr(t, field)
    m[column] = v
    return m


@contextlib.contextmanager
def reader(m, base):
    """rdata.read_rda gives fresh copies of the prepared table for our file."""
    def fake(path, *a, **k):
        assert Path(path) == DATA
        return {"mtab": m.copy(), "fitBool_baseline": base.copy(),
                "fitBool_exposures": original()["fitBool_exposures"].copy()}
    rdata.read_rda = fake
    try:
        yield
    finally:
        rdata.read_rda = _read


def namespace(program):
    return runpy.run_path(str(program), run_name="study")


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def shifts(r):
    return [int(r.integers(10, 26 if core.HALF else 41)) * int(r.choice([-1, 1])) for _ in PAIRS]


def check_files(program, prefix):
    got = core.sha(program)
    assert got.startswith(prefix), got
    return got
