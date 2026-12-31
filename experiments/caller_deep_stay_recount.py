"""Independent recount of experiments/caller_deep_stay.py (written separately,
does not import caller_dive.py or caller_deep_stay.py). Rebuilds the deep
wearer codas, exclusions, depth, outcome, cue choice and held-out verdict
from the plan text.

    python3 -I experiments/caller_deep_stay_recount.py RETAG.csv S06_DIR S06_SHA256_LIST
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.ndimage import median_filter

DEV = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114b": "2014-04-24",
       "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw061b": "2015-03-02",
       "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
       "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31"}
HELD = {"sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
        "sw100a": "2015-04-10", "sw100b": "2015-04-10", "sw103a": "2016-04-12",
        "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw134a": "2016-05-13"}
CUT = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
       "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}
FEATS = ["depth", "vz", "pitch", "hspeed", "lel", "maxd"]


def h256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read_codas(path):
    assert h256(path) == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    df["line"] = np.arange(len(df)) + 2
    out, ontime = {}, {}
    for tag, g in df.groupby("Tag"):
        on = [x for x in g["TagOnTime"].dropna().astype(str) if ":" in x]
        if on:
            hh, mm, ss = [int(float(v)) for v in on[0].split(":")]
            ontime[tag] = hh * 3600 + mm * 60 + ss
        recs = []
        for _, r in g.iterrows():
            n = int(float(r["nClicks"]))
            ici = np.array([float(r[f"ICI{k}"]) for k in range(1, min(n, 41))])
            f = r["Focal"]
            own = (not pd.isna(f)) and str(f).strip() not in ("", "nan") and float(f) == 1.0
            t = float(r["TsTo"])
            recs.append(dict(line=int(r["line"]), t=t, n=n, ici=ici, own=own,
                             clk=t + np.concatenate([[0.0], np.cumsum(ici)])))
        recs.sort(key=lambda c: (c["t"], c["line"]))
        out[tag] = recs
    return out, ontime


def drop_lines(codas, ontime, dates):
    bad = set()
    for tag, recs in codas.items():          # same-tag shared click within 1 ms
        if tag not in dates:
            continue
        for c in recs:
            if not c["own"]:
                continue
            for o in recs:
                if o is not c and abs(o["t"] - c["t"]) <= 30 and \
                        np.abs(np.subtract.outer(c["clk"], o["clk"])).min() <= 0.001:
                    bad.add(c["line"])
                    break
    tags = sorted(dates)
    for i, x in enumerate(tags):             # cross-tag double credit
        for y in tags[i + 1:]:
            if dates[x] != dates[y]:
                continue
            off = ontime[y] - ontime[x]
            for a in codas[x]:
                for b in codas[y]:
                    if a["own"] and b["own"] and a["n"] == b["n"] and \
                            abs(b["t"] + off - a["t"]) <= 300 and \
                            np.all(np.abs(a["ici"][:4] - b["ici"][:4]) <= 0.003):
                        bad.update((a["line"], b["line"]))
    return bad


def depth_track(s06, tag, sums):
    yr = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16, "134": 16}.get(tag[2:5], 15)
    (f,) = list(Path(s06).glob(f"sw{yr}_{tag[2:]}prh*.mat"))
    assert sums[f.name] == h256(f), f.name
    m = loadmat(f, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(m["fs"])
    p = np.array(m["p"], float)
    p[p > 2500] = np.nan
    if tag in CUT:
        p = p[:round(fs * (CUT[tag] - 30))]
    p[0] = p[1]
    ok = np.isfinite(p)
    k = 2 * round(0.25 * fs) + 1
    d = np.roll(median_filter(np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok]), k, mode="nearest"), k // 2)
    d[:k - 1] = np.nan
    d[~ok] = np.nan
    end = len(d)
    if tag not in CUT:
        deep = np.flatnonzero(np.where(np.isfinite(d), d, 0) > 10)
        end = min(end, deep[-1] + round(60 * fs) + 1) if deep.size else 0
    near = np.where(np.isfinite(d[:end]), d[:end], 99) <= 10
    L = round(5 * fs)
    run = np.convolve(near, np.ones(L), "valid")
    visits = np.flatnonzero(run == L)
    return fs, d, np.array(m["pitch"], float), end, near, visits


def rows_for(tag, recs, trk, bad):
    fs, d, pit, end, near, visits = trk
    rows = []
    for c in recs:
        if not c["own"] or c["n"] < 5 or c["line"] in bad:
            continue
        i0 = round(c["t"] * fs)
        if i0 >= end or not np.isfinite(d[i0]) or d[i0] <= 100:
            continue
        a, b = round((c["t"] - 6) * fs), round((c["t"] - 1) * fs)
        if a < 0 or not np.isfinite(d[a]) or not np.isfinite(d[b]):
            continue
        j = np.searchsorted(visits, i0)
        if j == len(visits):
            continue
        vz = (d[b] - d[a]) / 5
        th = np.nanmean(pit[a:b + 1])
        hs = min(4.0, abs(vz) * abs(np.cos(th)) / max(abs(np.sin(th)), np.sin(np.pi / 9)))
        nb = np.flatnonzero(near[:i0 + 1])
        l0 = nb[-1] if nb.size else 0
        rows.append(dict(tag=tag, exc=(tag, int(j)), depth=d[i0], vz=vz, pitch=th, hspeed=hs,
                         lel=np.log1p((i0 - l0) / fs), maxd=np.nanmax(d[l0:i0 + 1]),
                         fast=float(c["ici"][:4].sum() < 0.5), log_dur=np.log(c["ici"].sum()),
                         nclicks=float(c["n"]), y=np.log((visits[j] - i0) / fs),
                         lo=(visits[j - 1] / fs if j else 0.0), hi=visits[j] / fs))
    return rows


def ridge(df, cols):
    w = 1.0 / df.groupby("exc")["y"].transform("size").to_numpy()
    X = df[cols].to_numpy(float)
    mu = (w[:, None] * X).sum(0) / w.sum()
    sd = np.sqrt((w[:, None] * (X - mu) ** 2).sum(0) / w.sum())
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    P = np.diag([0.0] + [1.0] * len(cols))
    beta = np.linalg.solve(Z.T @ (Z * w[:, None]) + P, Z.T @ (w * df["y"].to_numpy()))
    return lambda q: np.column_stack([np.ones(len(q)), (q[cols].to_numpy(float) - mu) / sd]) @ beta


def exc_gain(df, r, f):
    t = df.assign(g=(df["y"] - r(df)) ** 2 - (df["y"] - f(df)) ** 2)
    return t.groupby("exc")["g"].mean()


def main():
    retag, s06, lst = sys.argv[1:4]
    sums = {Path(l.split()[1]).name: l.split()[0] for l in
            Path(lst).read_text().splitlines() + Path(__file__).with_name("inputs.sha256").read_text().splitlines()
            if len(l.split()) == 2}
    codas, ontime = read_codas(retag)
    dates = {**DEV, **HELD}
    bad = drop_lines(codas, ontime, dates)
    rows = []
    for tag in dates:
        rows += rows_for(tag, codas.get(tag, []), depth_track(s06, tag, sums), bad)
    df = pd.DataFrame(rows)
    df["date"] = df["tag"].map(dates)
    dev, held = df[df.tag.isin(DEV)], df[df.tag.isin(HELD)]
    print(f"dev {len(dev)} codas {dev.exc.nunique()} excursions; held {len(held)} codas {held.exc.nunique()} excursions")
    best, bestm = None, -np.inf
    for cue in ["fast", "log_dur", "nclicks"]:
        gs = []
        for d in sorted(dev.date.unique()):
            tr, te = dev[dev.date != d], dev[dev.date == d]
            gs.append(exc_gain(te, ridge(tr, FEATS), ridge(tr, FEATS + [cue])).mean())
        print(f"dev LODO {cue}: mean {np.mean(gs):+.5f} positive {sum(g > 0 for g in gs)}/{len(gs)}")
        if np.mean(gs) > bestm:
            best, bestm = cue, np.mean(gs)
    g = exc_gain(held, ridge(dev, FEATS), ridge(dev, FEATS + [best]))
    print(f"cue {best}; held gain {g.mean():+.5f} over {len(g)} excursions")
    dd = {k: dates[k[0]] for k in g.index}
    per = g.groupby(pd.Series(dd)).mean()
    print("per date: " + ", ".join(f"{k} {v:+.5f}" for k, v in per.items()))
    # clusters: same-date excursions on different tags overlapping on the TagOnTime clock
    sp = held.groupby("exc").agg(lo=("lo", "first"), hi=("hi", "first"), tag=("tag", "first"))
    keys = list(sp.index)
    lab = {k: i for i, k in enumerate(keys)}
    for a in keys:
        for b in keys:
            ta, tb = sp.loc[[a]].iloc[0], sp.loc[[b]].iloc[0]
            if ta.tag != tb.tag and dates[ta.tag] == dates[tb.tag]:
                oa, ob = ontime.get(ta.tag, 0), ontime.get(tb.tag, 0)
                if oa + ta.lo < ob + tb.hi and ob + tb.lo < oa + ta.hi:
                    old, new = lab[a], lab[b]
                    lab = {k: (new if v == old else v) for k, v in lab.items()}
    cl = [g[[k for k in keys if lab[k] == c]].to_list() for c in sorted(set(lab.values()))]
    rng = np.random.default_rng(0)
    reps = [np.mean([v for i in rng.integers(0, len(cl), len(cl)) for v in cl[i]]) for _ in range(2000)]
    lo = np.percentile(reps, 2.5)
    npos = int((per > 0).sum())
    ok = g.mean() > 0 and lo > 0 and npos > len(per) / 2 and len(per) >= 3 and len(g) >= 10
    verdict = "FAILED" if g.mean() <= 0 else ("HELD" if ok else "INCONCLUSIVE")
    print(f"clusters {len(cl)}, bootstrap 2.5% {lo:+.5f}, dates positive {npos}/{len(per)} -> {verdict}")


if __name__ == "__main__":
    main()
