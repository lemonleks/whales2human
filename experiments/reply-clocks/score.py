"""T-1268. Count labelled opportunities, then score only artificial times."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from functools import cache
from itertools import pairwise, product
from math import comb, lcm
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
KEY = HERE.parent / "galapagos-ocean/extensions/dominica/deployments.csv"
KEY_HASH = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"
DATA_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
END = dict(zip("sw061b sw078a sw085a sw090b sw106a sw106b sw114b sw119a sw119b".split(),
               (26800, 35570, 34230, 32455, 30625, 32145, 23360, 33440, 31590)))
TIE = Decimal(".010")


class Mark(NamedTuple):
    t: Decimal
    line: int
    length: Decimal
    label: str
    bout: str


def rows(file, digest):
    data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {file.name}")
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def runs(marks, counts):
    marks.sort()
    tied = {m.line for a, b in pairwise(marks) if b.t - a.t <= TIE for m in (a, b)}
    counts["tied"] += len(tied)
    run = []
    for m in marks:
        if run and (m.line in tied or not run[-1].length <= m.t - run[-1].t <= 10):
            if len(run) >= 4:
                yield run
            run = []
        if m.line not in tied:
            run.append(m)
    if len(run) >= 4:
        yield run


def structure(run):
    for j in range(4, len(run)):
        window = run[j-4:j+1]
        a, b = window[0].label, window[1].label
        if a == b or [r.label for r in window] != [a, b, a, b, a]:
            continue
        bout = window[0].bout
        if not bout or any(r.bout != bout for r in window):
            continue
        if j+1 == len(run) or run[j+1].bout != bout:
            return "missing"
        return "complete" if run[j+1].label == b else "other"
    return "none"


def inventory(source):
    dates = {r["tag"]: r["date"] for r in rows(KEY, KEY_HASH)}
    data = rows(source, DATA_HASH)
    assert len(data) == 3933 and len(set(dates.values())) == 14
    groups, excluded = defaultdict(list), Counter()
    for i, r in enumerate(data, 2):
        tag, label = r["Tag"], r["Whale"].strip()
        length, start = Decimal(r["Duration"]), Decimal(r["TsTo"])
        assert tag in dates and length > TIE and Decimal(r["nClicks"]) >= 2
        if not label or r["Focal"] not in ("0.0", "1.0"):
            excluded["unlabelled"] += 1
        elif tag in END and start >= END[tag]:
            excluded["release"] += 1
        else:
            groups[tag, r["REC"]].append(Mark(start, i, length, label, r["Bout"].strip()))

    names = "runs targets switches prefix complete missing other".split()
    by_tag = {tag: Counter() for tag in dates}
    for (tag, rec), marks in groups.items():
        c = by_tag[tag]
        for run in runs(marks, excluded):
            c["runs"] += 1
            c["targets"] += len(run) - 3
            c["switches"] += sum(a.label != b.label for a, b in pairwise(run[2:]))
            kind = structure(run)
            c["prefix"] += kind != "none"
            c[kind] += 1
    total = sum(by_tag.values(), Counter())
    assert tuple(total[k] for k in names[:3]) == (291, 1049, 415)
    print("S19A 3933 marks, 23 tags, exclusions", *sorted(excluded.items()))
    print("All views 291 runs, 1049 targets, 415 switches")
    print("date tag", *names)
    selected = {}
    for day in sorted(set(dates.values())):
        tag = max((t for t in dates if dates[t] == day),
                  key=lambda t: (by_tag[t]["targets"], t))
        selected[day] = by_tag[tag]
        print(day, tag, *(selected[day][k] for k in names))
    chosen = sum(selected.values(), Counter())
    assert (chosen["targets"], chosen["switches"]) == (848, 356)
    largest = max(selected, key=lambda day: selected[day]["complete"])
    print("all dates", *(chosen[k] for k in names))
    reduced = chosen - selected[largest]
    print("omit", largest, *(reduced[k] for k in names))
    return sum(c["complete"] > 0 for c in selected.values())


def predictions(first_five):
    a1, b1, a2, b2, a3 = first_five
    return (a3 + 500 + 900, a3 + 500 + (b2 - a2 - 500), 2*b2 - b1)


def make(g, x, e, shifted, common):
    # A follower uses A3. The second construction uses only an external clock.
    a3 = 6000 + x
    a = (0, 500 + g, 3000, 3500 + g, a3)
    if common:
        cue = x if shifted else 0
        return a + (6500 + g + cue + e,), cue
    baseline = a3 if shifted else 6000
    return a + (baseline + 500 + g + e,), 0


def sign(t, cue):
    a1, b1, a2, b2, a3, b3 = t
    value = (a3 - 2*a2 + a1 - cue) * (b3 - 2*b2 + b1 - cue)
    return (value > 0) - (value < 0)


def enumerate_worlds(q):
    losses, counts = Counter(), defaultdict(Counter)
    g_values = (300, 1500)
    for x, e, shifted in product((-100, 100), (-200, 0, 200), (False, True)):
        w = (q if shifted else 1-q) * F(2 if e == 0 else 1, 16)
        if not w:
            continue
        pair = []
        for g in g_values:
            t, _ = make(g, x, e, shifted, False)
            u, cue = make(g, x, e, shifted, True)
            assert t == u and sign(t, 0) == sign(u, 0)
            assert 5500 + cue < t[4]
            pair.append(t)
            counts["raw"][sign(t, 0)] += w
            counts["perfect"][sign(u, cue)] += w
            counts["miss20"][sign(u, cue)] += w * F(4, 5)
            counts["miss20"][sign(u, 0)] += w * F(1, 5)
        swapped = [p[:-1] + (other[-1],) for p, other in zip(pair, pair[::-1])]

        def gaps(duo):
            return sorted(b-a-500 for seq in duo for a, b in pairwise(seq))

        assert gaps(pair) == gaps(swapped)
        for t, u in zip(pair, swapped):
            assert predictions(t[:5]) == predictions(u[:5])
            for seq, prefix in [(t, ""), (u, "swap_")]:
                assert all(a+500 <= b for a, b in pairwise(seq))
                assert 0 <= seq[-1] - seq[-2] - 500 <= 2000
                for rule, forecast in zip(("mid", "local", "own"), predictions(seq[:5])):
                    losses[prefix + rule] += w * abs(seq[-1] - forecast)
    for c in counts.values():
        assert sum(c.values()) == 1
    return losses, counts


@cache
def threshold(m):
    # Smallest winning count having an inclusive fair-coin upper tail <= .05.
    tail = 0
    for wins in range(m, -1, -1):
        tail += comb(m, wins)
        if 20*tail > 2**m:
            return wins + 1


@cache
def pass_weight(m, plus, minus):
    return sum(comb(m, k) * plus**k * minus**(m-k)
               for k in range(threshold(m), m+1))


def rate(n, counts):
    den = lcm(*(p.denominator for p in counts.values()))
    plus, minus, zero = (int(counts[s] * den) for s in (1, -1, 0))
    passed = sum(comb(n, m) * zero**(n-m) * pass_weight(m, plus, minus)
                 for m in range(1, n+1))
    return F(passed, den**n), F(zero, den)**n


def main():
    n_dates = inventory(Path(sys.argv[1]))
    sizes = sorted({n_dates, max(0, n_dates-1), 14, 80})
    print("Independent trials", *sizes)
    for q in (F(0), F(1, 4), F(1, 2), F(1)):
        loss, table = enumerate_worlds(q)
        print("q", q, "MAE ms", *(str(loss[k]) for k in
              ("mid", "local", "own", "swap_mid", "swap_local", "swap_own")))
        for key in (("raw", "perfect", "miss20") if q == F(1, 2) else ("raw",)):
            c = table[key]
            print(key, "W L T", *(str(c[s]) for s in (1, -1, 0)))
            for n in sizes:
                p, empty = rate(n, c)
                print(f"n={n} reject={float(p):.9f} all_tied={float(empty):.5e}")
        if q == 0:
            level = rate(80, table["raw"])[0]
        if q == F(1, 2):
            first = (loss["mid"] == loss["swap_mid"] and loss["local"] < loss["swap_local"])
            second = (level <= F(1, 20) and rate(80, table["raw"])[0] >= F(4, 5)
                      and rate(80, table["perfect"])[0] <= F(1, 20))
            for n in range(1, 301):
                if rate(n, table["raw"])[0] >= F(4, 5):
                    print("First 80% crossing and predecessor")
                    for j in (n-1, n):
                        print(j, f"{float(rate(j, table['raw'])[0]):.9f}")
                    break
            else:
                print("No crossing by 300")
    print("Prediction 1", first, "Prediction 2", second)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run python3 -IB score.py path/to/S19A.csv")
    main()
