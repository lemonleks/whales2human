"""Does the same click keep its letter (1) on two hydrophones, (2) with water noise added? Old recipe against new. Needs the recordings.
python microphones.py AUDIO_DIR      Needs numpy and soundfile. Uses the S08 and SADEON files and loud S07 and S04 clicks named in clicks.csv.gz.

Old recipe: each click minus its own background, limited to -1.5..11 (48 dB), scaled to 0..255 by its 99.2 percentile, whole numbers.
Both recipes get their own five centres from the same clicks. Pairs: channels 3 and 5 (S08), 0 and 2 (SADEON); on each channel the
click is put at the steepest sample within 4 ms. Noise: calm tenths of a second from the first S08 file, 30 or 20 dB below the click."""
import csv, gzip, sys
from pathlib import Path
import numpy as np, soundfile as sf
from letters import HERE, BEFORE, STEPS, power, standard, vector
from check_tools import centres

base = {p.stem.lower(): p for p in Path(sys.argv[1]).rglob("*") if p.suffix.lower() in (".wav", ".flac")}
R = [r for r in csv.DictReader(gzip.open(HERE / "clicks.csv.gz", "rt")) if Path(r["recording"]).stem.lower() in base]
def full(x, sr, t): t = np.asarray(t); return power(x, sr, t[:, None] + STEPS), np.median(power(x, sr, t[:, None] + BEFORE), 1)
def old(a, b):
    q = np.clip(a - b[:, None], -1.5, 11); m = np.maximum(np.percentile(q, 99.2, axis=(1, 2)), 2.5)[:, None, None]
    return standard(np.floor(np.clip((q + 1) / (m + 1) * 255, 0, 255))[:, 4:11, :23].mean(1), 5)
def new(a, b): return standard(np.maximum(a[:, 4:11, :23] - np.median(b, 0)[:23], -1.5).mean(1))
def peak(x, sr, t):
    r = int(.004 * sr); o = []
    for q in t: lo = max(0, int(q * sr) - r); o.append((lo + np.abs(np.diff(x[lo:lo + 2 * r])).argmax()) / sr)
    return np.array(o)
def agree(a, b): o = (a == b).mean(); e = sum((a == k).mean() * (b == k).mean() for k in range(5)); return f"{o:.2f} (beyond chance {(o - e) / (1 - e):.2f})"
F = {}
for r in R: F.setdefault((r["source"], r["recording"], int(r["channel"])), []).append(float(r["t"]))
fit = {"old": [], "new": []}; pairs = {}; loud = []; noise = None
for (s, f, ch), t in sorted(F.items()):
    x, sr = sf.read(base[Path(f).stem.lower()], always_2d=True, dtype="float32"); a, b = full(x[:, ch], sr, t)
    if s != "SanctSound": fit["old"].append((s, old(a, b))); fit["new"].append((s, new(a, b)))
    if s in ("S08", "SADEON") and x.shape[1] >= 3 and (s, f) not in pairs:
        t2 = [q for (s2, f2, _), v in F.items() if (s2, f2) == (s, f) for q in v][:150]
        pairs[s, f] = [(lambda m: (old(*m), new(*m)))(full(x[:, c], sr, peak(x[:, c], sr, t2))) for c in ((3, 5) if s == "S08" else (0, 2))]
    if s == "S08" and noise is None:
        n = int(.1 * sr); w = x[:len(x) // n * n, 3].reshape(-1, n); w = w - w.mean(1, keepdims=True); noise = w[np.argsort(np.abs(np.diff(w, axis=1)).max(1))[:len(w) // 3]].ravel()
    if s in ("S07", "S04"):
        k = np.flatnonzero((a[:, 6:8, :23].max((1, 2)) - np.median(b[:, :23], 1)) * 4.34 > 60)[:12]
        if len(k): loud.append((x[:, ch], sr, np.array(t)[k]))
M = {}
for n in fit:
    rng = np.random.default_rng(0); p = []
    for s in ("S04", "S07", "S08", "S62R", "SADEON"): z = np.concatenate([v for q, v in fit[n] if q == s] or [np.zeros((0, 23))]); p.append(z[rng.permutation(len(z))[:2000]])
    M[n] = centres(vector(np.concatenate(p)), 5, rng)
give = lambda n, z: ((vector(z)[:, None] - M[n][None]) ** 2).sum(2).argmin(1)
print("same click on two hydrophones")
for s in ("SADEON", "S08"):
    q = [v for (s2, _), v in pairs.items() if s2 == s]
    for i, n in enumerate(("old", "new")): print(f"  {s:7s}{n}: {agree(np.concatenate([give(n, v[0][i]) for v in q]), np.concatenate([give(n, v[1][i]) for v in q]))}, {sum(len(v[0][i]) for v in q)} clicks, {len(q)} files")
print("loud clicks with water noise added")
for dB in (30, 20):
    rng = np.random.default_rng(0); o = {"old": [[], []], "new": [[], []]}
    for x, sr, t in loud[:250]:
        A, B = [], []
        for q in t:
            i = int(q * sr); h, l = int(.03 * sr), int(.02 * sr)
            if i < h or i + l > len(x): continue
            w = x[i - h:i + l]; j = rng.integers(0, len(noise) - len(w) - 1); v = noise[j:j + len(w)]; rms = np.sqrt(np.mean(w[h - int(.001 * sr):h + int(.002 * sr)] ** 2))
            A.append(full(w, sr, [h / sr])); B.append(full(w + v / np.sqrt(np.mean(v ** 2)) * rms * 10 ** (-dB / 20), sr, [h / sr]))
        if A:
            for n, g in (("old", old), ("new", new)):
                for k, T in enumerate((A, B)): o[n][k].append(give(n, g(np.concatenate([u[0] for u in T]), np.concatenate([u[1] for u in T]))))
    for n in o: a, b = map(np.concatenate, o[n]); print(f"  {dB} dB below, {n}: {agree(a, b)}, {len(a)} clicks")
