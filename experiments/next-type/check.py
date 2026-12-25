"""A second count of plan.md without code from score.py. Needs pandas, NumPy and SciPy.
Usage: python3 -I experiments/next-type/check.py retag.csv S06_DIR"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.optimize
from scipy.special import log_softmax

if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    sys.exit("unexpected input file")
t = pd.read_csv(sys.argv[1], low_memory=False)
t = t[(t.nClicks >= 3) & ~((t.Tag == "sw106a") & (t.TsTo >= 30625))].reset_index(drop=True)
gaps = [r[:min(int(n), 41) - 1] for r, n in zip(t[[f"ICI{i}" for i in range(1, 41)]].fillna(0).values.tolist(), t.nClicks)]
t = t.assign(gaps=gaps, end=t.TsTo + [sum(g) for g in gaps])[[min(g) > 0 for g in gaps]]
listed = {line.split()[1].split("/")[-1]: line.split()[0] for line in open(pathlib.Path(__file__).parents[1] / "memory-or-dive/S06.sha256")}
parts = []
for f in sorted(pathlib.Path(sys.argv[2]).glob("*.mat")):
    if hashlib.sha256(f.read_bytes()).hexdigest() != listed[f.name]:
        sys.exit("unexpected depth file")
    m = scipy.io.loadmat(f)
    p, tilt, fs = m["p"].ravel(), np.degrees(m["pitch"].ravel()), m["fs"].item()
    one = t[t.Tag.str[2:].str.lstrip("0") == f.name.split("_")[1].split("prh")[0].lstrip("0")]
    where = []
    for at in one.TsTo:
        now, ago = int(at * fs), int(at * fs) - int(10 * fs)
        if ago < 0 or now >= len(p):
            where.append("")
            continue
        sink, nose = p[now] - p[ago], np.nanmedian(tilt[ago:now + 1])
        where.append("D" if sink > 5 and nose < -45 else "U" if sink < -5 and nose > 45 else "S" if p[now] < 30 else "B")
    parts.append(one.assign(where=where))
t = pd.concat(parts)
t = t[t["where"] != ""].assign(day=t.Tag.str[:-1])
size = t.groupby("Tag").size()
chosen = [size[size.index.str[:-1] == d].idxmax() for d in sorted(t.day.unique())]
t = t[t.Tag.isin(chosen)].sort_values(["day", "TsTo", "Whale"]).reset_index(drop=True)
drop, kept = [], []
for i, r in enumerate(t.itertuples()):
    twin = any(j.day == r.day and r.TsTo - j.TsTo < .5 and len(j.gaps) == len(r.gaps) and np.abs(np.subtract(j.gaps, r.gaps)).max() < .002 for j in kept[-4:])
    drop.append(twin)
    if not twin:
        kept.append(r)
t = t[~np.array(drop)].reset_index(drop=True)
n = t.guy_coda_type.value_counts()
kind = t.guy_coda_type.where(t.guy_coda_type.map(n) >= 30, "rare")
levels = sorted(kind.unique())
t["y"] = [levels.index(k) for k in kind]
K, S = len(levels), "BDSU"
rows = []
for _, g in t.groupby(["day", "REC"]):
    g = g.sort_values(["TsTo", "Whale"], kind="stable")
    for i in range(1, len(g)):
        c, before = g.iloc[i], g.iloc[:i]
        own, other = before[before.Whale == c.Whale], before[(before.Whale != c.Whale) & (before.end <= c.TsTo)]
        if own.empty or other.empty or c.TsTo - other.loc[other.end.idxmax(), "TsTo"] > 30:
            continue
        x = []
        for v in (own, other):
            w = np.exp((v.TsTo - c.TsTo) / 60)
            x += [np.eye(K)[int(v.loc[v.end.idxmax(), "y"])], np.bincount(v.y, w / w.sum(), K)]
        rows.append((c.day, S.index(c["where"]), int(c.y), x))
day, st, y = (np.array([r[i] for r in rows]) for i in range(3))
X = np.array([r[3] for r in rows])                       # target, cue, type
common = pd.Series(day).map(pd.Series(day).value_counts()) >= 15
day, st, y, X = day[common], st[common], y[common], X[common]
bits = {}
for name, cues, staged in (("own", 2, 0), ("own+stage", 2, 1), ("own+other", 4, 0), ("all", 4, 1)):
    # One long design per type: constants, cues, stage by type
    Z = np.concatenate([np.broadcast_to(np.eye(K), (len(y), K, K)), X[:, :cues].transpose(0, 2, 1)] + ([np.eye(4 * K)[(st[:, None] * K + np.arange(K))]] if staged else []), 2)
    pen = np.r_[np.full(K, .1), np.full(cues, .01), np.full(4 * K * staged, 2.)]
    for d in np.unique(day):
        tr = day != d
        per = pd.Series(day).value_counts()
        w = np.sqrt((len(y) / len(per)) / per[day[tr]].values)

        def f(b):
            lp = log_softmax(Z[tr] @ b, axis=1)
            miss = np.exp(lp) - np.eye(K)[y[tr]]
            return -(w * lp[np.arange(tr.sum()), y[tr]]).sum() + (pen * b * b).sum() / 2, np.tensordot(w[:, None] * miss, Z[tr], ((0, 1), (0, 1))) + pen * b
        b = scipy.optimize.minimize(f, np.zeros(Z.shape[2]), jac=True, method="BFGS", options=dict(gtol=1e-3)).x
        lp = log_softmax(Z[~tr] @ b, axis=1)
        bits.setdefault(name, []).append(-lp[np.arange((~tr).sum()), y[~tr]].mean() / np.log(2))
b = {k: np.array(v) for k, v in bits.items()}
print(f"{len(y)} targets on {len(np.unique(day))} days, {K} types; bits " + ", ".join(f"{k} {v.mean():.4f}" for k, v in b.items()))
x = b["own+stage"] - b["all"]
pick = np.random.default_rng(8).integers(len(x), size=(10000, len(x)))
print(f"other whale, stage known {x.mean():+.4f} ({np.quantile(x[pick].mean(1), .025):+.3f} to {np.quantile(x[pick].mean(1), .975):+.3f}); stage beyond own calls {(b['own'] - b['own+stage']).mean():+.4f}; other whale, stage not known {(b['own'] - b['own+other']).mean():+.4f}")
