import csv, math, statistics as st
from pathlib import Path
import numpy as np


def rows(p):
    with open(p) as f:
        return list(csv.DictReader(f))


def score(g, d):
    ids = np.unique(d)
    sums = np.array([g[d == i].sum() for i in ids])
    n = np.array([(d == i).sum() for i in ids])
    b = np.random.default_rng(4241).integers(len(ids), size=(10000, len(ids)))
    return [g.mean(), *np.percentile(sums[b].sum(1) / n[b].sum(1), [2.5, 97.5])]


with open("results.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        "version mode N days A gain10 gain21 lo hi real_minus_flat matched_N matched_gain21 real_minus_substitution substitutions_at_least_real".split()
    )
    for v in ["original", "clicks", "sum", "s01"]:
        for m in ["output", "motion", "retrospective", "strict"]:
            p = Path(v) / m
            r = rows(p / "cases.csv")
            g = np.array([math.log2(float(x["p2"]) / float(x["p1"])) for x in r])
            np.testing.assert_allclose(g, [float(x["g21"]) for x in r], atol=1e-10)
            d = np.array([int(x["day"]) for x in r])
            assert len(set(d)) == 14
            matched = rows(p / "matched.csv")
            real = st.mean(float(x["gain"]) for x in matched)
            null = np.loadtxt(p / "substitution.csv", skiprows=1)
            assert len(null) == 200
            w.writerow(
                [
                    v,
                    m,
                    len(r),
                    len(set(d)),
                    len(set(x["A"] for x in r)),
                    st.mean(float(x["g10"]) for x in r),
                    *score(g, d),
                    st.mean(math.log2(float(x["p2"]) / float(x["pflat"])) for x in r),
                    len(matched),
                    real,
                    real - null.mean(),
                    int(sum(null >= real)),
                ]
            )
