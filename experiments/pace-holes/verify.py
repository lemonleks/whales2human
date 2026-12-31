"""Independent S-ONC-BOX recount. Python 3.11+, NumPy, no imports from T-5205."""
from collections import defaultdict
from datetime import date
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import gzip
import math
import runpy

import numpy as np


def sources():
    path = Path("experiments/pacific-pace-follow/inputs.sha256")
    data = path.read_text(encoding="utf-8")
    if sha256(data.encode()).hexdigest() != "1365552818711eca361a6ebfe38321957481c797723be8ee7cb36a0fa6c1952b":
        raise ValueError("Changed manifest")
    files = [line.split() for line in data.splitlines() if line and line[0] != "#"]
    if len(files) != 31 or any(sha256(Path(p).read_bytes()).hexdigest() != v for v, p in files):
        raise ValueError("Changed inputs")
    groups = defaultdict(lambda: defaultdict(list))
    for _, p in files:
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["what"] == "kept":
                    groups[Path(p).name.split("-")[1], r["stretch"]][int(r["track"])].append(
                        (round(1000*float(r["second"])), float(r["bearing"])))
    return groups


def history(points):
    v = np.array(points)
    v = v[v[:, 0].argsort(kind="stable")]
    v = v[np.r_[True, np.diff(v[:, 0]) > 120]]
    times = v[:, 0].astype(int)
    bearings = np.exp(1j*np.deg2rad(v[:, 1]))
    n = np.zeros(60, int)
    p = np.full(60, np.nan)
    angles = np.full(60, np.nan)
    cut = times.searchsorted(np.arange(61)*10000)
    for b in range(60):
        d = np.diff(times[cut[b]:cut[b+1]])*.001
        u = d[(d >= .30) & (d <= 2.)]
        if u.size:
            m = np.median(u)
            w = u[(u >= .75*m) & (u <= 1.25*m)]
            n[b] = len(w)
            if n[b]:
                p[b] = math.log(np.median(w))
        if b > 1:
            angles[b] = np.angle(bearings[cut[b-2]:cut[b]].sum(), deg=True)
    return times, n, p, angles


def is_echo(u, v, t):
    if min(u.searchsorted(t), v.searchsorted(t)) < 12:
        return False
    start = max(u[0], v[0])
    flags = []
    for i in range(max(1, (t-start)//60000)):
        s = start+i*60000
        e = min(t, s+60000)
        a = u[(u >= s) & (u < e)]
        needed = min(len(a), np.sum((v >= s) & (v < e)))
        if needed < 12:
            continue
        z = v[(v >= s-8000) & (v < min(e+8000, t))]
        delta = z[:, None]-a
        r, c = np.where(abs(delta) < 8000)
        k = math.ceil(.4*needed)-1
        flag = False
        for j in range(-5, 6):
            d = np.sort(delta[r, c]-(j*.0003)*(a[c]-s))
            if len(d) > k and np.any(d[k:] <= d[:len(d)-k]+20):
                flag = True
                break
        flags.append(flag)
    return bool(flags) and sum(flags)*2 >= len(flags)


def pairs():
    groups = sources()
    days = {stamp[:8] for _, stamp in groups}
    run, prev = {}, -1
    for key in sorted(days):
        day = date.fromisoformat(key).toordinal()
        if day-prev > 1:
            start = int(key)
        run[key], prev = start, day
    ids = {}
    for (place, st), tracks in groups.items():
        histories = {j: history(points) for j, points in tracks.items()}
        for a, b in product(tracks, repeat=2):
            if a == b:
                continue
            u, na, pa, aa = histories[a]
            v, nb, pb, ab = histories[b]
            valid = (na >= 5) & (nb >= 5)
            good = valid[1:-1] & valid[:-2]
            good &= (abs(np.diff(pa)[:-1]) <= .3) & (abs(np.diff(pb)[:-1]) <= .3)
            good &= abs((aa[2:]-ab[2:]+180) % 360-180) >= 15
            times = []
            for j in np.where(good)[0]+2:
                t = j*10000
                p = u[(u >= t-20000) & (u < t)]
                q = v[(v >= t-20000) & (v < t)]
                if (abs(p[:, None]-q) <= 5).any() or is_echo(u, v, t):
                    continue
                times.append(j)
            x = np.array([pa[j-1]-pa[j-2] for j in times])
            rot = np.roll(x, -(len(x)//2)) if len(x) >= 6 else np.full(len(x), np.nan)
            for j, actual, late in zip(times, x, rot):
                idx = ids.setdefault((place, st, b, j), len(ids))
                d = pb[j+1]-pb[j-1] if j < 59 and nb[j+1] >= 5 else np.nan
                yield run[st[:8]], idx, pb[j-1], pb[j-1]-pb[j-2], actual, late, nb[j], pb[j]-pb[j-1], d


def fit(rows, shifted=False):
    """Fit the full weighted design and collapse the response operator by target."""
    group, key, base, prev, actual, rot, count, y, d = rows.T
    first, rev, weights = np.unique(key, return_index=True, return_inverse=True, return_counts=True)[1:]
    root = weights[rev]**(-.5)
    z = np.column_stack([np.ones(len(rows)), prev, base, rot if shifted else actual])*root[:, None]
    c = np.bincount(rev, weights=np.linalg.pinv(z)[3]*root)
    return rows[first], c, z, root, rev


def ranges(rows, floor=3, q=0., cap=True, wide=False):
    y, d = rows[:, 7], rows[:, 8]
    fixed = rows[:, 6] >= floor
    vals = np.clip(y, -.3, .3)
    x0 = np.maximum(-.3, np.log(.3)-rows[:, 2])
    x1 = np.minimum(.3, np.log(2.)-rows[:, 2])
    if not wide:
        x0 = np.maximum(x0, np.minimum(0., d)-q)
        x1 = np.minimum(x1, np.maximum(0., d)+q)
        if cap:
            x0, x1 = np.maximum(x0, d-.3), np.minimum(x1, d+.3)
    return np.where(fixed, vals, x0), np.where(fixed, vals, x1)


def extrema(data, **opts):
    rows, c, z, root, rev = data
    lo, hi = ranges(rows, **opts)
    assert np.all(lo <= hi)
    answers = []
    for sign in (-1, 1):
        y = np.where(c*sign > 0, hi, lo)
        est = np.linalg.lstsq(z, root*y[rev], rcond=None)[0][3]
        assert abs(est-c@y) < 1e-12
        answers.append(est)
    return answers


def verify_widen(data, cap):
    # A piecewise-linear maximum, kink by kink, instead of the audit's bisection.
    rows, c = data[:2]
    lo0, hi0 = ranges(rows, cap=cap)
    lo1, hi1 = ranges(rows, q=.30, cap=cap)
    base = c@np.where(c > 0, hi0, lo0)
    width = np.where(c > 0, hi1-hi0, lo0-lo1)
    knots = np.unique(width)
    curve = base+np.minimum(knots[:, None], width)@abs(c)
    q = np.interp(.044, curve, knots)
    count = np.searchsorted(base+np.cumsum(np.sort(abs(c)*width)[::-1]), .044)+1
    assert abs(extrema(data, q=q, cap=cap)[1]-.044) < 1e-10
    return q, count


def stress(data):
    rows, c = data[:2]
    lo, hi = ranges(rows, wide=True)
    missing = rows[:, 6] < 3
    ref = c@np.where(missing, 0, lo)
    v = np.where(c > 0, hi, -lo)[missing]
    a = abs(c[missing])
    goal = .044-ref
    gains = np.sort(a*v)[::-1]
    assert sum(gains[:21]) < goal <= sum(gains[:22])
    # Project onto a hyperplane, pin coordinates that exceed their caps and repeat.
    active, steps = a > 0, np.zeros(len(a))
    while active.any():
        steps[active] = a[active]*goal/(a[active]@a[active])
        sat = active & (steps >= v)
        if not sat.any():
            break
        steps[sat] = v[sat]
        goal -= v[sat]@a[sat]
        active[sat] = False
    assert abs(ref+a@steps-.044) < 1e-11
    print(f"21 inadequate, 22 suffice. Minimum RMS {np.sqrt(np.mean(steps**2)):.6f}")


def synthetic():
    # Each target has a single response even when it appears in two pairs.
    check = runpy.run_path(str(Path(__file__).with_name("audit.py")))
    cases = 0
    for coeffs in product((-.3, 0., .4), repeat=4):
        c = [coeffs[0]+coeffs[1], coeffs[2], coeffs[3]]
        for diffs in product((-.45, .1, .4), repeat=3):
            triples = [check["bracket"](d) for d in diffs]
            values = [sum(x*y for x, y in zip(c, vals)) for vals in product(*triples)]
            lo, _, hi = check["limits"](c, triples)
            assert abs(min(values)-lo) < 1e-12 and abs(max(values)-hi) < 1e-12
            cases += 1
    print("Enumerated synthetic problems", cases)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    raw = np.array(list(pairs()))
    n, dy, d = raw[:, 6:].T
    replay = (n >= 5) & (abs(dy) <= .30)
    near = abs(d) <= .60
    bridge = (n >= 3) | near
    rows = raw[bridge]
    assert (len(raw), replay.sum(), sum(n < 5), len(rows)) == (3004, 2089, 823, 2640)
    stages = [("replay", replay, {}), ("large", n >= 5, {}), ("short", n >= 3, {}),
              ("bridge", bridge, {}), ("bridge5", (n >= 5) | near, {"floor": 5}),
              ("all", n >= 0, {"wide": True})]
    for stage, mask, opts in stages:
        data = fit(raw[mask])
        lo, hi = extrema(data, **opts)
        print(stage, mask.sum(), len(data[0]), f"{lo:+.8f} {hi:+.8f}")
    stress(fit(raw))
    data = fit(rows)
    hi = [extrema(fit(rows[rows[:, 0] != r]))[1] for r in np.unique(rows[:, 0])]
    print(f"Run omissions {len(hi)}, maximum between {min(hi):+.8f} and {max(hi):+.8f}")
    assert max(hi) < 0
    seen = fit(raw[replay & near])[0]
    y, d = seen[:, 7:].T
    exc = np.maximum(0, abs(y-d/2)-abs(d/2))
    breach = abs(y-d) > .30+1e-12
    print("Masked", len(y), "outside", sum(exc > 1e-12), "second cap", sum(breach),
          "union", sum((exc > 1e-12) | breach))
    assert len(seen) == 1322 and sum((exc > 1e-12) | breach) == 727
    p90 = np.quantile(exc, .90, method="inverted_cdf")
    for cap in (True, False):
        q, k = verify_widen(data, cap)
        print(f"Second cap {cap} q {q:.10f} minimum {k}, larger errors {sum(exc > q+1e-10)},",
              f"maximum at p90 {extrema(data, q=p90, cap=cap)[1]:+.8f}")
    for mask, wide in ((bridge, False), (n >= 0, True)):
        subset = raw[mask & np.isfinite(raw[:, 5])]
        measured, c = fit(subset)[:2]
        c = c-fit(subset, shifted=True)[1]
        low, high = ranges(measured, wide=wide)
        print("Rotation contrast", len(measured),
              f"{c@np.where(c > 0, low, high):+.8f} {c@np.where(c > 0, high, low):+.8f}")
    synthetic()


if __name__ == "__main__":
    main()
