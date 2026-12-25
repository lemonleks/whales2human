"""From raw inputs to the three locked comparisons and their sensitivities."""
from collections import defaultdict
import csv
import hashlib
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import match, prepare, runs
from challenge import gulf_shape, offsets
from independent import exact_pressure
from trend import adjacency, conditional, ranks, residual, sphere, tail


def groups(values, units):
    out = defaultdict(list)
    for v, u in zip(values, units, strict=True):
        out[u].append(v)
    return {u: np.mean(q, axis=0) for u, q in out.items()}


def mean(d):
    return np.mean(list(d.values()), axis=0)


def cohort(t):
    if t in ("4405963", "4405841", "4405843", "4400837"):
        return "March"
    return "April" if t.startswith("44") else t


def linked(root, tags, near):
    ids = defaultdict(set)
    if not near:
        path = root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != (
                "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
            raise ValueError("check S19A")
        with path.open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row["Focal"].strip() == "1.0" and row["IDN"].strip() != "9999":
                    ids[row["Tag"].strip()].add(row["IDN"].strip())
    labels = {t: t[:8] for t in tags}
    for t in tags:
        for u in tags:
            if near:
                join = t[:5] == u[:5] and abs(int(t[5:8])-int(u[5:8])) <= 3
            else:
                join = ids["sw"+t[-4:]] & ids["sw"+u[-4:]]
            if join:
                a, b = labels[t], labels[u]
                labels = {k: a if v == b else v for k, v in labels.items()}
    return labels


def show(label, s, expected=None):
    p, upper = tail(s)
    m = s[1:].mean() if expected is None else expected
    print(f"{label:21s} {s[0]:+.7f} vs {m:+.7f} gap {s[0]-m:+.7f} p {p:.5f} upper {upper:.6f}")


def omissions(label, values, clusters):
    out = []
    for c in sorted(set(clusters)):
        v = [q for q, group in zip(values, clusters) if group != c]
        out.append((float(np.mean(v)), c))
    print(label, len(out), "omit range", min(out), max(out))


def representatives(label, members, tags, scores):
    """Post hoc fragility to choosing just one tag (first stretch) per cluster."""
    pools = defaultdict(dict)
    for m, t, score in zip(members, tags, scores, strict=True):
        pools[m].setdefault(t, score)
    ps = [tail(np.mean(sel, axis=0))[0] for sel in product(*(p.values() for p in pools.values()))]
    print("post hoc", label, "choices", len(ps), "range", min(ps), max(ps),
          "at cutoff", sum(p <= .05/3 for p in ps))


def study(label, rows, primary=False, links=None, paired=None):
    # Row = (tag, depths in metres, rank labels), one per series.
    tags, depths, rs = zip(*rows)
    units = [t[:8] for t in tags]
    rng = np.random.default_rng(20261225)
    aux = np.random.default_rng(1025)
    gap, scores, checks = [], [], []
    for j, (x, r) in enumerate(zip(depths, rs)):
        s, e, draws = conditional(r, rng, 49999 if primary else 4999,
                                  paired=None if paired is None else paired[j])
        gap.append(s[0]-e)
        scores.append(s)
        if primary:
            ends = conditional(r, aux, 4999, ends=True)[0]
            free = np.vstack([r, aux.permuted(np.tile(r, (4999, 1)), axis=1)])
            z = free / max(r.std(), 1e-15)
            step = -np.square(np.diff(draws[:5000], axis=1)).mean(1)/max(np.mean(r*r), 1e-15)
            gaussian = rankdata(sphere(x, aux, 4999), axis=1) - (len(x)+1)/2
            checks.append([adjacency(free), residual(z), residual(z, False), ends, step,
                           np.r_[s[0], adjacency(gaussian)]])
    by = groups(scores, units)
    g = groups(gap, units)
    result = mean(by)
    print(label, len(by), len(rows), sum(map(len, depths)), "vary in draws",
          sum(int(np.ptp(q)>1e-12) for q in scores))
    show(label, result, result[0]-mean(g))
    if not primary:
        return
    expected = {"P": (12, 18, 101, -.02101899093), "C": (43, 43, 421, .12466854774),
                "G": (9, 206, 2060, .10559514788)}
    if (len(by), len(rows), sum(map(len, depths))) != expected[label][:3] or (
            abs(result[0]-expected[label][3]) > 1e-9):
        raise ValueError("roster or score changed")
    print("unit excess", {t: round(float(x), 6) for t, x in g.items()})
    for name, s in zip(["free", "refit", "plain", "endpoints", "step score", "sphere"],
                       mean(groups(checks, units))):
        show(name, s)
    omissions(label, list(g.values()), list(g))
    if label == "P":
        omit = [mean(groups([v for t, v in zip(tags, gap) if t != drop],
                            [t[:8] for t in tags if t != drop])) for drop in tags]
        print("omit tag", min(omit), max(omit))
        representatives("P date", units, tags, scores)
        for key, pool in links.items():
            codes = {t[:8]: pool[t] for t in tags}
            cluster = groups(g.values(), [codes[d] for d in g])
            print(key, "components", len(cluster), "date-balanced inside", mean(cluster))
            omissions(key, list(g.values()), [codes[d] for d in g])
            first = {}
            for t, s in zip(tags, scores):
                first.setdefault(pool[t], s)
            show(key+" first tag", mean(first))
            representatives(key, [pool[t] for t in tags], tags, scores)
    if label == "G":
        representatives("G", list(map(cohort, tags)), tags, scores)
        omissions("cohort", list(g.values()), [cohort(t) for t in g])
        print("by cohort", groups(g.values(), [cohort(t) for t in g]))
    first = {}
    for j in sorted(range(len(tags)), key=tags.__getitem__):
        first.setdefault(cohort(tags[j]) if label == "G" else units[j], scores[j])
    show("first per group", mean(first))


def analyze(root, clicks, pressure, gulf):
    def p(mode="P", col=2):
        return [(t, z, ranks(z)) for t, (_, v) in pressure[mode].items() if len(v) >= 5
                for z in [np.array(v[1:])[:, col]]]

    def c(col=3):
        return [(t, z, ranks(z)) for t, v in sorted(clicks.items()) for z in [np.array(v)[:, col]]]

    def g(col=2, ties=False):
        return [(t, x[:, col], ranks(x[:, col]) if ties else x[:, 4].astype(int))
                for t, v in gulf.items() for x in np.array(v).reshape(-1, 10, 7)]

    match(pressure["P"], clicks)
    links = {k: linked(root, pressure["P"], k == "near") for k in ("near", "ID")}
    study("P", p(), True, links)
    print("post hoc P exact", exact_pressure(p()))
    study("C", c(), True)
    study("G", g(), True)
    for name in ("raw", "mended", "release2"):
        study(name, p(name))
    study("P bottom", p(col=3))
    study("P clean", [row for row in p() if row[0] not in {s[:9] for s in runs.SUSPECT}])
    dates = {Path(line.split()[1]).name[:8] for line in (runs.HERE / "inputs.sha256").read_text().splitlines()
             if line.endswith(".mat")}
    study("C no S06", [row for row in c() if row[0][:8] not in dates])
    study("C all marks", c(2))
    study("G no gappy", [row for row in g() if row[0] != "4405963"])
    study("G midranks", g(ties=True))
    study("G max midranks", g(3, True))
    study("post hoc C <=10", [row for row in c() if len(row[1]) <= 10])
    study("post hoc C >10", [row for row in c() if len(row[1]) > 10])
    study("post hoc marks−time", c(2), paired=[r for _, _, r in c()])
    gulf_shape(gulf)
    offsets(gulf, cohort)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    analyze(root, *prepare(root))
