"""The yardstick: two tests aimed straight at the planted answers, on the retagged table.

  python3 -I aimed.py TABLE.csv [TABLE.csv ...]     both tests on each table
  python3 -I aimed.py TABLE.csv --null N            N made-up worlds without any link: how often does each test say yes?

time: in how many codas does the next coda of another whale start 2 to 4 s later? Chance: each whale's codas are turned as a block
      round the recording by a random amount, 499 times. Yes: more than chance, p <= .05, and so on most dates with ten or more cases.
type: whale B's last coda was of another type than A's coda. Is B's next coda, within 60 s, of A's type? Chance: the same count with
      time running backwards, where a copy cannot show. Yes: more than backwards, p <= .05 when the sign of whole dates is flipped, and
      so on most dates.
A date is the day number in the tag's name, so a day with two spellings counts once.
"""
import csv
import random
import sys
from collections import defaultdict
from itertools import product

TURNS, SEED = 499, 20261225


def read(path):
    found = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            found[r["REC"]].append((float(r["TsTo"]), r["Whale"], r["guy_coda_type"]))
    return {k: sorted(v) for k, v in found.items() if len({w for _, w, _ in v}) > 1}


def soon(rec):
    n = 0
    for i, (t, w, _) in enumerate(rec):
        u = next((u for u, x, _ in rec[i + 1:] if x != w and u > t), None)
        n += u is not None and 2 <= u - t <= 4
    return n


def taken(rec):
    """How many codas take over the type of the coda of another whale just before, where the whale's own last one was of another type."""
    last, n = {}, 0
    for i, (t, w, k) in enumerate(rec):
        b = next(((u, x, m) for u, x, m in rec[i + 1:] if x != w and u > t), None)
        last[w] = k
        if b and b[0] - t <= 60 and b[1] in last and last[b[1]] != k:
            n += b[2] == k
    return n


def back(rec):
    return sorted((-t, w, k) for t, w, k in rec)


def turn(rec, rng):
    low, high = rec[0][0], rec[-1][0] + 2
    d = {w: rng.uniform(0, high - low) for w in sorted({w for _, w, _ in rec})}
    return sorted((low + (t - low + d[w]) % (high - low), w, k) for t, w, k in rec)


def by_day(recs, f):
    v = defaultdict(int)
    for k, r in recs.items():
        v[k[2:5]] += f(r)
    return v


def time_test(recs, rng, turns=TURNS):
    real = by_day(recs, soon)
    null = [by_day(recs, lambda r: soon(turn(r, rng))) for _ in range(turns)]
    mean = {d: sum(x[d] for x in null) / turns for d in real}
    p = (1 + sum(sum(x.values()) >= sum(real.values()) for x in null)) / (turns + 1)
    counted = [d for d in real if max(real[d], mean[d]) >= 10]
    up = sum(real[d] > mean[d] for d in counted)
    return dict(real=sum(real.values()), chance=round(sum(mean.values()), 1), p=round(p, 4), dates=f"{up}/{len(counted)}", yes=p <= .05 and up > len(counted) / 2)


def type_test(recs):
    a, b = by_day(recs, taken), by_day(recs, lambda r: taken(back(r)))
    d = [a[k] - b[k] for k in a if a[k] != b[k]]
    p = sum(sum(s * x for s, x in zip(signs, d)) >= sum(d) for signs in product((1, -1), repeat=len(d))) / 2 ** len(d)
    up = sum(x > 0 for x in d)
    return dict(real=sum(a.values()), chance=sum(b.values()), p=round(p, 4), dates=f"{up}/{len(d)}", yes=sum(d) > 0 and p <= .05 and up > len(d) / 2)


if __name__ == "__main__":
    rng = random.Random(SEED)
    if "--null" in sys.argv:
        recs, n = read(sys.argv[1]), int(sys.argv[sys.argv.index("--null") + 1])
        yes = [0, 0]
        for _ in range(n):
            world = {k: turn(r, rng) for k, r in recs.items()}
            yes[0] += time_test(world, rng, 99)["yes"]
            yes[1] += type_test(world)["yes"]
        print("no link: time", yes[0], "yes, type", yes[1], "yes, of", n)
    else:
        for path in sys.argv[1:]:
            recs = read(path)
            print(path, "| time", time_test(recs, rng), "| type", type_test(recs), flush=True)
