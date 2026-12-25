"""A second count of plan.md without code from setting.py. Needs pandas, NumPy and SciPy.
Usage: python3 -I experiments/setting-dive/check.py retag.csv S06_DIR"""
import hashlib
import pathlib
import random
import sys

import numpy as np
import pandas as pd
import scipy.io

if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    sys.exit("unexpected input file")
t = pd.read_csv(sys.argv[1], low_memory=False)
t = t[(t.nClicks >= 3) & ~((t.Tag == "sw106a") & (t.TsTo >= 30625))]


def form(row):
    g = row[:min(int(row[-1]), 41) - 1]
    if min(g) <= 0:
        return None
    if len(g) >= 10:
        return "many"
    if max(g) / min(g) < 1.5:
        return str(len(g))
    middle = np.log([max(g), min(g)]).mean()
    return "".join("-" if np.log(x) > middle else "." for x in g)


t = t.assign(form=[form(r) for r in t[[f"ICI{i}" for i in range(1, 41)] + ["nClicks"]].fillna(0).values.tolist()]).dropna(subset=["form"])
listed = {line.split()[1].split("/")[-1]: line.split()[0] for line in open(pathlib.Path(__file__).parents[1] / "memory-or-dive/S06.sha256")}
days = {}
for f in sorted(pathlib.Path(sys.argv[2]).glob("*.mat")):
    if hashlib.sha256(f.read_bytes()).hexdigest() != listed[f.name]:
        sys.exit("unexpected depth file")
    m = scipy.io.loadmat(f)
    p, tilt, fs = m["p"].ravel(), np.degrees(m["pitch"].ravel()), m["fs"].item()
    mine = t[t.Tag.str[2:].str.lstrip("0") == f.name.split("_")[1].split("prh")[0].lstrip("0")]
    if mine.empty:
        continue
    where = []
    for at in mine.TsTo:
        now, ago = int(at * fs), int(at * fs) - int(10 * fs)
        if ago < 0 or now >= len(p):
            where.append(None)
            continue
        sink, nose = p[now] - p[ago], np.nanmedian(tilt[ago:now + 1])
        where.append("D" if sink > 5 and nose < -45 else "U" if sink < -5 and nose > 45 else "S" if p[now] < 30 else "B")
    mine = mine.assign(where=where).dropna(subset=["where"])
    hit, all_ = np.zeros(3), np.zeros(3)
    for a in mine[["TsTo", "REC", "Whale", "where", "form"]].itertuples(index=False):
        later = mine[mine.TsTo > a.TsTo]
        wait, same, eq = later.TsTo - a.TsTo, later.REC == a.REC, later.form == a.form
        for k, pick in enumerate((same & (wait > 15) & (later.Whale != a.Whale), ~same & (wait > 300) & (later["where"] == a.where), ~same & (wait > 300) & (later["where"] != a.where))):
            hit[k] += (eq & pick).sum()
            all_[k] += pick.sum()
    days.setdefault(mine.Tag.iloc[0][:-1], []).append([h / n if n >= 20 else None for h, n in zip(hit, all_)])
rows = []
for d, v in sorted(days.items()):
    col = [[x[k] for x in v if x[k] is not None] for k in range(3)]
    if all(col):
        rows.append([sum(c) / len(c) for c in col])
mean = lambda r: [sum(x[k] for x in r) / len(r) for k in range(3)]
e, s, o = mean(rows)
rng, half = random.Random(5), []
for _ in range(10000):
    a, b, c = mean([rng.choice(rows) for _ in rows])
    half.append((b - c) - (a - c) / 2)
half.sort()
print(f"{len(rows)} days: {e:.4f} {s:.4f} {o:.4f}, share {(s - o) / (e - o):+.3f}; same stage over another minus half of the episode {(s - o) - (e - o) / 2:+.3f} ({half[250]:+.3f} to {half[9749]:+.3f})")
