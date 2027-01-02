"""Audit one pair, two deployments and errors in the GPS anchor. See plan.md."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

PAIR = ("2003GoM-Pma-00843", "2013GoM-Pma-00840")
GPS = "8ab1ac1ee55e2137ecb1766ec1c200638d42805616682495cc3273feabea9366"
REF = "0b0bee08f603bda7ee1003c6a8aece7b1a2b7c5ec5fc003675ea03d16c05278e"
Fix = namedtuple("Fix", "t lon lat tag quality")
Row = namedtuple("Row", "who day z noise")


def read(path, digest):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    with open(path, newline="", encoding="utf-8-sig") as file:
        yield from csv.DictReader(file)


def load(gps, ref):
    periods = {(r["animal-id"], r["tag-id"]): (r["deploy-on-date"], r["deploy-off-date"])
               for r in read(ref, REF)}
    tracks = defaultdict(list)
    counts = Counter()
    for r in read(gps, GPS):
        who, tag = r["individual-local-identifier"], r["tag-local-identifier"]
        lo, hi = periods[who, tag]
        assert lo <= r["timestamp"] <= hi
        counts["matched"] += 1
        sat = int(r["gps:satellite-count"])
        if (sat < 5 or r["manually-marked-outlier"].lower() == "true"
                or not r["location-lat"] or not r["location-long"]):
            counts["excluded"] += 1
            continue
        dt = datetime.fromisoformat(r["timestamp"][:19]).replace(tzinfo=timezone.utc)
        tracks[who].append(Fix(int(dt.timestamp()), float(r["location-long"]),
                               float(r["location-lat"]), tag, int(sat >= 6)))
    print("source", dict(counts), "animals", len(tracks), "deployments", len(periods))
    return tracks


def project(raw, old=False):
    lon, lat = (np.median([(p.lon, p.lat) for v in raw.values() for p in v], axis=0)
                if old else (0, 27))
    scale = np.cos(np.radians(lat))
    tracks = {}
    for who, v in raw.items():
        seen = {}
        for p in sorted(v):
            seen.setdefault(p.t, p._replace(lon=(p.lon - lon) * 111.195 * scale,
                                           lat=(p.lat - lat) * 111.195))
        tracks[who] = list(seen.values())
    print("duplicate times removed", sum(len(raw[w])-len(v) for w, v in tracks.items()))
    return tracks


def distance(p, q):
    return np.hypot(p.lon - q.lon, p.lat - q.lat)


def filtered(series):
    v = series.copy()
    while len(v) > 2:
        high = [distance(p, q) > 15 * max(q.t/3600 - p.t/3600, .1)
                for p, q in zip(v, v[1:])]
        bad = next((i for i in range(1, len(high)) if high[i-1] and high[i]), None)
        if bad is None:
            break
        v.pop(bad)
    return v


def make_row(who, focal, pairs, unit):
    z = np.zeros((6, 2))
    coefficients = defaultdict(lambda: np.zeros(6))
    for j, (p, q) in enumerate(pairs):
        if p is None:
            continue
        assert p.tag == q.tag
        rate = (3600 / unit) / (q.t / unit - p.t / unit)
        z[j] = [(q.lon-p.lon)*rate, (q.lat-p.lat)*rate]
        coefficients[p][j] -= rate
        coefficients[q][j] += rate
    d = np.zeros((2, 6, 6))
    for fix, c in coefficients.items():
        d[fix.quality] += np.outer(c, c)
    day = datetime.fromtimestamp(focal.t, timezone.utc).date().isoformat()
    return Row(who, day, z, d)


def rows(tracks, old=False):
    unit = 3600 if old else 1
    hour = 3600 // unit

    def pick(v, t, i, h):
        target = t[i] + h * hour
        a, b = sorted((t[i] + .65*h*hour, t[i] + 1.7*h*hour))
        l, r = np.searchsorted(t, a), np.searchsorted(t, b, side="right")
        if l == r:
            return None
        return v[l + np.argmin(abs(t[l:r] - target))]

    result, count = [], Counter()
    for who, (b, a) in enumerate((PAIR, PAIR[::-1])):
        v, u = tracks[b], tracks[a]
        t, s = [np.array([p.t / unit for p in series]) for series in (v, u)]
        for i in range(2, len(v)):
            n = np.searchsorted(s, t[i], side="right") - 1
            if n < 1 or t[i] - s[n] > .75*hour or distance(v[i], u[n]) >= 5:
                count["companion"] += 1
                continue
            own = [(pick(v, t, i, -h), v[i]) for h in (1, 3, 6, 12)]
            c = (pick(u, s, n, -1), u[n])
            if own[0][0] is None or c[0] is None:
                count["history"] += 1
                continue
            future = pick(v, t, i, 1)
            if future is None:
                count["no follow-up"] += 1
                continue
            row = make_row(who, v[i], own + [c, (v[i], future)], unit)
            result.append((row, v[i].t // 21600))
            count["scored"] += 1
    return result, count


def errors(train, test):
    def fit(n):
        design = train[:, :n].transpose(0, 2, 1).reshape(-1, n)
        w, _, rank, _ = np.linalg.lstsq(design, train[:, -1].ravel(), rcond=None)
        assert rank == n
        return w

    def loss(z, w):
        residual = z[:, -1] - np.einsum("ijk,j->ik", z[:, :len(w)], w)
        return (residual**2).sum(axis=1)

    base, plus = fit(4), fit(5)
    turned = test.copy()
    turned[:, 4] = test[:, 4, ::-1] * [-1, 1]
    return np.column_stack((loss(test, base), loss(test, plus), loss(turned, plus))), plus, base


def synthetic():
    # Keep one missing follow-up in the fixture, then add a single endpoint.
    def fixes(tag, n):
        return [Fix(3600*i, 0, 0, tag, 0) for i in range(n)]
    t = {PAIR[0]: fixes("a", 3), PAIR[1]: fixes("b", 2)}
    assert rows(t)[1]["no follow-up"] == 0  # companion too old
    t[PAIR[1]] = fixes("b", 3)
    assert rows(t)[1]["no follow-up"] == 2 and not rows(t)[0]
    t[PAIR[0]] = fixes("a", 4)
    assert len(rows(t)[0]) == 1
    z = np.eye(6).reshape(6, 6, 1) * np.array([1., 0.])
    e, _, _ = errors(z, z)
    assert np.allclose(e[:, 0], e[:, 1])
    z[:, 5] += z[:, 4]
    e, _, _ = errors(z, z)
    assert e[:, 1].sum() < min(e[:, 0].sum(), e[:, 2].sum())
    print("synthetic screen, tie and win passed")


def gain(e):
    b, a, r = e.sum(axis=0)
    assert b > 0
    return 1 - a/b, 1 - r/b


def forward(tracks):
    months = []
    for m in (7, 8):
        v = {w: [p for p in tracks[w] if datetime.fromtimestamp(
            p.t, timezone.utc).strftime("%Y-%m") == f"2013-{m:02}"] for w in PAIR}
        assert all(len({p.tag for p in v[w]}) == 1 for w in PAIR)
        data, count = rows(v)
        month = [r for r, _ in data]
        months.append(month)
        print("month", m, "fixes", [len(v[w]) for w in PAIR], "from third", dict(count),
              "dates", len({r.day for r in month}))
    july, august = months
    days, who = np.array([r.day for r in august]), np.array([r.who for r in august])
    if (len(july) < 100 or len({r.day for r in july}) < 8 or len(august) < 60
            or len(set(days)) < 4 or min(np.bincount(who, minlength=2)) < 15):
        print("insufficient support")
        return
    e, w, base = errors(*[np.array([r.z for r in month]) for month in months])
    print("July companion weight %.9f" % w[-1])
    print("August: group n wins ties misses baseline augmented turned gain turned_gain")
    def report(name, a):
        delta = a[:, 0] - a[:, 1]
        print(name, len(a), sum(delta > 1e-10), sum(abs(delta) <= 1e-10), sum(delta < -1e-10),
              *(f"{v:.9f}" for v in (*a.sum(axis=0), *gain(a))))
    report("pooled", e)
    g, turn = gain(e)
    guards = []
    for i, animal in enumerate(PAIR):
        report(animal[-5:], e[who == i])
        guards.append(gain(e[who == i])[0])
    for day in sorted(set(days)):
        report(day, e[days == day])
        guards.append(gain(e[days != day])[0])
        print("  omitted gain %.9f" % guards[-1])
    print("transfer", "FAIL" if g <= 0 or g <= turn else
          "PASS" if g >= .005 and min(guards) > 0 else "MIXED")
    return august, np.r_[base, 0, -1], np.r_[w, -1], (e[:, 0]-e[:, 1]).sum()


def budgets(tracks, pair, scales):
    v = []
    by = []
    for quality in (0, 1):
        steps = defaultdict(list)
        for w, fixes in tracks.items():
            if (w in PAIR) != pair:
                continue
            for p, q in zip(fixes, fixes[1:]):
                if p.tag == q.tag and q.t-p.t <= 300 and p.quality == q.quality == quality:
                    steps[w].append(distance(p, q)**2 / 2)
        by.append(steps)
        values = [x for group in steps.values() for x in group]
        print("pair" if pair else "others", ("5", "6+")[quality],
              len(values), "steps", len(steps), "animals", "RMS m %.6f" % (1000*np.sqrt(np.mean(values))))
        if not pair:
            assert len(values) >= 30 and len(steps) >= 5
        v.append(np.mean(values))
    if not pair:
        for name in sorted(set(by[0]) | set(by[1])):
            samples = [[x for w in s if w != name for x in s[w]] for s in by]
            scales[name] = np.array([np.mean(x) for x in samples])
            print("omit", name, "RMS m", *("%.6f" % (1000*np.sqrt(x)) for x in scales[name]),
                  "steps", *(len(x) for x in samples))
    return np.array(v)


def weight(g):
    return np.linalg.solve(g[..., :5, :5], g[..., :5, 5, None])[..., 4, 0]


def whiten(l, d):
    a = np.linalg.solve(l, np.broadcast_to(d, l.shape))
    return np.linalg.solve(l, a.swapaxes(-2, -1))


def bound(g, d, v):
    # For each cell bound the difference from the centre by a resolvent norm.
    def grid(x):
        return g - np.einsum("ni,ijk->njk", np.array(np.meshgrid(x, x)).reshape(2, -1).T * v, d)
    corners = grid(np.arange(17)/16)
    if np.linalg.eigvalsh(corners[-1])[0] <= 0:
        return None
    centre = grid((np.arange(16)+.5)/16)
    a = centre[:, :5, :5]
    l = np.linalg.cholesky(a)
    w = np.linalg.solve(a, centre[:, :5, 5, None])
    rho = width = 0.
    for block, s in zip(d, v/32):
        h = block[:5, :5]
        rho += s * np.linalg.eigvalsh(whiten(l, h))[:, -1]
        rhs = h @ w - block[:5, 5, None]
        width += s * np.linalg.norm(np.linalg.solve(l, rhs), axis=(1, 2))
    if max(rho) >= 1:
        return None
    radius = width * np.sqrt(np.linalg.inv(a)[:, -1, -1]) / (1-rho)
    lower = np.min(w[:, -1, 0] - radius) - 1e-9
    witness = min(w[:, -1, 0].min(), weight(corners).min())
    return lower, witness, weight(corners[-1])


def tipping(g, d):
    # Generalized roots of det(M - v N) via reciprocals of eigenvalues.
    limit = 1/np.linalg.eigvalsh(whiten(np.linalg.cholesky(g), d))[-1]
    cols = [0, 1, 2, 3, 5]
    eigen = np.linalg.eigvals(np.linalg.solve(g[:5, cols], d[:5, cols]))
    roots = sorted(1/x.real for x in eigen if x.real > 0 and abs(x.imag) < 1e-9)
    print("common radial RMS m, positive definite below %.6f" % (1000*np.sqrt(limit)))
    for r in roots:
        if r < limit and abs(weight(g-r*d)) < 1e-7:
            print("first zero m %.6f" % (1000*np.sqrt(r)))
            return
    print("no admissible common zero")


def retrospective(tracks, v):
    t = {w: filtered(tracks[w]) for w in PAIR}
    data, count = rows(t, True)
    print("parent speed deletions", [len(tracks[w])-len(t[w]) for w in PAIR], dict(count))
    r, bins = zip(*data)
    counts = Counter(x.who for x in r)
    blocks, index = np.unique(bins, return_inverse=True)
    fold = index * 5 // len(blocks)
    z = np.array([x.z for x in r])
    e = np.vstack([errors(z[fold != f], z[fold == f])[0] for f in range(5)])
    g = z @ z.transpose(0, 2, 1)
    d = np.array([x.noise for x in r])
    days = np.array([x.day for x in r])
    total = g.sum(axis=0)
    b = weight(total)
    print("parent", counts[0], counts[1], "blocks", len(blocks),
          "gain %.9f weight %.9f" % (gain(e)[0], b))
    assert (counts[0], counts[1]) == (470, 475)
    assert round(float(b), 2) == .19 and round(gain(e)[0], 3) == .008
    tipping(total, d.sum(axis=(0, 1)))
    print("omitted date, n retained, raw weight, lower, attained, upper-corner weight")
    for day in ["none", *sorted(set(days))]:
        use = days != day
        matrix = g[use].sum(axis=0)
        bounds = bound(matrix, d[use].sum(axis=0), v)
        print(day, sum(use), "%.9f" % weight(matrix),
              "unresolved" if bounds is None else " ".join("%.9f" % x for x in bounds))
    return data


def stress(tracks, original, transfer, scales):
    print("post-score diagnostic, fixed weights")
    rows_old = [r for r, _ in original]
    g = sum(r.z @ r.z.T for r in rows_old)
    d = sum(r.noise for r in rows_old)
    august, b, a, saving = transfer
    ga = sum(r.z @ r.z.T for r in august)
    da = sum(r.noise for r in august)
    cost = b @ da @ b - a @ da @ a
    print("saving %.9f costs %.9f %.9f" % (saving, *cost))
    if cost.sum() > 0:
        zero = saving/cost.sum()
        print("common zero m %.6f positive definite" % (1000*np.sqrt(zero)),
              bool(np.linalg.eigvalsh(ga-zero*da.sum(axis=0))[0] > 0))
    print("scale, minimum saving, August valid, pooled lower, pooled attained")
    for name, v in scales.items():
        minimum = min(saving - cost @ (v * mask) for mask in ((0, 0), (0, 1), (1, 0), (1, 1)))
        valid = np.linalg.eigvalsh(ga - np.einsum("i,ijk->jk", v, da))[0] > 0
        limits = bound(g, d, v)
        print(name, "%.9f" % minimum, bool(valid),
              "unresolved" if limits is None else "%.9f %.9f" % limits[:2])
    steps = [(distance(p, q)**2, w, p, q) for w, fixes in tracks.items() if w not in PAIR
             for p, q in zip(fixes, fixes[1:]) if p.tag == q.tag and q.t-p.t <= 300
             and p.quality == q.quality == 0]
    totals = Counter()
    for size, w, _, _ in steps:
        totals[w] += size
    largest, name, p, q = max(steps)
    kept = filtered(tracks[name])
    print("5 satellites, largest animal %s share %.9f" %
          (max(totals, key=totals.get), max(totals.values())/sum(totals.values())))
    print("largest step among", len(steps), "on", name, "share %.9f" %
          (largest/sum(totals.values())), "endpoints removed", int(p not in kept) + int(q not in kept))


if __name__ == "__main__":
    synthetic()
    raw = load(*sys.argv[1:])
    transfer = forward(project(raw))
    tracks = project(raw, old=True)
    scales = {}
    scales["pair"] = budgets(tracks, True, scales)
    scales["others"] = budgets(tracks, False, scales)
    original = retrospective(tracks, scales["others"])
    if transfer is not None:
        stress(tracks, original, transfer, scales)
