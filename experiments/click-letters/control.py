"""Do quiet moments fill the letters too? Same recordings, same recipe, moments with no click. Needs the recordings.
python control.py AUDIO_DIR      numpy, soundfile. About half a minute on four cores (Mac or Linux).

For each recording and channel: as many random moments as it has clicks in the table, between its first and last click, at least 50 ms from
every listed click, and among the quieter half (steepest sample step within 5 ms) of the moments tried. Background: the one of its clicks."""
import csv, gzip, sys
from multiprocessing import get_context
from pathlib import Path
import numpy as np, soundfile as sf
from letters import HERE, NAMES, measure, nearest, standard

Pool = get_context("fork").Pool

SEA = {"S04": "Dominica", "S62R": "Dominica", "S07": "Dominica", "S08": "Hawaii", "SanctSound": "Hawaii", "SADEON": "US Atlantic"}
base = {p.stem.lower(): p for p in Path(sys.argv[1]).rglob("*") if p.suffix.lower() in (".wav", ".flac")}
R = list(csv.DictReader(gzip.open(HERE / "clicks.csv.gz", "rt")))
files = {}
for r in R: files.setdefault((r["source"], r["recording"], int(r["channel"])), []).append(r)


def one(job):
    """Letters of quiet moments of one file and channel; -1 where nothing rises above the background, so there is no shape."""
    n, ((s, f, ch), g) = job; rng = np.random.default_rng(n)
    if Path(f).stem.lower() not in base: return []
    x, sr = sf.read(base[Path(f).stem.lower()], always_2d=True, dtype="float32"); x = x[:, ch]; t = np.array([float(r["t"]) for r in g]); d = np.abs(np.diff(x)); h = int(.005 * sr)
    if t.max() - t.min() < 1: return []
    c = rng.uniform(t.min(), t.max(), 40 * len(t)); near = np.sort(t); i = np.searchsorted(near, c)
    c = c[np.minimum(np.abs(c - near[np.maximum(i - 1, 0)]), np.abs(near[np.minimum(i, len(near) - 1)] - c)) > .05]
    if not len(c): return []
    step = np.array([d[max(0, int(q * sr) - h):int(q * sr) + h].max() for q in c]); c = c[step <= np.median(step)][:len(t)]
    a, _ = measure(x, sr, c); _, b = measure(x, sr, t); p = np.maximum(a - np.median(b, 0), -1.5).mean(1); flat = p.std(1) < 1e-6; l = np.full(len(c), -1); l[~flat] = nearest(standard(p[~flat])) if (~flat).any() else -1
    return [(s, f, int(k), r["mark"]) for k, r in zip(l, g)]


with Pool(4) as pool: A = [q for v in pool.imap(one, enumerate(files.items()), chunksize=4) for q in v]
Q = [q for q in A if q[2] >= 0]; print(f"{len(A) - len(Q)} of {len(A)} quiet moments have no shape (nothing above the background) and get no letter")
print(f"{len(Q)} quiet moments in {len({q[:2] for q in Q})} recordings; share by letter, %"); print("   " + " " * 12 + "".join(f"{n:>6}" for n in NAMES) + "   smallest, in the clicks")
L = np.array([NAMES.index(r["letter"]) for r in R]); src = np.array([r["source"] for r in R])
for s in ("S04", "S62R", "S07", "S08", "SanctSound", "SADEON"):
    v = np.bincount([q[2] for q in Q if q[0] == s], minlength=5); w = np.bincount(L[src == s], minlength=5)
    print(f"   {s:12s}" + "".join(f"{100 * k / max(v.sum(), 1):6.0f}" for k in v) + f"   {100 * w.min() / w.sum():.0f}   ({v.sum()} moments)")
MK = list("bsml.+"); H = {s: np.zeros(30, int) for s in ("Dominica", "US Atlantic", "Hawaii")}
for s, f, l, m in Q: H[SEA[s]][l * 6 + MK.index(m)] += 1
print("quiet letter with the mark of a real click: symbols used at least five times in all three areas:", (np.array(list(H.values())) >= 5).all(0).sum(), "of 30")
