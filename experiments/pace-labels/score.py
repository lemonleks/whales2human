"""Hold out complete weeks in ADEON, then apply the ADEON fits to AEON."""
from datetime import timedelta
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rows import EPOCH, load, prepare, reproduce


def folds(train_week, test_week, external):
    if external:
        yield np.ones(len(train_week), bool), np.ones(len(test_week), bool)
    else:
        for w in np.unique(test_week):
            yield np.abs(train_week - w) > 1, test_week == w


def design(cases, older):
    y = np.array([r.target for r in cases])
    own = np.array([r.own for r in cases])
    f = np.array([r.far for r in cases])
    m = np.array([r.mask for r in cases])
    delta = np.array([r.older for r in cases]) if older else f-m
    return y, np.column_stack((np.ones(len(y)), own, f, m, delta))


def predict(training, test=None, *, clip=False, older=False):
    source, x = design(training, older)
    target, z = design(training if test is None else test, older)
    week = np.array([r.day//7 for r in training])
    w = week if test is None else np.array([r.day//7 for r in test])
    out = np.full((len(w), 6), np.nan)
    for a, v in folds(week, w, test is not None):
        if not a.any():
            raise ValueError("no training data")
        u, q, y = x[a], z[v], source[a]
        if clip:
            q = q.clip(u.min(0), u.max(0))
        for j, ix in enumerate(([0], [0,1], [0,1,2], [0,1,3], [0,1,3,4])):
            beta = np.linalg.lstsq(u[:, ix], y, rcond=None)[0]
            out[v, j] = q[:, ix] @ beta
            if j == 3:
                resid = y - u[:, ix] @ beta
                d = u[:, 4]
                den = d @ d
                out[v, 5] = out[v, j] + q[:, 4] * (d @ resid / den if den else 0)
    assert np.isfinite(out).all()
    return (100 * (out-target[:, None]))**2


def gains(loss):
    return loss[:, 3] - loss[:, 4]


def interval(days, gain):
    _, groups = np.unique(days//7, return_inverse=True)
    n = np.bincount(groups)
    s = np.bincount(groups, weights=gain)
    k = len(n)
    draws = np.random.default_rng(4928).integers(k, size=(10000, k))
    vals = s[draws].sum(1) / n[draws].sum(1)
    lo, hi = np.percentile(vals, [2.5, 97.5])
    dropped = (s.sum() - s) / (n.sum() - n)
    return k, lo, hi, min(dropped), max(dropped)


def numbers(*v):
    return " ".join(f"{a:.6f}" for a in v)


def summary(name, cases, loss):
    g = gains(loss)
    days = np.array([r.day for r in cases])
    switch = np.array([r.switch for r in cases])
    site = np.array([r.key for r in cases])
    weeks, lo, hi, left, right = interval(days, g)
    equal = np.mean([g[days == d].mean() for d in np.unique(days)])
    print(name, "targets switchable dates weeks", len(g), int(switch.sum()), len(set(days)), weeks)
    print("loss: mean O O+F O+M O+M+contrast frozen", numbers(*loss.mean(0)))
    print("gain 95% week-interval equal-day deletion-range", numbers(g.mean(), lo, hi, equal, left, right))
    print("direct F over M, frozen increment", numbers(*(loss[:, [3]]-loss[:, [2,5]]).mean(0)))
    print("wins ties losses", sum(g > 1e-9), sum(abs(g) <= 1e-9), sum(g < -1e-9))
    for label, v in [("switchable", switch), ("fixed", ~switch), ("without BLE", ~np.char.startswith(site, "BLE"))]:
        print(label, sum(v), "gain", numbers(g[v].mean()))
    for k in sorted(set(site)):
        v = site == k
        print(k, sum(v), sum(switch[v]), numbers(g[v].mean()))
    return lo > 0 and g[switch].mean() > 0


def daily(name, cases, loss):
    days = np.array([r.day for r in cases])
    possible = np.array([r.switch for r in cases])
    for d in np.unique(days):
        v = days == d
        day = (EPOCH + timedelta(days=int(d))).date()
        print(name, day, int(v.sum()), int(possible[v].sum()), numbers(*loss[v, 1:5].mean(0),
              gains(loss)[v].mean()), sep=" ")


def challenge(label, train, test, clip=False):
    first = np.nan
    for key, rows, target in [("ADEON", train, None), ("AEON", test, test)]:
        if not train or not rows:
            print(label, key, "no support")
            continue
        loss = predict(train, target, clip=clip)
        print(label, key, len(rows), sum(r.switch for r in rows),
              numbers(*loss[:, 1:5].mean(0), gains(loss).mean()))
        if key == "ADEON":
            first = gains(loss).mean()
    return first


def run():
    panels, counts = load()
    reproduce(panels[0])
    names = ["ADEON", "AEON"]
    datasets, scores, checks = [], [], []
    for i, name in enumerate(names):
        cases, stats = prepare(panels[i])
        print(name, dict(counts[i]), dict(stats))
        assert (len(cases), sum(r.switch for r in cases)) == [(501, 331), (384, 104)][i]
        datasets.append(cases)
        loss = predict(datasets[0], cases if i else None)
        scores.append(loss)
        checks.append(summary(name, cases, loss))
    print("Checks: n switchable losses O O+F O+M O+M+contrast gain")
    challenge("clip", *datasets, clip=True)
    for screen in ("no Blake", "equipment", "double", "noise", "sperm", "loud", "half1", "half2"):
        filtered = [prepare(p, screen)[0] for p in panels]
        g = challenge(screen, *filtered)
        if screen == "no Blake":
            checks.append(g > 0)
    print("Shift: n, losses M-based recent shifted, gains recent shifted")
    train, test = [[r for r in ds if np.isfinite(r.older)] for ds in datasets]
    for name, rows, target in [("ADEON", train, None), ("AEON", test, test)]:
        a = predict(train, target)
        b = predict(train, target, older=True)
        np.testing.assert_allclose(a[:, :4], b[:, :4])
        print(name, len(rows), numbers(a[:, 3].mean(), a[:, 4].mean(), b[:, 4].mean(),
                                       gains(a).mean(), gains(b).mean()))
    print("Passes ADEON, AEON, no Blake", *(bool(c) for c in checks))
    print("panel UTC-date n switchable O O+F O+M O+M+contrast gain")
    for label, cases, loss in zip(names, datasets, scores, strict=True):
        daily(label, cases, loss)


if __name__ == "__main__":
    run()
