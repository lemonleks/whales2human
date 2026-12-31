"""T-175 depth contrast. Paths: original, filled and dropped S160W."""

import gzip
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from math import isfinite, nan
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import numpy as np
import rdata

PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
DIGESTS = {
    "original": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "filled": "7f983232abec47c58dae43f6fb5e2f0de32cc4f7bc5e0839524c26981a3c9a98",
    "dropped": "399ad136c73bf8aed0c2b4cdf18fd929901e138c57f1ecc91d46eeb655064d58",
}


class Minute(NamedTuple):
    row: int
    z: float
    strokes: float
    mark: float
    base: bool

    def covered(self):
        return self.base and self.mark in (0, 1)


def load(path, version):
    raw = Path(path).read_bytes()
    if (
        hashlib.sha256(raw if version == "original" else gzip.decompress(raw)).hexdigest()
        != DIGESTS[version]
    ):
        raise ValueError(f"wrong {version} input")
    d = rdata.read_rda(path)
    tags = {k: {} for pair in PAIRS for k in pair}
    for i, r in enumerate(d["mtab"].itertuples(), 1):
        key = r.ind.removeprefix("sw19_")
        if key in tags:
            t = round(r.datetime * 10)
            assert t not in tags[key]
            tags[key][t] = Minute(
                i, r.depth_first, r.fluken, r.BUZZ_pres, bool(d["fitBool_baseline"][i - 1])
            )
    for tag in tags.values():
        assert max(tag) - min(tag) == 600 * (len(tag) - 1)
        first = min(tag)
        assert all((t - first) % 600 == 0 for t in tag)
    return tags


def history(tag, end, size):
    rows = [tag.get(t) for t in range(end - 600 * size, end, 600)]
    if all(r and r.covered() and isfinite(r.z) and isfinite(r.strokes) for r in rows):
        return rows


def signal(a, depths, offset=0):
    gaps = [abs(r.z + offset - z) for r, z in zip(a, depths, strict=True)]
    means, excess = [], []
    for i in (0, 3):
        means.append(fmean(gaps[i : i + 3]))
        excess.append(fmean(gaps[j] for j in range(i, i + 3) if a[j].mark) - means[-1])
    x = excess[1] - excess[0]
    return (1 if x > 1e-8 else -1 if x < -1e-8 else 0), means


def features(b, now, a, depths):
    sign, gaps = signal(a, depths)
    own = [
        now / 200,
        *(r.mark for r in b),
        (now - b[-1].z) / 50,
        (b[-1].z - b[-2].z) / 50,
        b[-1].strokes / 5,
        b[-2].strokes / 5,
    ]
    context = own + [
        a[-1].z / 200,
        a[-1].strokes / 5,
        sum(r.mark for r in a[:3]),
        sum(r.mark for r in a[3:]),
        a[-1].mark,
        gaps[0] / 100,
        gaps[1] / 100,
    ]
    for z in ([r.z for r in a], depths):
        context.append((fmean(z[3:]) - fmean(z[:3])) / 50)
    return own, context, sign


@dataclass
class Case:
    group: str
    tag: str
    row: int
    donor: int
    lead: float
    climbing: bool
    own: list
    context: list
    sign: int
    y: int
    move: int | None
    shifts: list
    earlier: list


def cases(group, tag, b, a, lag, counts, cutoff=None):
    pool = {}
    for u in a:
        h = history(a, u + 600, 6)
        if h and any(r.mark for r in h[:3]) and any(r.mark for r in h[3:]):
            pool[u + 600] = h
    origin = min(a)
    for t in b if cutoff is None else [cutoff]:
        now = b[t]
        past = history(b, t, 9)
        if not past or not isfinite(now.z):
            counts["B history"] += 1
            continue
        if not past[-1].mark:
            counts["no recent B"] += 1
            continue
        end = origin + (t - 900 - lag - origin) // 600 * 600
        if end not in pool:
            counts["A marks" if history(a, end, 6) else "A history"] += 1
            continue
        donor = pool[end]
        # Round each A start up to B's grid. The last must precede t.
        last = t - (t - (end + lag - 600)) // 600 * 600
        assert t - 5400 <= last - 3000 and last < t
        depths = [b[u].z for u in range(last - 3000, last + 1, 600)]
        own, context, sign = features(past, now.z, donor, depths)
        follow = [now, b.get(t + 600)]
        if not all(r and r.covered() for r in follow):
            counts[f"unknown {sign}"] += 1
            continue
        y = int(not any(r.mark for r in follow))
        after = b.get(t + 1200)
        move = None
        if y and after and after.base and isfinite(after.z):
            move = int(abs(after.z - now.z) >= 50)
        shifts, earlier = [], []
        for u, other in pool.items():
            offset = donor[-1].z - other[-1].z
            if abs(end - u) >= 3600 and abs(offset) <= 50:
                fake, _ = signal(other, depths, offset)
                shifts.append(fake)
                if u < end:
                    earlier.append(fake)
        counts[f"known {sign}"] += 1
        yield Case(
            group,
            tag,
            now.row,
            donor[-1].row,
            (t - end - lag) / 10,
            past[-1].z - now.z >= 50,
            own,
            context,
            sign,
            y,
            move,
            shifts,
            earlier,
        )


def forecast(test, train):
    y = np.array([c.y for c in train])
    signs = np.array([c.sign for c in train])

    def nearest(key):
        x = np.array([getattr(c, key) for c in train])
        dist = np.abs(x - getattr(test, key)).sum(axis=1)
        return dist.argsort(kind="stable")[:25]

    h = y[nearest("own")].mean()
    ix = nearest("context")
    p, avg = y[ix].mean(), signs[ix].mean()

    def update(s):
        return min(1.0, max(0.0, p + 0.1 * (s - avg)))

    return [h, p, update(test.sign), 0.0, 1.0, y.mean()], update


def losses(c, train):
    probs, update = forecast(c, train)
    out = [(p - c.y) ** 2 for p in probs]
    for donors in (c.shifts, c.earlier):
        out.extend(
            [out[1], out[2], fmean((update(s) - c.y) ** 2 for s in donors)] if donors else [nan] * 3
        )
    return probs, out


def average(rows):
    result = []
    for values in zip(*rows):
        col = [x for x in values if isfinite(x)]
        result.append(fmean(col) if col else nan)
    return result


def cutoff_check(tags, records):
    """Remove future A, replace B from cutoff by the opposite outcome."""
    n = 0
    for a, b in PAIRS:
        for sender, receiver in ((a, b), (b, a)):
            for t, r in tags[receiver].items():
                if r.row not in records:
                    continue
                case, probs, _ = records[r.row]
                a_past = {u: m for u, m in tags[sender].items() if u + 600 <= t - 900}
                b_past = {u: m for u, m in tags[receiver].items() if u < t}
                b_past[t] = Minute(r.row, r.z, nan, case.y, True)
                b_past[t + 600] = Minute(0, nan, nan, case.y, True)
                (changed,) = cases(case.group, receiver, b_past, a_past, 0, Counter(), t)
                train = sorted(
                    (c for c, _, _ in records.values() if c.group != case.group), key=lambda c: c.row
                )
                assert changed.y != case.y and forecast(changed, train)[0] == probs
                assert (changed.donor, changed.sign) == (case.donor, case.sign)
                n += 1
    print("unchanged at cutoff", n)


def row(label, values):
    print(label, *(f"{v:.7f}" for v in values))


def run(tags, lag=0, detail=False):
    totals, groups, records = [], [], {}
    print("pair n gaps matched earlier H C F zero one train Cmatch Fmatch shifted Cpast Fpast past")
    for left, right in PAIRS:
        count = Counter()
        data = []
        for b, a in [(left, right), (right, left)]:
            data.extend(cases(left[:3], b, tags[b], tags[a], lag, count))
        print(left, sum(count.values()), dict(sorted(count.items())))
        groups.append(data)
    for pair, data in zip(PAIRS, groups):
        train = sorted((c for g in groups if g is not data for c in g), key=lambda c: c.row)
        if len(train) < 25 or not data:
            print("unsupported", pair, len(data), len(train))
            continue
        scores = []
        for c in data:
            probs, errors = losses(c, train)
            scores.append(errors)
            records[c.row] = (c, probs, errors)
        totals.append(average(scores))
        print(
            pair[0][:3],
            len(data),
            sum(c.y for c in data),
            sum(bool(c.shifts) for c in data),
            sum(bool(c.earlier) for c in data),
            end=" ",
        )
        row("", totals[-1])
    row("equal", average(totals))
    gains = [r[1] - r[2] for r in totals]
    row("omit each C-F", [fmean(gains[:i] + gains[i + 1 :]) for i in range(len(gains))])
    values = list(records.values())
    for s in (-1, 0, 1):
        cs = [c for c, _, _ in values if c.sign == s]
        print("sign", s, "gaps/n", sum(c.y for c in cs), len(cs))
    print("lead seconds", min(c.lead for c, _, _ in values), max(c.lead for c, _, _ in values))
    print("displacement among gaps", Counter(c.move for c, _, _ in values if c.y))
    for climb in (True, False):
        parts = [
            [e[1] - e[2] for c, _, e in values if c.group == k[:3] and c.climbing == climb]
            for k, _ in PAIRS
        ]
        row(f"climb={climb} n={[len(p) for p in parts]} gains", [fmean(p) if p else nan for p in parts])
    if detail:
        print("B tag, B row, A row, sign, gap, movement, H C F, misses (HCF)")
        for c, p, _ in values:
            misses = "".join(k for k, v in zip("HCF", p) if (v >= 0.5) != c.y)
            print(
                c.tag, c.row, c.donor, c.sign, c.y, c.move, *(f"{v:.3f}" for v in p[:3]), misses or "-"
            )
    return records


if __name__ == "__main__":
    paths = dict(zip(DIGESTS, sys.argv[1:], strict=True))
    for mode in ("filled", "dropped", "original"):
        tags = load(paths[mode], mode)
        print(mode)
        ref = run(tags, detail=mode == "filled")
        if mode == "filled":
            cutoff_check(tags, ref)
            for lag in (-150, 150):
                print("A shift seconds", lag / 10)
                alt = run(tags, lag)
                common = ref.keys() & alt.keys()
                print(
                    "lost added different-sign",
                    len(ref) - len(common),
                    len(alt) - len(common),
                    sum(ref[i][0].sign != alt[i][0].sign for i in common),
                )
