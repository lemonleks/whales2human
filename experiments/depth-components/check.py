"""Decompose published paired depth differences. Python 3.10+, standard library."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def read(name, digest):
    data = (ROOT / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected input: {name}")
    return data.decode().splitlines()


result = read("still-bouts/result.txt",
              "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa")
verify = read("still-bouts/verify.txt",
              "f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32")
suspect = read("s19a-rows/rows.csv",
               "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
bad = {row["line"] for row in csv.DictReader(suspect)}
dates, cases, lists = {}, {}, {}
for line in result:
    f = line.split()
    if line.startswith("tag 20"):
        dates[f[2]] = f[1]
    elif line.startswith("case sw"):
        tag, key, role = f[1:4]
        b, y, loss = map(float, f[6:9])
        assert key not in cases and abs(abs(y-b)-loss) < 1e-8
        cases[key] = (tag, role, y-b, y, loss)
    elif f[1:2] == ["pairs"]:
        lists[f[0]] = [tuple(pair.split("/")) for pair in f[2:]]
lists["screened"] = [(a, b) for a, b in lists["all"] if not {a, b} & bad]


def components(x, y):
    d = max(x, 0) - max(y, 0)
    u = max(-y, 0) - max(-x, 0)
    return d, u, d+u, d-u


def average(rows):
    return tuple(map(mean, zip(*rows)))


def show(label, values):
    print(label, *(f"{v:.6f}" for v in values))


def score(pairs, field, display=True):
    by_tag = defaultdict(list)
    assert len({key for p in pairs for key in p}) == 2 * len(pairs)
    for a, b in pairs:
        x, y = cases[a], cases[b]
        assert x[0] == y[0] and (x[1], y[1]) == ("0", "1")
        row = components(x[field], y[field])
        by_tag[x[0]].append(row)
        if display:
            show(f"{x[0]} {a}/{b}", row)
    by_date = defaultdict(list)
    for tag, rows in by_tag.items():
        by_date[dates[tag]].append(average(rows))
    daily = {date: average(rows) for date, rows in sorted(by_date.items())}
    if display:
        for date, row in daily.items():
            show(date, row)
            if len(daily) > 1:
                show("without " + date, average([r for k, r in daily.items() if k != date]))
        show(f"mean {len(pairs)} pairs {len(by_tag)} tags {len(daily)} dates",
             average(daily.values()))
    return average(daily.values())


# Exercise the same grouping and scoring on a synthetic pair.
for a, b, expected in [(3, 0, (3, 3)), (0, -3, (3, -3)), (1, -1, (2, 0))]:
    dates["toy"] = "toy"
    cases["A"], cases["B"] = ("toy", "0", a), ("toy", "1", b)
    assert score([("A", "B")], 2, False)[2:] == expected
del dates["toy"], cases["A"], cases["B"]

print(len(cases), "published cases,", len(cases)-2*len(lists["all"]), "unpaired")
for field, name in [(2, "residual"), (3, "actual")]:
    for variant in ("all", "unflagged", "prestart", "screened"):
        print(name, variant, "d u total d-minus-u (m)")
        if not lists[variant]:
            print("inconclusive")
            continue
        values = score(lists[variant], field)
        if field == 2 and variant == "all":
            primary = values
            assert abs(primary[2] - 2.676795463) < 1e-6

# Independent pair manifest and direct weights. |r| plus sign gives each tail.
groups = {f[0]: f[2:] for f in map(str.split, verify) if f[1:2] == ["pairs"]}
counts = Counter(tag[:8] for tag in groups)  # sw15_061
down = up = 0.0
seen = set()
for tag, pairs in groups.items():
    weight = 1 / (len(counts) * counts[tag[:8]] * len(pairs))
    for pair in pairs:
        a, b = pair.split("-")
        seen.add((a, b))
        for key, sign in [(a, 1), (b, -1)]:
            source = next(line.split() for line in result if line.startswith("case sw")
                          and line.split()[2] == key)
            assert source[1] == "sw" + tag[5:]
            if float(source[7]) > float(source[6]):
                down += sign * weight * float(source[8])
            else:
                up -= sign * weight * float(source[8])
assert seen == set(lists["all"])
assert max(abs(down-primary[0]), abs(up-primary[1])) < 1e-8
show("independent d u", (down, up))
