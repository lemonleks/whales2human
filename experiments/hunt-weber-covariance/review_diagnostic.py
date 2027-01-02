"""Reproduce post hoc #2281 sensitivities from pinned local clall.txt.
No new records or effect-based selection. Never export source rows.
"""

import re, sys, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np, pandas as pd

if len(sys.argv) != 2:
    raise SystemExit("usage: review_diagnostic.py <pinned-clall.txt>")
p = Path(sys.argv[1])
assert (
    hashlib.sha256(p.read_bytes()).hexdigest()
    == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
)
plan = (Path(__file__).resolve().parent / "plan.md").read_text(encoding="utf8")
omit = set(re.findall("sw[0-9]{2}_[0-9]{3}[a-z]", plan))
assert len(omit) == 32
data = pd.read_csv(p, sep=r"\s+", usecols=["sss", "tag"])
assert len(data) == 7559858
edges = np.exp(np.arange(np.log(0.25), np.log(2.2), np.log(1.15)))
fail = []
model = defaultdict(lambda: defaultdict(list))
err = []
valid = 0
fitted_errors = defaultdict(list)


def mad(z):
    return np.median(abs(z - np.median(z)))


for tag, group in data.groupby("tag", sort=True):
    g = np.diff(np.sort(group.sss.to_numpy()))
    i = (
        np.flatnonzero(
            np.convolve(((g < 0.1) | (g > 4.0)).astype(int), np.ones(13, int), "valid")
            == 0
        )
        + 6
    )
    valid += len(i)
    m = np.zeros(len(g))
    m[i] = np.median(g[i[:, None] + np.r_[-6:-1, 2:7]], axis=1)
    u = g - m
    bins = np.searchsorted(edges, m, side="right")
    for k in range(1, len(edges)):
        j = np.flatnonzero(bins == k)
        if len(j) < 60:
            continue
        x = u[j]
        med = np.median(m[j])
        z = u - x.mean()

        def ac(lag):
            q = j[bins[j + lag] == k]
            return z[q] @ z[q + lag] / len(q)

        implied = 1.5 * x.var() - 2 * ac(1) + 0.5 * ac(2)
        parent = g[j] - (g[j - 1] + g[j + 1]) / 2
        model["T1842-raw-gap-median-absolute-error-vs-SD"][tag].append(
            (med, np.median(abs(parent)), parent.std(), len(j))
        )
        for samebin in (True, False):
            ix = (
                j[(bins[j - 1] == k) & (bins[j + 1] == k)]
                if samebin
                else j[(m[j - 1] > 0) & (m[j + 1] > 0)]
            )
            v = u[ix]
            y = v - (u[ix - 1] + u[ix + 1]) * 0.5
            assert np.var(y) > 0 and np.var(v) > 0
            if samebin:
                triplets = u[ix[:, None] + [-1, 0, 1]]
                a = np.array([-0.5, 1, -0.5])
                assert np.isclose(
                    a @ np.cov(triplets.T, bias=True) @ a,
                    np.var(y),
                    rtol=2e-11,
                    atol=1e-13,
                )
                if implied <= 0:
                    fail.append((tag, k, med, ac(1) / x.var(), np.var(y)))
                else:
                    err.append(abs(np.var(y) - implied) / max(implied, np.var(y)))
                    fitted_errors[tag].append(err[-1])
                model["direct-all"][tag].append(
                    (med, x.std(), y.std() / np.sqrt(1.5), len(ix))
                )
                model["direct-common"][tag].append(
                    (med, v.std(), y.std() / np.sqrt(1.5), len(ix))
                )
            if implied <= 0:
                continue

            def add(name, a, b):
                model[name][tag].append((med, a, b / np.sqrt(1.5), len(ix)))

            if samebin:
                add("frozen", x.std(), y.std())
                add("common", v.std(), y.std())
                add("MAD-frozen", mad(x), mad(y))
                add("MAD-common", mad(v), mad(y))
                if len(ix) >= 60:
                    add("min60e", x.std(), y.std())
            else:
                add("literal", x.std(), y.std())
                add("literal-common", v.std(), y.std())
print(
    "valid",
    valid,
    "nonpositive q",
    len(fail),
    "q failures among 32 listed tags",
    sum(t in omit for t, *_ in fail),
    "positive direct Var(e) among q failures",
    sum(v > 0 for *_, v in fail),
    "median identity err",
    np.median(err),
)


def fit(v):
    x, a, b, _ = np.array(v).T
    if len(x) < 4 or max(x) / min(x) < 1.6:
        return
    x = np.log(x)
    x -= x.mean()
    return np.array([x @ np.log(z) / (x @ x) for z in [a, b]])


def interval(d, w):
    ix = np.random.default_rng(1).integers(0, len(d), size=(5000, len(d)))
    return np.round(np.quantile(d[ix].sum(1) / w[ix].sum(1), [0.025, 0.975]), 6)


for name, bytag in model.items():
    for exclude in [False, True]:
        if exclude and name not in (
            "frozen",
            "common",
            "min60e",
            "direct-common",
            "literal-common",
        ):
            continue
        tags = []
        a = []
        dates = []
        for t, v in sorted(bytag.items()):
            if exclude and t in omit:
                continue
            b = fit(v)
            if b is not None:
                tags.append(t)
                a.append(b)
                dates.append(t[2:8])
        if name == "frozen" and not exclude:
            errors = [e for t in tags for e in fitted_errors[t]]
            print("fit errors", len(errors), np.quantile(errors, [0.5, 0.95, 1]))
        a = np.asarray(a)
        d = a[:, 0] - a[:, 1]
        nd, ix = np.unique(dates, return_inverse=True)
        print(
            name,
            "omit32" if exclude else "all",
            len(tags),
            len(nd),
            "bins",
            sum(len(v) for t, v in bytag.items() if not exclude or t not in omit),
            "n_e",
            sum(
                row[-1]
                for t, v in bytag.items()
                if not exclude or t not in omit
                for row in v
            ),
            "slopes",
            a.mean(0).round(7),
            "delta",
            round(d.mean(), 7),
            "tags",
            interval(d, np.ones_like(d)),
            "dates",
            interval(np.bincount(ix, weights=d), np.bincount(ix)),
        )

print(
    "All #2281 models use locally centered u. Direct models retain bins even when q fails. "
    "The separate T-1842 comparator reports median absolute raw-gap error first, SD second. "
    "Bin and center counts precede tag support filtering. Date blocks use YY_DDD tag[2:8]."
)
