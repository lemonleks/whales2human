"""A second count of plan-tempo.md without code from setting.py or tempo.py. Needs pandas, NumPy and SciPy.
Usage: python3 -I experiments/setting-dive/tempo_check.py retag.csv S06_DIR"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    sys.exit("unexpected input file")
t = pd.read_csv(sys.argv[1], low_memory=False)
t = t[(t.nClicks >= 3) & ~((t.Tag == "sw106a") & (t.TsTo >= 30625))]


def look(row):
    g = np.array(row[:min(int(row[-1]), 41) - 1])
    if g.min() <= 0:
        return None, 0.
    pace = np.log(g.mean())
    if len(g) >= 10:
        return "many", pace
    if g.max() / g.min() < 1.5:
        return str(len(g)), pace
    return "".join("-" if x * x > g.max() * g.min() else "." for x in g), pace


got = [look(r) for r in t[[f"ICI{i}" for i in range(1, 41)] + ["nClicks"]].fillna(0).values.tolist()]
t = t.assign(form=[g[0] for g in got], pace=[g[1] for g in got]).dropna(subset=["form"])
listed = {line.split()[1].split("/")[-1]: line.split()[0] for line in open(pathlib.Path(__file__).parents[1] / "memory-or-dive/S06.sha256")}
days = {"all kinds": {}, "1+1+3 only": {}}
for f in sorted(pathlib.Path(sys.argv[2]).glob("*.mat")):
    if hashlib.sha256(f.read_bytes()).hexdigest() != listed[f.name]:
        sys.exit("unexpected depth file")
    m = scipy.io.loadmat(f)
    p, tilt, fs = m["p"].ravel(), np.degrees(m["pitch"].ravel()), m["fs"].item()
    mine = t[t.Tag.str[2:].str.lstrip("0") == f.name.split("_")[1].split("prh")[0].lstrip("0")]
    where = []
    for at in mine.TsTo:
        now, ago = int(at * fs), int(at * fs) - int(10 * fs)
        if ago < 0 or now >= len(p):
            where.append(None)
            continue
        sink, nose = p[now] - p[ago], np.nanmedian(tilt[ago:now + 1])
        where.append("D" if sink > 5 and nose < -45 else "U" if sink < -5 and nose > 45 else "S" if p[now] < 30 else "B")
    mine = mine.assign(where=where).dropna(subset=["where"])
    for name, part in (("all kinds", mine), ("1+1+3 only", mine[mine.form == "--.."])):
        total, count = np.zeros(3), np.zeros(3)
        for _, g in part.groupby("form"):
            for a in g[["TsTo", "REC", "Whale", "where", "pace"]].itertuples(index=False):
                later = g[g.TsTo > a.TsTo]
                wait, same, far = later.TsTo - a.TsTo, later.REC == a.REC, abs(later.pace - a.pace)
                for k, pick in enumerate((same & (wait > 15) & (later.Whale != a.Whale), ~same & (wait > 300) & (later["where"] == a.where), ~same & (wait > 300) & (later["where"] != a.where))):
                    total[k] += far[pick].sum()
                    count[k] += pick.sum()
        if len(part):
            days[name].setdefault(part.Tag.iloc[0][:-1], []).append([s / n if n >= 20 else None for s, n in zip(total, count)])
for name, d in days.items():
    rows = []
    for _, v in sorted(d.items()):
        col = [[x[k] for x in v if x[k] is not None] for k in range(3)]
        if all(col):
            rows.append([sum(c) / len(c) for c in col])
    e, s, o = (sum(r[k] for r in rows) / len(rows) for k in range(3))
    print(f"{name}, {len(rows)} days: {e:.4f} {s:.4f} {o:.4f}, share {(o - s) / (o - e):+.3f}")
