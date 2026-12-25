"""Second count with binary incidence rows. Run without imports from run.py."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import math
from pathlib import Path


def raw(file, digest):
    path = Path(__file__).resolve().parents[1] / "who-clicks" / (file+".csv.gz")
    assert sha256(path.read_bytes()).hexdigest() == digest
    with gzip.open(path, "rt") as stream:
        return list(csv.DictReader(stream))


def get():
    v = raw("voices", "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1")
    d = raw("delays", "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5")
    ac = raw("decisive-A", "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1")
    bc = raw("decisive-B", "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33")
    time = defaultdict(dict)
    def key(r):
        return r["site"], int(r["time"]), round(float(r["way"])*1000)
    for r in ac + bc:
        group = time[key(r)]
        assert r["hydrophone"] not in group
        group[r["hydrophone"]] = sorted(set(round(10*float(t)) for t in r["clicks"].split()))
    trains, minutes = {}, defaultdict(list)
    assert len(set(map(key, v))) == len(v)
    for n, (row, delays) in enumerate(zip(v, d, strict=True), 2):
        assert key(row) == key(delays)
        s, t, bearing = key(row)
        sets = time[key(row)]
        if float(row["share"]) >= .3 or not sets.get("C"):
            continue
        sensors = {c: round(float(delays[c])*100) for c in "A1 A2 A3 C B1 B2 B3".split()
                   if delays[c] and math.isfinite(float(delays[c]))}
        x = dict(site=s, deg=bearing, stamps=sets, sensors=sensors)
        for k in ("A", "B", "gap", "level"):
            a = float(row["voice"+k if len(k) == 1 else k] or "nan")
            clear = len(k) > 1 or (a > 5.75 and float(row["quality"+k] or "nan") >= 2)
            x[k] = round(a*1000) if math.isfinite(a) and clear else None
        trains[n] = x
        minutes[t].append(n)
    return trains, minutes


def linked(a, b, mask):
    count = {(i, q): (mask[i] & mask[q]).bit_count() for i in a for q in b}
    busy = Counter(r for pair, n in count.items() if n >= 3 for r in pair)
    for (i, q), n in count.items():
        if busy[i] == busy[q] == 1 and n >= 8 and all(mask[r].bit_count() <= 2*n for r in (i, q)):
            yield i, q
            yield q, i


def disjoint(x, y):
    a, b = x["sensors"], y["sensors"]
    lags = [a[c]-b[c] for c in a.keys() & b.keys()]
    if len(lags) < 4 or any(max(z)-min(z) <= 150 for z in combinations(lags, 3)):
        return 0
    for h in "123":
        p, q = [r["stamps"].get(x["site"]+h) for r in (x, y)]
        if p and q and all(len([t for t in r if s[0] < t < s[-1]]) >= 5
                           for r, s in ((p, q), (q, p))):
            return 1
    return 0


def both_first(x, y):
    for channel in ("A1", "B1"):
        a, b = (w["stamps"].get(channel, []) for w in (x, y))
        if len(set(a).intersection(b)) < max(8, math.ceil(max(len(a), len(b))/2)):
            return 0
    return 1


def pick(t, a, b):
    if None in (t, a, b):
        return "-"
    # Compare to the midpoint without a division or a distance calculation.
    diff = (2*t-a-b)*(a-b)
    return "W" if diff > 0 else "L" if diff < 0 else "T"


def recount():
    z, times = get()
    records, controls, all_rivals = [], Fraction(0), []
    for t, ids in times.items():
        a, b = ([i for i in ids if z[i]["site"] == s] for s in "AB")
        if not a or not b:
            continue
        pool = sorted(set().union(*(z[r]["stamps"]["C"] for r in ids)))
        bit = {v: 1 << k for k, v in enumerate(pool)}
        mask = {r: sum(bit[x] for x in z[r]["stamps"]["C"]) for r in ids}
        rivals = defaultdict(list)
        for i, j in combinations(ids, 2):
            x, y = z[i], z[j]
            s = x["site"]
            if s != y["site"] or None in (x[s], y[s]) or abs(x[s]-y[s]) < 100:
                continue
            delta = abs((x["deg"]-y["deg"]+180000) % 360000-180000)
            if delta >= 3000 and (mask[i] & mask[j]).bit_count() < 3:
                rivals[i].append((delta, j))
                rivals[j].append((delta, i))
        day = datetime.fromtimestamp((t+14400)//86400*86400-86400, timezone.utc).date()
        for i, q in linked(a, b, mask):
            x, w = z[i], z[q]
            s, d = x["site"], w["site"]
            for index, (_, j) in enumerate(sorted(rivals[i])):
                y = z[j]
                result = (pick(w[d], x[s], y[s]), pick(x[d], x[s], y[s]),
                          *(pick(w[m], x[m], y[m]) for m in ("gap", "level")))
                all_rivals.append(result)
                if not index:
                    row = (i, j, q, s, day, (mask[i] & mask[q]).bit_count(),
                           both_first(x, w), disjoint(x, y), *result)
                    records.append(row)
        size = len(pool)
        if size > 1:
            total = 0
            for step in range(1, size):
                for r in b:
                    mask[r] = (mask[r] >> 1) | ((mask[r] & 1) << (size-1))
                total += sum(bool(rivals[i]) for i, q in linked(a, b, mask))
            controls += Fraction(total, size-1)
    return records, all_rivals, controls


if __name__ == "__main__":
    rows, others, control = recount()
    print("control", round(float(control), 6))
    for group in [rows, others]:
        print(len(group), *[sum(r[k] == "W" for r in group) for k in range(-4, 0)])
    for day in sorted({r[4] for r in rows}):
        group = [r for r in rows if r[4] == day]
        print(day, len(group), *[sum(r[k] == "W" for r in group) for k in range(-4, 0)])
    lines = sorted(" ".join(map(str, r)) for r in rows)
    print("ledger", sha256("\n".join(lines).encode()).hexdigest())
