"""Check the nominal repaired panel independently, starting from A's minute."""
import hashlib
import sys
import warnings
from itertools import groupby, permutations, product
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import root
from scipy.special import expit


PAIRS = ("241a 241b", "244a 245a", "255b 255c", "259a 259b")


def corrected(file):
    index = Path(__file__).resolve().parents[1] / "buzz-key/reference.csv"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == (
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    assert hashlib.sha256(index.read_bytes()).hexdigest() == (
        "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        data = rdata.read_rda(file)
    m = data["mtab"].assign(base=data["fitBool_baseline"])
    changes = pd.read_csv(index).query("add_starts_per_row > 0")
    loc = np.concatenate([np.arange(a-1, b) for a, b in zip(changes.first_row, changes.last_row)])
    assert m.iloc[loc].BUZZ_pres.eq(0).all()
    assert m.iloc[loc].ind.astype(str).value_counts().to_dict() == {
        "sw19_244a": 140, "sw19_255b": 117}
    m.loc[m.index[loc], "BUZZ_pres"] = 1
    return {name[-4:]: tag.sort_values("datetime") for name, tag in m.groupby("ind", observed=True)}


def histories(tag):
    ticks = np.rint(10 * tag.datetime.to_numpy()).astype(int)
    assert (np.diff(ticks) == 600).all()
    z, f, x = tag[["depth_first", "fluken", "BUZZ_pres"]].to_numpy().T
    valid = tag.base.to_numpy() & np.isfinite(f) & np.isin(x, [0, 1])
    motion = {}
    for k in range(5, len(tag)):
        if valid[k-5:k].all() and np.isfinite(z[k-5:k+1]).all():
            dz = np.diff(z[k-5:k+1])
            motion[k] = [z[k], np.log1p(max(z[k], 0)), dz[-1], abs(dz[-1]),
                         z[k]-z[k-5], abs(dz).sum(), f[k-1], f[k-5:k].mean()]
    return ticks, motion, x, tag.base.to_numpy() & np.isin(x, [0, 1])


def direction(a, b, keys):
    ta, ma, x, _ = histories(a)
    tb, mb, y, covered = histories(b)
    eligible = {}
    for k in ma:
        # First B boundary at least 30 s after A completes minute k-1.
        i = (ta[k]+300-tb[0]+599)//600
        if i in mb and covered[i] and mb[i][0] >= 20 and not y[i-3:i].any():
            eligible[k-1] = i

    def screen(flags):
        return [j for j in eligible if flags[j-2] or flags[j-1]]

    target = screen(x)
    rotations = {}
    runs = mixed = rejected = 0
    for _, group in groupby(enumerate(target), lambda p: p[1]-p[0]):
        ids = [j for _, j in group]
        runs += 1
        mixed += int(np.ptp(x[ids]) > 0)
        allowed = []
        for d in range(len(ids)):
            alternative = x.copy()
            alternative[ids] = np.roll(x[ids], -d)
            if screen(alternative) == target:
                allowed.append(dict(zip(ids, alternative[ids])))
            else:
                rejected += 1
        rotations[range(ids[0], ids[-1]+1)] = allowed

    rows = []
    for j in target:
        i = eligible[j]
        keys.append((a.index[j], b.index[i]))
        h = mb[i] + list(y[i-5:i-3])
        tail = [abs(mb[i][0]-ma[j+1][0]), (tb[i]-ta[j+1])/10]
        shifts = [v for span, v in rotations.items() if span.start <= j and span.stop > j-4]
        variants = []
        for choices in product(*shifts):
            flags = x.copy()
            for change in choices:
                for idx, value in change.items():
                    flags[idx] = value
            assert screen(flags) == target
            variants.append(h + ma[j+1] + list(flags[j-4:j]) + tail + [flags[j], y[i]])
        rows.append(np.array(variants))  # the first combination is the observation
    return rows, np.array([runs, mixed, rejected])


def fit(train, width, label):
    z = train[:, :width]
    mu, sd = z.mean(axis=0), z.std(axis=0)
    sd[sd < 1e-10] = 1
    design = np.c_[np.ones(len(z)), (z-mu)/sd]
    penalty = np.diag([0] + [10]*width)

    def equations(w):
        p = expit(design @ w)
        return (design.T @ (p-train[:, label]) + penalty @ w,
                design.T @ (design*(p*(1-p))[:, None]) + penalty)

    solution = root(equations, np.zeros(width+1), jac=True, method="lm")
    assert solution.success and np.max(abs(solution.fun)) < 1e-9
    return lambda v: solution.x[0] + ((v[:, :width]-mu)/sd) @ solution.x[1:]


def verify(tags, delta=0):
    print("259b clock shift (s)", delta)
    tags = tags.copy()
    tags["259b"] = tags["259b"].assign(datetime=tags["259b"].datetime + delta)
    keys, panels = [], {}
    for pair in PAIRS:
        panels[pair] = []
        counts = np.zeros(3, int)
        for a, b in permutations(pair.split()):
            rows, stats = direction(tags[a], tags[b], keys)
            panels[pair].extend(rows)
            counts += stats
        print(pair, "runs mixed rejected", *counts)
    assert len(set(keys)) == len(keys)
    if not delta:
        assert len(keys) == 392
    records = "".join(f"{a},{b}\n" for a, b in sorted(keys))
    print("A,B row SHA256", hashlib.sha256(records.encode()).hexdigest())
    print("pair starts/n H C F G rebuilt_gain D")
    gains = []
    for pair, test in panels.items():
        train = np.array([r[0] for k, rows in panels.items() if k != pair for r in rows])
        own, both, cue = fit(train, 10, -1), fit(train, 24, -1), fit(train, 24, -2)
        scores = []
        for v in test:
            c = both(v)
            f = c + np.log(1.5)*(v[:, -2]-expit(cue(v)))
            h, base, full = np.logaddexp(0, np.vstack([own(v), c, f])*(1-2*v[:, -1]))
            scores.append([h[0], base[0], full[0], base[0]-full[0], (base-full).mean()])
        values = np.mean(scores, axis=0)
        gains.append(values[3])
        n = int(sum(v[0, -1] for v in test))
        print(pair, f"{n}/{len(test)}", *(f"{x:.12f}" for x in [*values, values[3]-values[4]]))
    print("mean G", f"{np.mean(gains):.12f}")


if __name__ == "__main__":
    data = corrected(Path(sys.argv[1]))
    for shift in (0, 5.9, 6, 6.1):
        verify(data, shift)
