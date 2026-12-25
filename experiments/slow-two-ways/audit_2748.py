#!/usr/bin/env python3
"""Descriptive audit of whales2human #2748. Python 3.10+ standard library.

Run from a checkout of DenisSergeevitch/whales2human with the T-2038 tables:
    python3 -I audit_2748.py experiments/slow-listeners

Reference: https://github.com/DenisSergeevitch/whales2human/pull/2748
Plan v4 and test.txt at lari4/whales2human commit 58839cc37a85207623376ebadf02f34de421ec80.
Credit for the nine derived tables: @abarsegov, T-2038, AEON (S-AEONL).
Data: University of New Hampshire and JASCO Applied Sciences, NOAA NCEI.
Only reads local CSVs with the hashes from the plan. No network or file writes.

Post hoc on data with known outcomes. This changes no rule or verdict.
A is split into N (absolute net change) and C (two sides of the offset
within each onset). N and C keep A's denominator. Individual listeners
are recorded directions, not animal IDs. Mixed signs do not require
second-by-second synchrony. For B and H only, require separation >=30 deg.
The order checks count possible variation under explicit constraints,
without assigning probabilities to alternative orderings or scoring a test.
The final simulation evaluates the MORE gate under trace swaps on rotated data.
R is a single design candidate chosen after the A stress test. Only run R on
rotated bouts. It is not a new verdict on the recordings.
"""

import argparse
import csv
import hashlib
import itertools
import random
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from statistics import mean

DIGESTS = """878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4  2022-bouts.csv
01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4  2022-listeners.csv
22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0  2022-recordings.csv
173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b  2023-bouts.csv
43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919  2023-listeners.csv
fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d  2023-recordings.csv
65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31  2024-bouts.csv
9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40  2024-listeners.csv
62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9  2024-recordings.csv"""
SHA = {row.split()[1]: row.split()[0] for row in DIGESTS.splitlines()}
K = 12


def read_tables(root, years):
    def read(name):
        data = (root / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != SHA[name]:
            raise SystemExit(f"SHA-256 mismatch: {name}")
        return csv.DictReader(data.decode("utf-8").splitlines())

    length, week, groups = {}, {}, defaultdict(list)
    bouts, tracks = defaultdict(list), defaultdict(list)
    for yr in years:
        for r in read(f"{yr}-recordings.csv"):
            name = r["recording"]
            if name in length:
                raise ValueError(f"duplicate recording: {name}")
            length[name] = int(r["seconds"])
            d = re.search(r"(\d{4})(\d{2})(\d{2})T", name).groups()
            week[name] = (date(*map(int, d)) - date(1970, 1, 1)).days // 7
        for r in read(f"{yr}-bouts.csv"):
            name = r["recording"]
            if name not in bouts:
                groups[yr, length[name] < 400].append(name)
            bouts[name].append(tuple(int(Decimal(r[k]) * 100) for k in ("begin", "end")))
        for r in read(f"{yr}-listeners.csv"):
            if r["who"] == "listener":
                bearing = int(Decimal(r["bearing"]) * 10)
                active = tuple(int(c, 36) >= 2 for c in r["clicks_in_5s"])
                tracks[r["recording"]].append((bearing, active))
    return length, week, [sorted(groups[k]) for k in sorted(groups)], bouts, tracks


def eligible(seconds, bouts):
    # Times in hundredths of a second. 'Previous' includes rejected bouts.
    times = sorted(bouts)
    for j, (begin, _) in enumerate(times):
        if j and begin - times[j - 1][0] <= 9000:
            continue
        i = begin // 500
        if not (6000 <= begin <= seconds * 100 - 6000 and i >= 37 and 5 * (i + 13) <= seconds):
            continue
        if any(k != j and a // 500 < i and b // 500 >= i - 37
               for k, (a, b) in enumerate(times)):
            continue
        yield i


def windows(active, i):
    return active[i-25:i-13], active[i-12:i], active[i+1:i+13]


def split(changes):
    gross = sum(map(abs, changes))
    net = abs(sum(changes))
    return gross, net, gross - net


def histogram_change(lines):
    counts = [tuple(map(sum, row)) for _, row in lines]
    old = split([b - e for e, b, a in counts])
    new = split([a - b for e, b, a in counts])
    return old, new


def mask(seq):
    return sum(int(x) << k for k, x in enumerate(seq))


def switches(x, y):
    # Bits for 10 and 01. Count adjacent changes, without wrapping at the ends.
    left, right = x & ~y, y & ~x
    return ((left << 1) & right).bit_count() + ((right << 1) & left).bit_count()


def run_profile(x):
    # Including the first and last run. No wraparound.
    runs = itertools.groupby((x >> i) & 1 for i in range(K))
    return tuple(sorted((bit, len(list(run))) for bit, run in runs))


PATTERNS = defaultdict(list)
for pattern in range(1 << K):
    PATTERNS[run_profile(pattern)].append(pattern)


@lru_cache(maxsize=None)
def run_bounds(profile1, profile2, both):
    values = [switches(x, y)
              for x in PATTERNS[profile1] for y in PATTERNS[profile2]
              if (x & y).bit_count() == both]
    return min(values), max(values)


def pair_window(x, y):
    a, b = mask(x), mask(y)
    p, q, n = sum(x), sum(y), (a & b).bit_count()
    u, v = p - n, q - n  # how many 10 and 01 states
    # Fixed four-state counts. Minimum is 1 only when all bins are exclusive
    # and both exclusive states occur. Maximum alternates until one runs out.
    lower = int(u > 0 and v > 0 and u + v == K)
    upper = 2 * min(u, v) - int(u == v and u > 0)
    lo, hi = run_bounds(run_profile(a), run_profile(b), n)
    h = switches(a, b)
    assert lower <= lo <= h <= hi <= upper
    return n, p * q, h, int(lower < upper), int(lo < hi)


def event(lines):
    old, new = histogram_change(lines)
    dg, dn, dc = (a - b for a, b in zip(new, old))
    assert dg == dn + dc
    row = Counter(cases=len(lines), A=dg, N=dn, C=dc, G0=old[0], G1=new[0],
                  N0=old[1], N1=new[1], C0=old[2], C1=new[2])
    if len(lines) >= 2:
        row["multi"] = 1
        row["mixed0"], row["mixed1"] = int(old[2] > 0), int(new[2] > 0)
        row["mixed_both"] = int(old[2] > 0 and new[2] > 0)
    for (angle1, x), (angle2, y) in itertools.combinations(lines, 2):
        if abs((angle1 - angle2 + 1800) % 3600 - 1800) < 300:
            continue
        row["pairs"] += 1
        row["live"] += int(min(sum(x[1]), sum(y[1])) >= 3)
        n0, pq0, h0, free0, runs0 = pair_window(x[1], y[1])
        n1, pq1, h1, free1, runs1 = pair_window(x[2], y[2])
        row["raw0"] += n0
        row["raw1"] += n1
        row["pq0"] += pq0
        row["pq1"] += pq1
        row["raw"] += n1 - n0
        row["expected"] += pq1 - pq0
        row["B"] += K * (n1 - n0) - (pq1 - pq0)
        row["H0"] += h0
        row["H1"] += h1
        row["H"] += h1 - h0
        row["H_gain"] += max(0, h1 - h0)
        row["H_loss"] += max(0, h0 - h1)
        category = ("up" if h1 > h0 else "down" if h1 < h0 else
                    "same_positive" if h0 else "zero_zero")
        row[category] += 1
        for key, old, new in (("states", free0, free1), ("runs", runs0, runs1)):
            row[key + "0"] += old
            row[key + "1"] += new
            row[key + "_either"] += int(old or new)
            row[key + "_both"] += int(old and new)
    return row


METRICS = {
    "A": ("cases", K), "N": ("cases", K), "C": ("cases", K),
    "B": ("pairs", K), "raw": ("pairs", 1), "expected": ("pairs", K),
    "H": ("pairs", 1)
}


def middle(values):
    ordered = sorted(values)
    cut = len(ordered) // 40
    return ordered[cut], ordered[-1 - cut]


def week_interval(rows, key):
    weight, scale = METRICS[key]
    blocks = defaultdict(Counter)
    for w, row in rows:
        if row[weight]:
            blocks[w].update(row)
    data = [(v[key], scale * v[weight]) for _, v in sorted(blocks.items())]
    size = len(data)
    rng = random.Random(0)
    draws = []
    for _ in range(4000):
        total = count = 0
        for _ in range(size):
            v, n = data[rng.randrange(size)]
            total += v
            count += n
        draws.append(total / count)
    return middle(draws)


def scores(total):
    return {k: total[k] / (scale * total[weight]) for k, (weight, scale) in METRICS.items()}


def totals(rows):
    out = Counter()
    for _, row in rows:
        out.update(row)  # addition of two Counters with + would drop negative values
    return out


def describe(rows):
    t = totals(rows)
    print("Eligible beginnings:", len(rows))
    for k in ("cases", "multi", "pairs", "live", "states_either", "runs_either", "runs_both"):
        blocks = [w for w, r in rows if r[k]]
        print(f"{k:16} {t[k]:4} at {len(blocks):3} beginnings in {len(set(blocks)):2} weeks")
    for k in ("G", "N", "C", "mixed", "raw", "pq", "H", "states", "runs"):
        print(f"{k:16} {t[k+'0']:4} -> {t[k+'1']:4}")
    for k in ("mixed_both", "zero_zero", "same_positive", "up", "down", "H_gain", "H_loss",
              "states_both", "runs_both"):
        print(f"{k:16} {t[k]:4}")
    print("G, N, C and mixed compare earlier->before with before->after.")
    print("raw (joint steps), pq (product of margins), H (switches), states and runs compare before with after.")
    print("states and runs count pair-windows where H can vary. runs adds fixed run lengths.")
    print("Neither is a reference distribution or a test of animal behaviour.")
    print("Score, week bootstrap 95% interval, rotation mean and central 95% range")
    return t


# Published checks. Scales are fractions for A, steps for B and counts for H.
BENCHMARK = {
    "A": (-0.012411347517730497, -0.03212468193384224, 0.005084325396825397,
          -0.0018560469217946472, -0.023338824821526633, 0.01669570267131243),
    "B": (0.042421193829644536, -0.004911591355599214, 0.09402852049910873,
          0.0022181725404836435, -0.05217551622418879, 0.05593607305936073),
    "H": (0, -0.051181102362204724, 0.04591836734693878,
          -0.001561362512162942, -0.058823529411764705, 0.056433408577878104)
}


def audit(root, years):
    print("\nSeasons", *years)
    length, week, groups, bouts, tracks = read_tables(root, years)

    @lru_cache(maxsize=None)
    def get(name, i):
        return event([(angle, windows(active, i)) for angle, active in tracks[name]])

    @lru_cache(maxsize=None)
    def steps(seconds, source):
        return tuple(eligible(seconds, bouts[source]))

    def rows(seed=None):
        rng = random.Random(seed) if seed is not None else None
        for group in groups:
            n = len(group)
            if rng is not None and n == 1:
                continue
            shift = rng.randrange(1, n) if rng is not None else 0
            for j, name in enumerate(group):
                origin = group[(j + shift) % n]
                for i in steps(length[name], origin):
                    yield week[name], get(name, i)

    observed = list(rows())
    t = describe(observed)
    rotations = [scores(totals(rows(seed))) for seed in range(500)]
    for key, observed_value in scores(t).items():
        values = [r[key] for r in rotations]
        output = (observed_value, *week_interval(observed, key), mean(values), *middle(values))
        print(f"{key:9}", " ".join(f"{z:+.7f}" for z in output))
        if years == (2022, 2024) and key in BENCHMARK:
            if max(abs(x - y) for x, y in zip(output, BENCHMARK[key])) > 1e-12:
                raise ValueError(f"{key} does not match test.txt")
    if years == (2022, 2024):
        if (len(observed), t["cases"], t["pairs"], t["live"]) != (275, 611, 497, 85):
            raise ValueError("Counts differ from test.txt")
        print("A, B and H match test.txt (scores, intervals and rotation summaries).")


@lru_cache(maxsize=None)
def draws(size):
    rng = random.Random(0)
    return [tuple(rng.randrange(size) for _ in range(size)) for _ in range(4000)]


def more(weeks, cases, threshold, scale=K):
    """The MORE direction of v4 only. Its null check passed in test.txt.

    With positive denominators, the 101st sorted bootstrap score is positive
    iff at most 100 bootstrap numerators are <= 0. No floating-point cutoffs.
    """
    v = [weeks[w] for w in sorted(weeks)]
    total = sum(v)
    if cases < 200 or len(v) < 12:
        raise ValueError("too few cases or weeks")
    if total <= max(v) or Fraction(total, scale * cases) <= threshold:
        return False
    failures = 0
    for sample in draws(len(v)):
        if sum(v[i] for i in sample) <= 0:
            failures += 1
            if failures > 100:
                return False
    return True


def overtakes(x0, y0, x1, y1):
    """Both change in opposite directions and the less active becomes more active."""
    return ((x0 > y0 and x1 < y1 and x1 < x0 and y1 > y0) or
            (x0 < y0 and x1 > y1 and x1 > x0 and y1 < y0))


def reversal_delta(counts, pairs, after):
    """Only evaluated on rotated bouts. Each direction has one timeline per onset."""
    result = 0
    for j, k in pairs:
        e, x, _, _ = counts[j]
        f, y, _, _ = counts[k]
        result += overtakes(x, y, after[j], after[k]) - overtakes(e, f, x, y)
    return result


def stress_test(root):
    """Simulated sensitivity on rotations only, preserving the original A rule.

    For a swap, choose at most one pair at each eligible onset, uniformly among
    all pairs >=30 degrees apart without selecting on its before or after state.
    Exchange the entire after-minute binary traces. Their per-bin total stays
    fixed. Equal count traces may change order while leaving A unchanged.
    Swapping two direction labels can produce the same observations.
    """
    length, week, groups, bouts, tracks = read_tables(root, (2022, 2024))

    @lru_cache(maxsize=None)
    def intervals(seconds, source):
        return tuple(eligible(seconds, bouts[source]))

    @lru_cache(maxsize=None)
    def data(name, i):
        rows = [(ang, windows(v, i)) for ang, v in tracks[name]]
        counts = tuple((sum(e), sum(b), sum(a), mask(a)) for _, (e, b, a) in rows)
        pairs = tuple((j, k) for j, k in itertools.combinations(range(len(rows)), 2)
                      if abs((rows[j][0] - rows[k][0] + 1800) % 3600 - 1800) >= 300)
        base = sum(abs(a - b) - abs(b - e) for e, b, a, _ in counts)
        return week[name], counts, pairs, base

    def trial(seed):
        rng = random.Random(seed)
        assignment = {}
        for group in groups:
            n = len(group)
            if n > 1:
                k = rng.randrange(1, n)
                assignment.update((name, group[(j + k) % n]) for j, name in enumerate(group))
        return [data(name, i) for name, origin in sorted(assignment.items()) if tracks[name]
                for i in intervals(length[name], origin)]

    def score(events):
        return Fraction(sum(row[-1] for row in events), K * sum(len(r[1]) for r in events))

    def check_reversals(events):
        by_week = Counter()
        n = 0
        for w, counts, pairs, _ in events:
            if pairs:
                by_week[w] += reversal_delta(counts, pairs, [row[2] for row in counts])
                n += len(pairs)
        return by_week, n

    reference_a, reference_r = [], []
    for seed in range(500, 1000):
        events = trial(seed)
        reference_a.append(score(events))
        blocks, n = check_reversals(events)
        reference_r.append(Fraction(sum(blocks.values()), n))
    threshold = middle(reference_a)[1]
    threshold_r = middle(reference_r)[1]
    print("\nRotated 2022+2024, 100 trials per setting. MORE threshold:", float(threshold))
    print("R = change in frequency of strict overtakes with opposite moves. Rotation threshold:",
          float(threshold_r))
    print("R measured only in simulations. Its screen copies the MORE conditions using pairs.")
    false_a = false_r = 0
    for seed in range(500):
        events = trial(seed)
        blocks, n = check_reversals(events)
        false_r += more(blocks, n, threshold_r, 1)
        original = Counter()
        for w, _, _, base in events:
            original[w] += base
        false_a += more(original, sum(len(row[1]) for row in events), threshold)
    print(f"No plant, rotations 0..499: A {false_a}/500, R {false_r}/500.")
    if false_a != 6:
        raise ValueError("A unaltered rotation check failed")
    print("extreme: original assignment to 0 or 12 per direction, at the stated probability.")
    print("swap: one random pair per eligible onset, at the stated probability.")
    print("Assigned = directions assigned, trace = different binary traces, count = changed counts.")
    print("All shares use all A direction-onset cases pooled across the 100 trials.")
    samples = [trial(i) for i in range(100)]
    for mode, rates in (("extreme", (10, 20)), ("swap", (0, 10, 20, 50, 100))):
        for rate in rates:
            values = []
            flagged = 0
            values_r = []
            called = assigned = changed = different = cases_all = 0
            for seed, events in enumerate(samples):
                rng = random.Random((10000 if mode == "extreme" else 20000) + seed)
                weekly = Counter()
                cases = n_pairs = 0
                reversals = Counter()
                for w, counts, pairs, baseline in events:
                    cases += len(counts)
                    weekly[w] += baseline
                    after = [item[2] for item in counts]
                    if mode == "extreme":
                        for index, (e, b, a, bits) in enumerate(counts):
                            u = rng.random()
                            if u < rate / 100:
                                replacement = 0 if u < rate / 200 else K
                                weekly[w] += abs(replacement - b) - abs(a - b)
                                after[index] = replacement
                                assigned += 1
                                changed += int(a != replacement)
                                different += int(a != replacement)
                    elif pairs:
                        u = rng.random()
                        j, k = pairs[rng.randrange(len(pairs))]
                        if u < rate / 100:
                            _, x, a, left = counts[j]
                            _, y, b, right = counts[k]
                            # Swapping entire traces is equivalent for A to swapping
                            # their two sums. All other directions retain their traces.
                            weekly[w] += abs(b-x) + abs(a-y) - abs(a-x) - abs(b-y)
                            after[j], after[k] = b, a
                            assigned += 2
                            changed += 2 * int(a != b)
                            different += 2 * int(left != right)
                    if pairs:
                        reversals[w] += reversal_delta(counts, pairs, after)
                        n_pairs += len(pairs)
                flagged += more(reversals, n_pairs, threshold_r, 1)
                values_r.append(sum(reversals.values()) / n_pairs)
                cases_all += cases
                called += more(weekly, cases, threshold)
                values.append(sum(weekly.values()) / (K * cases))
            print(f"{mode:7} {rate:3}%   A {mean(values):+.6f}    MORE {called:3}/100"
                  f"    R {mean(values_r):+.6f}    R flags {flagged:3}/100"
                  f"    assigned {assigned/cases_all:.2%}    trace {different/cases_all:.2%}"
                  f"    count {changed/cases_all:.2%} ({changed}/{cases_all})")
            check = {("extreme", 10): 54, ("extreme", 20): 99, ("swap", 0): 0}
            if called != check.get((mode, rate), called):
                raise ValueError("Failed to reproduce a control in test.txt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path("experiments/slow-listeners"))
    root = parser.parse_args().folder
    audit(root, (2023,))
    audit(root, (2022, 2024))
    stress_test(root)


if __name__ == "__main__":
    main()

