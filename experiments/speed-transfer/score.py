"""Speed transfer on a common clock per paired encounter."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise
from math import floor
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"deep-coda-gap-attribution"))
import settings as cfg
cfg.prepare_imports()
import s06


class Cue(NamedTuple):
    line: int
    start: D
    gaps: tuple

    @property
    def end(self):
        return self.start+sum(self.gaps)


class Trial(NamedTuple):
    tag: str
    line: int
    prior: int
    short: bool
    caller_tick: int
    recipient: str
    issue: D
    sign: int


def read(table, folder):
    assert sha256(table.read_bytes()).hexdigest() == cfg.S19A
    calls, depths = defaultdict(list), {}
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = cfg.csv_tag.get(r["Tag"])
            if tag and r["Focal"] == "1.0" and D(r["nClicks"]) == 5:
                gaps = tuple(D(r[f"ICI{k}"]) for k in range(1, 5))
                assert min(gaps) > 0
                calls[tag].append(Cue(i, D(r["TsTo"]), gaps))
    for tag, digest in cfg.DIGESTS.items():
        path = folder/(tag+"prh10.mat")
        assert sha256(path.read_bytes()).hexdigest() == digest
        mat = loadmat(path, variable_names=["fs", "p"])
        assert mat["fs"].item() == 10
        depths[tag] = mat["p"].ravel().astype(float)
    return calls, depths


def covered(depths, tag, i, j):
    on, off = cfg.WEAR[tag]
    return (10*on <= i <= j < min(10*off, len(depths[tag]))
            and all(j < round(x*10)-10 or i > round(y*10)+10
                    for x, y in s06.FAULTS.get(tag, []))
            and np.isfinite(depths[tag][i:j+1]).all())


def select(pair, calls, depths):
    day, a, b, offset, edge = pair
    out, counts = [], Counter()
    for c, r, sign in [(a, b, -1), (b, a, 1)]:
        valid = []
        on, off = cfg.WEAR[c]
        for q in calls[c]:
            if q.line in cfg.FLAGS:
                counts["flag"] += 1
            elif any(max(abs(x-y) for x, y in zip(q.gaps, z.gaps)) <= D(".002")
                     for z in calls[r]):
                counts["conflict"] += 1
            elif not on <= q.start < q.end < off:
                counts["wear"] += 1
            else:
                valid.append(q)
        for q in valid:
            prev = max((z for z in valid if 0 <= q.start-z.end <= 60),
                       key=lambda z: (z.end, z.line), default=None)
            if prev is None:
                counts["no_prior"] += 1
                continue
            i = floor(10*q.end)
            t = 10*(q.end+sign*D(offset)+1)
            lo, hi = floor(t)-int(10*edge), floor(t)+int(10*edge)
            if not covered(depths, c, i-104, i):
                counts["caller"] += 1
            elif not covered(depths, r, lo-104, hi):
                counts["history"] += 1
            elif not covered(depths, r, hi+1, hi+50):
                counts["followup"] += 1
            else:
                counts["used"] += 1
                out.append(Trial(c, q.line, prev.line, sum(prev.gaps)-sum(q.gaps) > D(".004"),
                                 i, r, t, sign))
    return sorted(out, key=lambda x: (x.recipient, x.issue, x.line)), counts


def clocks(rows, radius):
    # Corrections are measured in 0.1 s ticks. Include both sides and ties.
    ends = {D(-radius), D(0), D(radius)}
    for r in rows:
        for k in range(floor(r.issue)-radius, floor(r.issue)+radius+1):
            shift = (k-r.issue)*r.sign
            if abs(shift) <= radius:
                ends.add(shift)
    return sorted(ends | {(a+b)/2 for a, b in pairwise(sorted(ends))})


def losses(a, b, y, cue, rotated):
    # a and b are quarter-changes. y is the next change in recipient speed.
    d = (a-b)*.5
    residual = y-b
    slope = np.where(residual == 0, abs(a-b), -np.sign(residual)*(a-b))*cue
    return np.column_stack([abs(residual), abs(residual-d*cue), abs(residual-d),
                            abs(residual-d*(~cue)), abs(residual-d*rotated), abs(y), slope])


def panel(rows, depths, radius):
    cue = np.array([r.short for r in rows])
    tags = np.array([r.recipient for r in rows])
    rotated = cue.copy()
    for tag in set(tags):
        rotated[tags == tag] = np.roll(cue[tags == tag], 1)

    def speed(tag, t):
        p = depths[tag]
        def median(k):
            return np.median(p[k-4:k+1])
        return (median(t)-median(t-50))/5

    a, b, y = [], [], []
    for r in rows:
        a.append((speed(r.tag, r.caller_tick)-speed(r.tag, r.caller_tick-50))/4)
        j = floor(r.issue)
        v = np.array([speed(r.recipient, t+lag) for t in range(j-radius, j+radius+1)
                      for lag in (-50, 0, 50)]).reshape(-1, 3)
        b.append((v[:, 1]-v[:, 0])/4)
        y.append(v[:, 2]-v[:, 1])
    b, y = np.array(b), np.array(y)
    for shift in clocks(rows, radius):
        ticks = np.array([floor(r.issue+r.sign*shift) for r in rows])
        idx = np.arange(len(rows)), ticks-[floor(r.issue) for r in rows]+radius
        errors = losses(np.array(a), b[idx], y[idx], cue, rotated)
        first = np.r_[True, (tags[1:] != tags[:-1]) | (np.diff(ticks) >= 50)]
        start = np.flatnonzero(first)
        sizes = np.diff(np.r_[start, len(rows)])
        avg = (np.add.reduceat(errors, start)/sizes[:, None]).mean(axis=0)
        yield shift, avg, errors[first].mean(axis=0), errors, len(start)


def fmt(x):
    return " ".join(f"{v:.9f}" for v in x)


def main(table, folder):
    calls, depths = read(table, folder)
    print("MAE own half always complement rotated hold slope")
    print("contrasts half minus own always complement rotated hold, then slope")
    bounds = {}
    for pair in cfg.PAIRS:
        day = pair[0]
        rows, counts = select(pair, calls, depths)
        print(day, dict(counts), "shorter", sum(x.short for x in rows))
        if not rows:
            continue
        results = list(panel(rows, depths, int(10*pair[-1])))
        for shift, avg, first, cases, n in results:
            if not shift:
                print(day, "nominal", n, fmt(avg))
                print(day, "first", fmt(first))
                for r, values in zip(rows, cases):
                    print("case", r.tag, r.prior, r.line, int(r.short), fmt(values[:2]))
        def contrasts(avg):
            return np.r_[avg[1]-avg[[0, 2, 3, 4, 5]], avg[6]]
        v = np.array([contrasts(row[1]) for row in results])
        nominal = next(contrasts(row[1]) for row in results if row[0] == 0)
        print(day, "probes", len(v), "min", fmt(v.min(axis=0)), "max", fmt(v.max(axis=0)))
        print(day, "extreme offsets s", *(results[i][0]/10 for i in (v[:,0].argmin(), v[:,0].argmax())))
        bounds[day] = np.array([nominal, v.min(axis=0), v.max(axis=0)])
    for drop in ["none", *bounds]:
        rest = [v for d, v in bounds.items() if d != drop]
        if rest:
            for name, vec in zip(("nominal", "min", "max"), np.mean(rest, axis=0)):
                print("omit", drop, name, fmt(vec))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
