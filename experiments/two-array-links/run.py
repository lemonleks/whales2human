"""Match local trains. The middle hydrophone C supplies only an association check."""
import argparse
import csv
import gzip
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "who-clicks"
DIGEST = {
    "voices": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "delays": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
    "decisive-A": "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
    "decisive-B": "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33",
}
METHODS = ("local", "linked", "gap", "level")


def read(name):
    path = ROOT / (name + ".csv.gz")
    if sha256(path.read_bytes()).hexdigest() != DIGEST[name]:
        raise ValueError(name)
    with gzip.open(path, "rt", encoding="ascii") as f:
        yield from csv.DictReader(f)


def value(s):
    return Decimal(s) if s and Decimal(s).is_finite() else None


def key(r):
    return int(r["time"]), r["site"], Decimal(r["way"])


def load():
    trains, by_key, groups = {}, {}, defaultdict(lambda: {"A": [], "B": []})
    for n, (v, d) in enumerate(zip(read("voices"), read("delays"), strict=True), 2):
        t, s, way = key(v)
        assert key(v) == key(d) and key(v) not in by_key
        night = datetime.fromtimestamp(t-43200, timezone.utc).date().isoformat()
        row = dict(time=t, site=s, way=way, night=night, channels={},
                   gap=value(v["gap"]), level=value(v["level"]),
                   echo=value(v["share"]) >= Decimal(".300"),
                   delays=[value(d[h]) for h in "A1 A2 A3 C B1 B2 B3".split()])
        for h in "AB":
            pulse, quality = value(v["voice"+h]), value(v["quality"+h])
            row[h] = pulse if quality and quality >= 2 and pulse and pulse > Decimal("5.750") else None
        trains[n] = row
        by_key[key(v)] = n
    for s in "AB":
        for v in read("decisive-"+s):
            ch = trains[by_key[key(v)]]["channels"]
            h = v["hydrophone"]
            assert h not in ch and v["site"] == s
            ch[h] = {Decimal(t) for t in v["clicks"].split()}
    counts = Counter()
    for n, x in trains.items():
        if x["echo"]:
            counts["echo"] += 1
        elif not x["channels"].get("C"):
            counts["no C"] += 1
        else:
            counts["kept"] += 1
            groups[x["time"]][x["site"]].append(n)
    print("input", len(trains), dict(counts))
    return trains, groups


def angle(x, y):
    a = abs(x["way"]-y["way"])
    return min(a, 360-a)


def rivals(i, side, trains, stamps):
    x = trains[i]
    site = x["site"]
    if x[site] is None:
        return 0, []
    other = [j for j in side if i != j and trains[j][site] is not None]
    apart = [j for j in other if angle(x, trains[j]) >= 3]
    split = [j for j in apart if abs(x[site]-trains[j][site]) >= Decimal(".100")]
    eligible = [j for j in split if len(stamps[i] & stamps[j]) <= 2]
    stage = 1 + sum(bool(g) for g in (other, apart, split, eligible))
    return stage, sorted(eligible, key=lambda j: (angle(x, trains[j]), j))


def strong(x, y):
    n = len(x & y)
    return n >= 8 and 2*n >= max(len(x), len(y))


def links(a, b, stamps, tally=None):
    """Labels without any measurements or bearings. Check both ends for competitors."""
    shared = {(i, j): len(stamps[i] & stamps[j]) for i, j in product(a, b)}
    result = []
    for (i, j), hits in shared.items():
        if hits < 8:
            kind = "few"
        elif 2*hits < max(len(stamps[i]), len(stamps[j])):
            kind = "partial"
        elif (any(shared[i, k] >= 3 for k in b if k != j)
              or any(shared[k, j] >= 3 for k in a if k != i)):
            kind = "ambiguous"
        else:
            kind = "accepted"
            result.append((i, j))
        if tally is not None:
            tally[kind] += 1
    return result


def control(a, b, stamps, choices):
    pool = sorted(set.union(*stamps.values()))
    if len(pool) < 2:
        return Fraction(0)
    count = 0
    for step in range(1, len(pool)):
        moved = dict(zip(pool, pool[step:]+pool[:step]))
        shifted = {**stamps, **{j: {moved[t] for t in stamps[j]} for j in b}}
        for i, j in links(a, b, shifted):
            count += bool(choices[i]) + bool(choices[j])
    return Fraction(count, len(pool)-1)


def distinct(x, y):
    diffs = sorted(a-b for a, b in zip(x["delays"], y["delays"]) if None not in (a, b))
    if len(diffs) < 4 or any(b-a <= Decimal("1.50") for a, b in zip(diffs, diffs[2:])):
        return False
    for n in "123":
        a, b = (r["channels"].get(x["site"]+n) for r in (x, y))
        if a and b and min(sum(min(p) < t < max(p) for t in q)
                           for p, q in ((a, b), (b, a))) >= 5:
            return True
    return False


def judge(query, target, rival):
    if None in (query, target, rival):
        return "-"
    i, j = abs(query-target), abs(query-rival)
    return "W" if i < j else "L" if i > j else "T"


def trial(i, j, q, trains):
    x, y, z = (trains[k] for k in (i, j, q))
    s, d = x["site"], z["site"]
    first = all(strong(x["channels"].get(c, set()), z["channels"].get(c, set()))
                for c in ("A1", "B1"))
    return dict(ids=(i, j, q), site=s, night=x["night"], minute=x["time"],
                shared=len(x["channels"]["C"] & z["channels"]["C"]),
                confirm=first, distinct=distinct(x, y),
                local=judge(z[d], x[s], y[s]), linked=judge(x[d], x[s], y[s]),
                gap=judge(z["gap"], x["gap"], y["gap"]),
                level=judge(z["level"], x["level"], y["level"]))


def collect(trains, groups):
    rows, repeated = [], []
    control_count, counts, stages = Fraction(0), Counter(), Counter()
    for t, group in sorted(groups.items()):
        a, b = group["A"], group["B"]
        if not a or not b:
            continue
        stamps = {i: trains[i]["channels"]["C"] for i in a+b}
        matched = links(a, b, stamps, counts)
        options = {i: rivals(i, g, trains, stamps) for g in (a, b) for i in g}
        control_count += control(a, b, stamps, {i: options[i][1] for i in a+b})
        for left, right in matched:
            for i, q in ((left, right), (right, left)):
                stage, rivals_here = options[i]
                stages[stage] += 1
                if rivals_here:
                    attempts = [trial(i, j, q, trains) for j in rivals_here]
                    rows.append(attempts[0])
                    repeated.extend(attempts)
    print("pair outcomes", dict(counts), "directed endpoints by final stage", dict(stages))
    print("control", round(float(control_count), 6))
    return rows, repeated, control_count


def wins(rows):
    return tuple(sum(r[k] == "W" for r in rows) for k in METHODS)


def ok(rows):
    local, _, gap, level = wins(rows)
    return 4*local >= 3*len(rows) and local > max(gap, level)


def describe(label, rows):
    print(label, len(rows), *wins(rows), *(sum(r[k] == "-" for r in rows)
                                         for k in ("local", "linked")))


def report(rows, repeated, expected):
    nights = sorted({r["night"] for r in rows})
    separate = {}
    for r in sorted(rows, key=lambda x: x["site"], reverse=True):
        i, j, q = r["ids"]
        separate[min(i, q), max(i, q)] = r
    print("set N", *METHODS, "missing-local missing-linked")
    describe("total", rows)
    describe("one-direction", list(separate.values()))
    describe("every-rival", repeated)
    for site in "AB":
        describe(site, [r for r in rows if r["site"] == site])
    for k in ("confirm", "distinct"):
        describe(k, [r for r in rows if r[k]])
    describe("both-clear", [r for r in rows if "-" not in (r["local"], r["linked"])])
    print("local/linked", dict(sorted(Counter(r["local"]+r["linked"] for r in rows).items())))
    rates, drops = [], []
    for night in nights:
        part = [r for r in rows if r["night"] == night]
        describe(night, part)
        rates.append([v/len(part) for v in wins(part)])
        rest = [r for r in rows if r["night"] != night]
        drops.append(ok(rest))
        describe("omit-"+night, rest)
    print("night means", *(round(mean(p), 6) for p in zip(*rates)))
    omit = {"2023-11-25", "2023-12-06", "2023-12-08"}
    describe("omit-three", [r for r in rows if r["night"] not in omit])
    if len(separate) < 30 or len(nights) < 3 or len(rows) <= 2*expected:
        return "unresolved"
    return "pass" if ok(rows) and all(drops) else "retire"


def ledger(r):
    return " ".join(map(str, (*r["ids"], r["site"], r["night"], r["shared"],
                              int(r["confirm"]), int(r["distinct"]), *(r[k] for k in METHODS))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    rows, repeated, expected = collect(*load())
    print("verdict", report(rows, repeated, expected))
    lines = sorted(map(ledger, rows))
    if args.details:
        for line in lines:
            print("case", line)
    print("ledger", sha256("\n".join(lines).encode()).hexdigest())
