"""Made after the score: four ways to break it. Reads the tables again with pandas, none of screen.py or own.py.

    python3 after.py PEAKS.csv.gz  # requires NumPy and pandas >= 2.2
"""
import glob
import hashlib
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PINNED = "4e36137fca4b698637db1eeb54fa2427499036663cdb5123cb511bef5c3b499b"


def check_peaks(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    if digest.hexdigest() != PINNED:
        raise SystemExit("not the pinned peaks.csv.gz, see plan.md")


W = Path(__file__).resolve().parent.parent / "whale-minutes"
key = ["recorder", "recording", "whale"]
text = {"recorder": str, "recording": str}
with open(sys.argv[1], "rb") as stream:
    check_peaks(stream)
days = pd.read_csv(W / "days.csv", dtype=str, keep_default_na=False)
P = pd.read_csv(sys.argv[1], dtype=text, keep_default_na=False)
P = P[P.by_2310.astype(str) != ""].set_index(key)
rows = []
for f in sorted(glob.glob(f"{W}/whales/*.csv.gz")):
    n = f.split("/")[-1][:-7]
    if not re.match(r"(BLE|CHB|HAT|JAX|SAV|VAC|WIL201[789])", n):
        continue
    w = pd.read_csv(f, dtype={"recording": str}).merge(pd.read_csv(W / "recordings" / f"{n}.csv.gz", dtype={"recording": str})[["recording", "fit"]])
    w = w[~w.recording.str[:8].isin(days[(days.recorder == n) & (days.kind == "other")].day)]
    w = w[(w.fit >= 70) & (w.uneven >= 0.5) & (w.uneven < 10) & (w.steady >= 60) & w.interval.notna()].assign(recorder=n)
    w["t"] = (pd.to_datetime(w.recording, format="%Y%m%dT%H%M%SZ") - pd.Timestamp("2017-01-01")).dt.total_seconds() / 3600
    y, t = np.log(w.interval.values), w.t.values
    w["z"] = [v - y[abs(t - s) < 180].mean() for v, s in zip(y, t)]
    w["spacing"] = [float(P.by_2310[k]) if k in P.index else np.nan for k in zip(w.recorder, w.recording, w.whale)]
    w["peaks"] = [np.array([x.split("/")[:2] for x in P.peaks[k].split()], float) if k in P.index else None for k in zip(w.recorder, w.recording, w.whale)]
    rows.append(w[["recorder", "t", "z", "spacing", "peaks"]])


def trace(a, b):
    """track a shows a trace of the spacing of track b"""
    p = a.peaks[(a.peaks[:, 0] > 4) & (a.peaks[:, 0] < 9.3)]
    mine = p[np.argmin(abs(p[:, 0] - a.spacing)), 1]
    return any(abs(x - b.spacing) < 0.12 and h >= max(4, 0.15 * mine) for x, h in p)


def targets(shift=0.0, lag=None):
    """lag (hours, from, to): take "own" from tracks that long before; the tables do not say which whale made them"""
    """shift moves the spacing that "own" is looked for at; neither spacing says which whale called"""
    out = []
    for w in rows:
        have = list(w[w.spacing.notna()].itertuples())
        for a in have:
            early = [b for b in have if 0.2 + 1e-9 < a.t - b.t < 1.5 - 1e-9]
            pool = early if lag is None else [b for b in have if lag[0] < a.t - b.t <= lag[1]]
            own = [b.z for b in pool if round(abs(b.spacing - a.spacing - shift), 6) < 0.1]
            other = [b.z for b in early if round(abs(b.spacing - a.spacing), 6) > 0.3 and round(abs(b.spacing - a.spacing - shift), 6) >= 0.1
                     and not trace(a, b) and not trace(b, a)]
            if own and other:
                out.append((f"{a.recorder} {int(a.t // 168)}", a.z, np.mean(own), np.mean(other)))
    return pd.DataFrame(out, columns=["week", "y", "own", "other"])


def fit(T):
    return np.linalg.lstsq(T[["own", "other"]].values, T.y.values, rcond=None)[0]


T = targets()
own, other = fit(T)
print(f"second reading: {len(T)} targets, {T.week.nunique()} recorder-weeks, own {own:+.2f}, other {other:+.2f}, own less other {own - other:+.2f}")
left = np.array([fit(T[T.week != w]) for w in T.week.unique()])
print(f"each recorder-week left out: own less other {np.ptp(left[:, 0] - left[:, 1]) and (left[:, 0] - left[:, 1]).min():+.2f} to {(left[:, 0] - left[:, 1]).max():+.2f}, other {left[:, 1].min():+.2f} to {left[:, 1].max():+.2f}")
big = T.week.value_counts()
print(f"largest recorder-week: {big.index[0]}, {big.iloc[0]} targets; without it own {fit(T[T.week != big.index[0]])[0]:+.2f}, other {fit(T[T.week != big.index[0]])[1]:+.2f}")
print("own looked for at a moved spacing (who called is not measured):")
for s in (-1.2, -0.8, -0.4, 0.4, 0.8, 1.2):
    D = targets(s)
    a, b = fit(D)
    print(f"  moved by {s:+.1f} ms: {len(D)} targets, \"own\" {a:+.2f}, other {b:+.2f}")
print("own looked for at the same spacing in earlier tracks (who called is not measured):")
for lag in ((24, 72), (72, 168), (168, 720), (720, 8760)):
    D = targets(lag=lag)
    v = D.groupby("week").apply(lambda g: pd.Series({"aa": (g.own * g.own).sum(), "ab": (g.own * g.other).sum(), "bb": (g.other * g.other).sum(), "ay": (g.own * g.y).sum(), "by": (g.other * g.y).sum()}), include_groups=False).values
    i = np.random.default_rng(0).integers(len(v), size=(4000, len(v)))
    aa, ab, bb, ay, by = v[i].sum(1).T
    det = aa * bb - ab * ab
    x, z = (bb * ay - ab * by) / det, (aa * by - ab * ay) / det
    a, b = fit(D)
    q = lambda u: " to ".join(f"{p:+.2f}" for p in np.percentile(u, [2.5, 97.5]))
    print(f"  {lag[0]} to {lag[1]} hours: {len(D)} targets, {D.week.nunique()} recorder-weeks, \"own\" {a:+.2f} ({q(x)}), other {b:+.2f} ({q(z)})")
print("recent own and 1 to 30 days old, in one fit on the same targets (asked by @Beefeater84 in review):")
for need_other in (False, True):
    out = []
    for w in rows:
        have = list(w[w.spacing.notna()].itertuples())
        for a in have:
            recent = [b for b in have if 0.2 + 1e-9 < a.t - b.t < 1.5 - 1e-9]
            own = [b.z for b in recent if round(abs(b.spacing - a.spacing), 6) < 0.1]
            old = [b.z for b in have if 24 < a.t - b.t <= 720 and round(abs(b.spacing - a.spacing), 6) < 0.1]
            other = [b.z for b in recent if round(abs(b.spacing - a.spacing), 6) > 0.3 and not trace(a, b) and not trace(b, a)]
            if own and old and (other or not need_other):
                out.append((f"{a.recorder} {int(a.t // 168)}", a.z, np.mean(own), np.mean(old)))
    D = pd.DataFrame(out, columns=["week", "y", "own", "other"])  # "other" holds the old tracks here, so that fit() can be used
    v = np.array([[(g.own * g.own).sum(), (g.own * g.other).sum(), (g.other * g.other).sum(), (g.own * g.y).sum(), (g.other * g.y).sum()] for _, g in D.groupby("week")])
    aa, ab, bb, ay, by = v[np.random.default_rng(0).integers(len(v), size=(4000, len(v)))].sum(1).T
    det = aa * bb - ab * ab
    x, z = (bb * ay - ab * by) / det, (aa * by - ab * ay) / det
    a, b = fit(D)
    q = lambda u: " to ".join(f"{p:+.2f}" for p in np.percentile(u, [2.5, 97.5]))
    print(f"  {'with an other too' if need_other else 'all with both'}: {len(D)} targets, {D.week.nunique()} recorder-weeks, recent {a:+.2f} ({q(x)}), old {b:+.2f} ({q(z)})")
