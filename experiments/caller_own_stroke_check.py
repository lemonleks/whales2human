"""Independent recount for caller-own-stroke (no code shared with the scorer).

Rebuilds every point from the raw S19A table and prh files, refits rival and
C1 models on the development dates, scores the held dates and recomputes the
equal-date gain and the HELD/NOT HELD part of the verdict that does not need
the rotation null.

    python3 -I experiments/caller_own_stroke_check.py RETAG.csv S06_DIR
"""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

DEV = "sw106a sw106b sw114a sw114b sw119a sw119b sw061b sw078a sw078b sw078c sw085a sw090a sw090b".split()
HELD = "sw091a sw091b sw097a sw100a sw100b sw103a sw115b sw133a sw133b sw134a".split()
DATE = dict(zip(DEV + HELD, ["0416"] * 2 + ["0424"] * 2 + ["0429"] * 2 + ["0302", "0319", "0319", "0319",
                                                                         "0326", "0331", "0331"]
                + ["0401", "0401", "0407", "0410", "0410", "1604", "1624", "1612", "1612", "1613"]))
CUTS = {"sw078a": 35600, "sw106a": 30655, "sw106b": 32175, "sw119a": 33470, "sw119b": 31620}


def codas(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest().startswith("17b37605e56a21fb")
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            f = r["Focal"]
            own = f not in ("", "NaN", "nan") and float(f) == 1.0
            other = f not in ("", "NaN", "nan") and float(f) == 0.0
            out.setdefault(r["Tag"], []).append((float(r["TsTo"]), own, other))
    return {k: sorted(v) for k, v in out.items()}


def prh(d, tag):
    f = [x for x in Path(d).glob(f"sw1?_{tag[2:]}prh*.mat")]
    assert len(f) == 1, tag
    m = loadmat(f[0], squeeze_me=True)
    fs = float(m["fs"])
    p = np.array(m["p"], float)
    pi = np.rad2deg(np.array(m["pitch"], float))
    ro, he = np.array(m["roll"], float), np.array(m["head"], float)
    if tag in CUTS:
        k = int(fs * (CUTS[tag] - 30))
        p, pi, ro, he = p[:k], pi[:k], ro[:k], he[:k]
    p[0] = p[1]
    dep = np.empty_like(p)
    dep[2:] = median_filter(p, 5, mode="nearest")[:-2]
    dep[:2] = median_filter(p, 5, mode="nearest")[-2:]
    dep[:4] = np.nan
    w = int(60 * fs)
    j = int(np.argmax(np.nan_to_num(dep[w:] - dep[:-w], nan=-1e9)))
    if np.nanmean(pi[j:j + w]) >= 0:
        pi = -pi
    return fs, dep, pi, ro, he


def idx(fs, a, b):
    return np.arange(int(np.floor(fs * a)) + 1, int(np.floor(fs * b)) + 1)


def rms_log(x):
    k = np.arange(len(x))
    c = np.polyfit(k, x, 1)
    return np.log(0.5 + np.sqrt(np.mean((x - np.polyval(c, k)) ** 2)))


def circ(a):
    return np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean()))


def dang(a, b):
    return abs((b - a + 180) % 360 - 180)


def points(tag, cs, rec):
    fs, dep, pi, ro, he = rec
    t_all = np.array([c[0] for c in cs])
    t_own = np.array([c[0] for c in cs if c[1]])
    t_oth = np.array([c[0] for c in cs if c[2]])
    starts, ends = [t_all[0]], []
    for x, y in zip(t_all[:-1], t_all[1:]):
        if y - x > 60:
            ends.append(x)
            starts.append(y)
    ends.append(t_all[-1])
    grid = set()
    for s, e in zip(starts, ends):
        g = (np.floor(s / 5) + 1) * 5
        while g <= e + 60:
            grid.add(g)
            g += 5
    rows = []
    for t in sorted(grid):
        if not ((t_all > t - 60) & (t_all <= t)).any():
            continue
        ii = idx(fs, t - 21, t + 15)
        if ii[0] < 4 or ii[-1] >= len(dep):
            continue
        if not all(np.isfinite(v[ii]).all() for v in (dep, pi, ro, he)):
            continue
        bs = max(s for s in starts if s < t)
        h = [circ(he[idx(fs, u - 1, u)]) for u in (t - 20, t - 10, t)]
        r10 = ro[idx(fs, t - 10, t)]
        R = np.hypot(np.sin(r10).mean(), np.cos(r10).mean())
        i0, i5 = int(np.floor(fs * t)), int(np.floor(fs * (t - 5)))
        x = [dang(h[1], h[2]), dang(h[0], h[1]), dep[i0], (dep[i0] - dep[i5]) / 5,
             pi[idx(fs, t - 2, t)].mean(), abs(circ(ro[idx(fs, t - 2, t)])),
             np.degrees(np.sqrt(max(0.0, -2 * np.log(max(R, 1e-12))))),
             ((t_all > t - 60) & (t_all <= t)).sum(), ((t_own > t - 60) & (t_own <= t - 5)).sum(),
             np.log1p(t - bs), rms_log(pi[idx(fs, t - 10, t)]), rms_log(pi[idx(fs, t - 20, t - 10)])]
        cue = float(((t_own > t - 5) & (t_own <= t)).any())
        y = rms_log(pi[idx(fs, t + 2, t + 12)])
        rows.append((DATE[tag], x, cue, y))
    return rows


def ridge(X, y):
    m, s = X.mean(0), X.std(0)
    s[s == 0] = 1
    Z = np.hstack([np.ones((len(X), 1)), (X - m) / s])
    P = np.diag([0.0] + [1e-3] * X.shape[1])
    return lambda Q: np.hstack([np.ones((len(Q), 1)), (Q - m) / s]) @ np.linalg.solve(Z.T @ Z + P, Z.T @ y)


def main():
    cs = codas(sys.argv[1])
    data = {"dev": [], "held": []}
    for split, tags in (("dev", DEV), ("held", HELD)):
        for tag in tags:
            c = cs.get(tag, [])
            if not any(x[1] for x in c):
                print(tag, "no own coda")
                continue
            data[split] += points(tag, c, prh(sys.argv[2], tag))
    for k, v in data.items():
        print(k, "points", len(v), "cue", int(sum(r[2] for r in v)))
    D = data["dev"]
    Xb = np.array([r[1] for r in D])
    Xc = np.column_stack([Xb, [r[2] for r in D]])
    y = np.array([r[3] for r in D])
    fb, fc = ridge(Xb, y), ridge(Xc, y)
    gains = []
    for d in sorted({r[0] for r in data["held"]}):
        H = [r for r in data["held"] if r[0] == d]
        hb = np.array([r[1] for r in H])
        hc = np.column_stack([hb, [r[2] for r in H]])
        yy = np.array([r[3] for r in H])
        ncue = int(sum(r[2] for r in H))
        g = np.mean((fb(hb) - yy) ** 2) - np.mean((fc(hc) - yy) ** 2)
        print(f"{d} n={len(H)} cue={ncue} gain={g:+.5f}")
        if ncue >= 5:
            gains.append(g)
    G = float(np.mean(gains))
    print(f"equal-date gain {G:+.5f}, positive {sum(g > 0 for g in gains)}/{len(gains)}")
    print("verdict without rotation: " + ("NOT HELD (G <= 0)" if G <= 0 else "needs rotation/placebo"))


if __name__ == "__main__":
    main()
