"""Shared by a1.py, a2.py, a4.py: S06 readers, displacement, cue lists. No program text is changed."""
import contextlib, csv, hashlib, json, os, re, runpy, sys, time
from decimal import Decimal
from pathlib import Path
import numpy as np
import scipy.io

sys.dont_write_bytecode = True          # the repository is read only
import core

REPO = Path(os.environ.get("W2H_REPO", Path(__file__).resolve().parents[2]))
DATA = Path(os.environ.get("W2H_DATA", "data"))
REV = Path(os.environ.get("W2H_REV", "rev"))
HERE = Path(__file__).resolve().parent
S_CELL, G3_CELL = 99, 98                 # rng cell numbers outside the scored grid

_loadmat, _digest, _sha, _bytes = scipy.io.loadmat, hashlib.file_digest, hashlib.sha256, Path.read_bytes
STATE = None                             # tag -> {p, pitch, roll} seen by the program; None = file
_orig, _hash, _spans, _calls = {}, {}, {}, {}
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
           "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29", "061": "2015-03-02",
         "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31", "091": "2015-04-01"}


def tag_of(name):
    m = re.search(r"sw\d\d_(\w{4})prh", str(name))
    return m and m.group(1)


def original(tag):
    if tag not in _orig:
        path = next((DATA / "S06").glob(f"sw??_{tag}prh10.mat"))
        d = _loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch", "roll"])
        _orig[tag] = {k: d[k] for k in ("fs", "p", "pitch", "roll")}
    return _orig[tag]


def loadmat(path, *a, **k):
    tag = tag_of(path)
    if tag is None:
        return _loadmat(path, *a, **k)
    o, s = original(tag), (STATE or {}).get(tag, {})
    return {n: np.array(s.get(n, o[n]), copy=True) for n in k["variable_names"]}


class Digest:
    def __init__(self, h): self.h = h
    def hexdigest(self): return self.h


class Token(bytes):
    """Stands for the bytes of a sensor file that has been hashed once in this process."""


def _hex(path):
    path = str(path)
    if path not in _hash:
        with open(path, "rb") as f:
            _hash[path] = _digest(f, "sha256").hexdigest()
    return _hash[path]


def file_digest(f, name, *a, **k):
    return Digest(_hex(f.name)) if tag_of(f.name) else _digest(f, name, *a, **k)


def read_bytes(self):
    if not tag_of(self):
        return _bytes(self)
    t = Token()
    t.path = str(self)
    return t


def sha256(b=b"", *a, **k):
    return Digest(_hex(b.path)) if isinstance(b, Token) else _sha(b, *a, **k)


@contextlib.contextmanager
def seen(state):
    """Programs loaded inside read `state` (tag -> arrays) in place of the sensor files."""
    global STATE
    old, STATE = STATE, state
    scipy.io.loadmat, hashlib.file_digest = loadmat, file_digest
    hashlib.sha256, Path.read_bytes = sha256, read_bytes
    try:
        yield
    finally:
        STATE = old
        scipy.io.loadmat, hashlib.file_digest = _loadmat, _digest
        hashlib.sha256, Path.read_bytes = _sha, _bytes


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(core.Tap()):
        return f(*a, **k)


def cues(tag):
    """(row, label, first arrival, gaps) of every call on a tag that is not the wearer's."""
    if not _calls:
        with (DATA / "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                if r["Whale"] != "1":
                    gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
                    _calls.setdefault(r["REC"][2:6], []).append((i, r["Whale"], Decimal(r["TsTo"]), gaps))
    return _calls[tag]


def span(tag):
    """On-animal samples [first, last) from deployments.csv and the programs' release cut."""
    if not _spans:
        with (REPO / "experiments/behaviour-labels/deployments.csv").open() as f:
            for r in csv.DictReader(f):
                _spans[r["tag"][-4:]] = (int(r["on_whale_s"]), int(r["off_whale_s"]))
    on, off = _spans[tag]
    off = min(off, RELEASE.get(tag, 10**9) - 30, len(original(tag)["p"]) // 10)
    return 10 * on, 10 * off


def move(tag, k):
    """The record moved by k samples inside the on-animal span; the rest is missing."""
    a, b = span(tag)
    out = {}
    for n in ("p", "pitch", "roll"):
        x = np.full(len(original(tag)[n]), np.nan)
        x[a:b] = core.displace(original(tag)[n][a:b], k)
        out[n] = x
    return out


def valid(tag, k):
    a, b = span(tag)
    return max(a, a + k), min(b, b + k)


BOUTS = core.bouts


def draw_world(test, cell, draw, tags, is_cue, key, spec):
    """Displacements and responses. The same numbers are drawn whatever is planted."""
    r = core.rng(test, cell, draw)
    days = sorted({DATES[t[:3]] for t in tags})
    shift = {d: int(round(10 * core.displacement(r))) for d in days}
    items = []
    for t in tags:
        c = [x for x in cues(t) if is_cue(x)]
        for i in BOUTS([float(x[2]) for x in c]):
            items.append((t, c[i][0], float(key(c[i])), c[i][1]))
    when = [DATES[t[:3]] for t, *_ in items]
    q = spec.get("q", 0)
    # drawn before and apart from any planting, so planted and unplanted arrays share one world
    answer = core.responders(r, len(items), q, when if spec.get("vary") else None)
    late, side = r.random(len(items)), r.choice([-1, 1], len(items))
    if spec.get("real"):
        shift = dict.fromkeys(days, 0)
    responses = {t: [] for t in tags}
    for (t, row, at, label), day, yes, u, s in zip(items, when, answer, late, side):
        if yes and day != spec.get("drop"):
            responses[t].append((row, at, u, s, label))
    base = {t: ({n: original(t)[n] for n in ("p", "pitch", "roll")} if spec.get("real")
                else move(t, shift[DATES[t[:3]]])) for t in tags}
    first = {(t, row) for t, row, *_ in items}
    return base, shift, responses, first


def fits(tag, k, start, back):
    a, b = valid(tag, k)
    return a <= 10 * start and 10 * (start + back) < b


def sink(dw, start, n, back, decay=60.0, i0=0):
    """Depth offset of one response: integral of the extra downward speed, then given back."""
    t = (np.arange(i0, i0 + n) / 10) - start
    dp = np.cumsum(np.clip(dw, -1.5, 1.5)) * .1
    return dp * (1 - core.ramp((t - back) / decay))


def wet(p, dp):
    """Never lifted above the surface (or above a slightly negative original reading)."""
    return np.maximum(p + dp, np.minimum(p, 0))


def namespace(program):
    with seen({}):
        return runpy.run_path(str(program), run_name="probe")


def check_program(path, prefix):
    if core.sha(path)[:8] != prefix:
        raise ValueError(f"program changed: {path}")


def load_s(name):
    return json.loads((HERE / f"S-{name}.json").read_text())


def save_s(name, d):
    p = HERE / f"S-{name}.json"
    if p.exists():
        raise SystemExit(f"{p} exists; S is measured once")
    p.write_text(json.dumps(d, indent=1) + "\n")


def physical(mod, n=20):
    """Planted records against the unplanted ones: pitch range, surface, largest step."""
    bad, worst = [], 0
    for d in range(n):
        cell = [c for c in mod.CELLS if c != "zero"][d % (len(mod.CELLS) - 1)]
        base, plant = mod.arrays(cell, d)[:2]
        for t in plant:
            for v in ("p", "pitch", "roll"):
                on, off = span(t)            # the wearer's record; floating time is never planted
                a, b = base[t][v][on:off], plant[t][v][on:off]
                if not np.array_equal(np.isnan(a), np.isnan(b)):
                    bad.append((cell, d, t, v, "missing samples differ"))
                da, db = np.diff(a), np.diff(b)
                if v == "roll":
                    da, db = (np.angle(np.exp(1j * x)) for x in (da, db))
                s = np.nanmax(abs(db)) / np.nanmax(abs(original_step(t, v)))
                worst = max(worst, s)
                if s > 1 + 1e-9:
                    bad.append((cell, d, t, v, f"step ratio {s:.3f}"))
            if np.nanmax(abs(plant[t]["pitch"][on:off])) > np.pi / 2 + 1e-9:
                bad.append((cell, d, t, "pitch"))
            if np.nanmin(plant[t]["p"] - np.minimum(base[t]["p"], 0)) < -1e-9:
                bad.append((cell, d, t, "above surface"))
    print("physical check", n, "records per tag; largest step / record's largest", round(worst, 3), "bad", bad[:8])


def original_step(t, v):
    a, b = span(t)
    d = np.diff(original(t)[v][a:b])
    return np.angle(np.exp(1j * d)) if v == "roll" else d


KEYS = ("stat", "support", "survive", "passed")


def same(mod, n=40):
    """Short run against full run on mixed cells; also seconds per short run."""
    cells, diff, times, rates = list(mod.CELLS), [], [], []
    for d in range(n):
        c = cells[d % len(cells)]
        t0 = time.time()
        a = mod.one(c, 1000 + d)
        times.append(time.time() - t0)
        b = mod.one(c, 1000 + d, full=True)
        rates.append((a["support"], a["survive"], a["passed"]))
        if any(str(a[k]) != str(b[k]) for k in KEYS):
            diff.append((c, d, [a[k] for k in KEYS], [b[k] for k in KEYS]))
    print("short = full on", n - len(diff), "of", n, diff[:5], "| support, survive, passed among them",
          np.sum(rates, axis=0).tolist())
    print("seconds per short run: mean", round(np.mean(times), 3), "median", round(np.median(times), 3),
          "max", round(max(times), 2))
