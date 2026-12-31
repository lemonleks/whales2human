"""T-368. Move repeat buzzes while preserving every forecast opportunity."""
import argparse
import csv
import hashlib
import runpy
import warnings
from collections import Counter
from dataclasses import dataclass, replace
from itertools import chain, groupby, product
from pathlib import Path

import numpy as np
import rdata

ROOT = Path(__file__).resolve().parents[1]
P = runpy.run_path(str(ROOT / "buzz-direction/score.py"))
PAIRS = P["LATE"]
REFERENCE = ROOT / "buzz-key/reference.csv"
EPS = 1e-10


def read(path):
    assert hashlib.sha256(REFERENCE.read_bytes()).hexdigest() == (
        "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == P["FILES"][1][1]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        obj = rdata.read_rda(path)
    m = obj["mtab"].copy()
    m["base"] = obj["fitBool_baseline"]
    m["fix"] = False
    with REFERENCE.open() as f:
        for entry in csv.DictReader(f):
            if int(entry["add_starts_per_row"]):
                rows = m.iloc[int(entry["first_row"])-1:int(entry["last_row"])]
                assert (rows.ind == entry["deployment"]).all() and (rows.BUZZ_pres == 0).all()
                m.loc[rows.index, "fix"] = True

    original, repaired, excluded = {}, {}, {}
    for name in chain.from_iterable(PAIRS.values()):
        h = m[m.ind == "sw19_" + name].sort_values("datetime")
        ticks = h.datetime.to_numpy(float) * 10
        t = np.rint(ticks).astype(int)
        assert max(abs(ticks - t)) < 1e-4 and np.all(np.diff(t) == 600)
        assert h.BUZZ_pres.dropna().isin([0, 1]).all()
        tag = P["Tag"](t, h.index.to_numpy(int), h.base.fillna(False).to_numpy(bool),
                       *(h[k].to_numpy(float, na_value=np.nan)
                         for k in ("depth_first", "fluken", "BUZZ_pres")), None)
        fix = h.fix.to_numpy(bool)
        assert fix.sum() == {"244a": 140, "255b": 117}.get(name, 0)
        mask = tag.base.copy()
        edges = np.flatnonzero(np.diff(np.r_[False, ~(tag.z < 15), False]))
        for start, stop in edges.reshape(-1, 2):
            if fix[start:stop].sum() >= 5:
                mask[start:stop] = False
        if fix.any():
            print(name, "filled", fix.sum(), "excluded baseline", sum(mask != tag.base))
        original[name] = tag
        repaired[name] = replace(tag, mark=np.where(fix, 1., tag.mark))
        excluded[name] = replace(tag, base=mask)
    return original, repaired, excluded


@dataclass
class Row:
    a: str
    b: str
    j: int
    ra: int
    rb: int
    lag: float
    x: int
    y: int
    own: tuple
    both: tuple


def check_cutoff(tag, edge, expected):
    changed = tag.mark.copy()
    future = changed[edge:]
    np.subtract(1., future, out=future, where=np.isfinite(future))
    changed[edge] = 1
    motion, flags = P["history"](replace(tag, mark=changed), edge)
    assert motion == expected[0] and np.array_equal(flags, expected[1])


def screen(a, b, tags, counts):
    """Candidates keyed by A bin, including those failing only A's two-bin gate."""
    A, B = tags[a], tags[b]
    candidates, rows = {}, []
    for i, t in enumerate(B.t):
        hb = P["history"](B, i)
        if hb is None:
            counts["B history"] += 1
            continue
        motion, flags = hb
        if motion[0] < 20 or flags[-3:].any():
            counts["shallow" if motion[0] < 20 else "recent B"] += 1
            continue
        j = A.before(t, 300)
        ha = P["history"](A, j+1)
        if ha is None:
            counts["A history"] += 1
            continue
        features, marks = ha
        lag = (t - A.t[j] - 600) / 10
        assert 30 <= lag < 90 and j not in candidates
        x = int(marks[-1])
        recent = bool(marks[-3:-1].any())
        if B.base[i] and np.isfinite(B.mark[i]):
            candidates[j] = recent
        if not recent:
            counts["no recent A"] += 1
            continue
        check_cutoff(A, j+1, ha)
        check_cutoff(B, i, hb)
        if not B.base[i] or not np.isfinite(B.mark[i]):
            reason = "outside baseline" if not B.base[i] else "missing"
            counts[f"{reason} x={x}"] += 1
            continue
        own = (*motion, *flags[:2])
        both = (*own, *features, *marks[:-1], abs(motion[0] - features[0]), lag)
        rows.append(Row(a, b, j, A.row[j], B.row[i], lag, x, int(B.mark[i]), own, both))
        counts["scored"] += 1
    assert {r.j for r in rows} == {j for j, ok in candidates.items() if ok}
    return rows, candidates


def rotate(mark, runs, gates, counts, details):
    """Keep offsets if all originally scorable and unscorable targets stay so."""
    owner, choices = {}, {}
    for block in runs:
        start, stop = block[0].j, block[-1].j + 1
        actual = mark[start:stop]
        counts["runs"] += 1
        counts["mixed"] += int(len(set(actual)) > 1)
        counts["mixed returns"] += int(len(set(actual)) > 1 and block[-1].y)
        kept = []
        for offset in range(len(block)):
            moved = np.roll(actual, -offset)
            proposal = mark.copy()
            proposal[start:stop] = moved
            # A changed bit can affect the gate one or two bins later.
            bad = [j for j in range(start+1, stop+2)
                   if j in gates and proposal[j-2:j].any() != gates[j]]
            changed = not np.array_equal(actual, moved)
            counts["changed"] += int(changed)
            if bad:
                counts["rejected"] += 1
                assert changed
                if details:
                    print("reject", block[0].a, block[0].ra, "left", offset,
                          "lost/gained relative to first A bin",
                          [(k-start, "lost" if gates[k] else "gained") for k in bad])
            else:
                kept.append(moved)
        assert kept
        choices[start] = kept
        for r in block:
            owner[r.j] = start
            if r.y and any(bits[r.j-start] != r.x for bits in kept):
                counts["movable returns"] += 1
        if details:
            print("run", block[0].b, block[0].rb, block[-1].rb,
                  "".join(str(r.x) for r in block), len(kept), "of", len(block))
    for j in gates:
        assert len({owner[k] for k in (j-2, j-1) if k in owner}) <= 1
    return owner, choices


def controls(rows, mark, gates, counts, details):
    runs = [[row for _, row in group]
            for _, group in groupby(enumerate(rows), lambda p: p[1].j - p[0])]
    owner, choices = rotate(mark, runs, gates, counts, details)
    for block in runs:
        fraction = np.mean([r.x for r in block])
        for r in block:
            j = r.j
            # Only offsets touching this five-minute history affect this score.
            starts = sorted({owner[k] for k in range(j-4, j+1) if k in owner})
            variants = []
            for combo in product(*(choices[s] for s in starts)):
                by_start = dict(zip(starts, combo))
                bits = [by_start[owner[k]][k-owner[k]] if k in owner else mark[k]
                        for k in range(j-4, j+1)]
                assert any(bits[-3:-1])
                context = (*r.both[:-6], *bits[:-1], *r.both[-2:])
                variants.append(replace(r, x=int(bits[-1]), both=context))
            assert variants[0] == r
            yield fraction, variants


def numbers(values):
    return " ".join(f"{x:.10f}" for x in values)


def score(train, test, controls_by_row, details):
    """Offsets have equal weight within runs. Minutes have equal weight within pair."""
    fractions, variants = zip(*controls_by_row)
    flat = list(chain.from_iterable(variants))
    first = np.cumsum([0] + [len(v) for v in variants[:-1]])

    def average(values):
        return np.add.reduceat(values, first) / np.array([len(v) for v in variants])

    y = np.array([r.y for r in flat])
    x = np.array([r.x for r in flat])
    base = P["forecast"](train, flat, "both", "y")
    q = P["logistic"](P["forecast"](train, flat, "both", "x"))
    full = base + P["BETA"] * (x - q)
    loss = P["loss"]
    c, f = loss(y, base), loss(y, full)
    own = P["forecast"](train, test, "own", "y")
    h = loss(y[first], own)
    assert [flat[k] for k in first] == test

    def fixed(rate):
        # With context frozen the two possible scores need only the repeat fraction.
        def gain(flag):
            return c[first] - loss(y[first], base[first] + P["BETA"] * (flag - q[first]))
        return rate * gain(1) + (1-rate) * gain(0)

    moved = average(c - f)
    observed = (c - f)[first]
    columns = np.column_stack((h, c[first], f[first], observed, fixed(np.array(fractions)),
                               fixed(average(x)), moved, observed - moved))
    if details:
        for r, values in zip(test, columns):
            print("row", r.a, r.ra, r.b, r.rb, r.lag, r.x, r.y, numbers(values))
    print("  F wins/ties/losses vs C", sum(observed > EPS), sum(abs(observed) <= EPS),
          sum(observed < -EPS), "moved C/F", numbers([average(c).mean(), average(f).mean()]))
    return columns.mean(axis=0)


def replay(name, tags, details, shift=0):
    print(f"\n{name} right clock shift (s) {shift}")
    tags = tags.copy()
    samples, gates = {}, {}
    screen_totals = Counter()
    for pair, (left, right) in PAIRS.items():
        tags[right] = replace(tags[right], t=tags[right].t + 10 * shift)
        samples[pair] = []
        counts = Counter()
        for a, b in ((left, right), (right, left)):
            rows, gates[a] = screen(a, b, tags, counts)
            samples[pair].extend(rows)
        assert sum(counts.values()) == len(tags[left].t) + len(tags[right].t)
        print(pair, "screen", dict(counts))
        screen_totals.update(counts)
    print("all", dict(screen_totals))
    keys = sorted((r.ra, r.rb) for r in chain.from_iterable(samples.values()))
    assert len(keys) == len(set(keys))
    print("A,B row digest", hashlib.sha256("".join(f"{a},{b}\n" for a, b in keys).encode()).hexdigest())
    print("H C F G fixed-all fixed-kept rebuilt D")
    totals = Counter()
    results = []
    for pair, test in samples.items():
        train = [r for group in samples if group != pair for r in samples[group]]
        stats = Counter()
        rates = [f"{sum(r.y for r in test if r.x == flag)}/{sum(r.x == flag for r in test)}"
                 for flag in (1, 0)]
        print(pair, "returns after repeat/zero", *rates)
        if len({r.x for r in test}) < 2 or not any(r.y for r in test):
            print("UNRESOLVED support")
            return
        stats.update(minutes=len(test), starts=sum(r.y for r in test), hits=sum(r.x*r.y for r in test))
        print("  lag", min(r.lag for r in test), max(r.lag for r in test))
        moved = [item for a, group in groupby(test, lambda r: r.a)
                 for item in controls(list(group), tags[a].mark, gates[a], stats, details)]
        print(" ", dict(stats))
        totals.update(stats)
        values = score(train, test, moved, details)
        print(pair, numbers(values))
        results.append(values)
    print("all", dict(totals))
    if name == "repaired" and not shift:
        assert [totals[k] for k in ("minutes", "starts", "runs", "mixed")] == [392, 60, 113, 52]
    means = np.mean(results, axis=0)
    print("equal pairs", numbers(means))
    h, c, f, g = means[:4]
    print("percent saved vs C", f"{100*g/c:.5f}")
    without = (np.sum(results, axis=0) - results) / 3
    for pair, row in zip(PAIRS, without):
        print("omit", pair, numbers(row))
    if not totals["movable returns"]:
        print("UNRESOLVED placement")
    elif (h-f > EPS and g > EPS and g >= .01*c-EPS
          and sum(row[-1] > EPS for row in results) >= 3 and min(without[:, -1]) > EPS):
        print("PASS")
    else:
        print("FAIL")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    original, repaired, excluded = read(args.file)
    replay("repaired", repaired, args.details)
    replay("original", original, args.details)
    replay("excluded", excluded, args.details)
    for delta in (-15, 15):
        replay("repaired", repaired, args.details, delta)
