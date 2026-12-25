"""Check the frozen pulse-first choice on the other WhaleSonic dates."""
import csv
import gzip
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "who-clicks"
DIGEST = {
    "development.csv.gz": "18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5",
    "development.sha256": "afc94a49977cc083eab4b7433b9d5d4167a29b24e1df6277b1ae8fd80540a6ad",
    "files.sha256": "d945d924460ea9f955c6ca0a91b11af2b48af7e022be19d860f207aa0bb14f77",
}


def checked(name):
    data = (PARENT / name).read_bytes()
    if name.endswith(".sha256"):
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != DIGEST[name]:
        raise ValueError(name)
    return data


def archive(name):
    return {f: h for h, f in (s.split() for s in checked(name).decode().splitlines())}


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc)


def source(t):
    return utc(t // 600 * 600).strftime("%Y-%m-%d--%H-%M-%S.flac")


def read():
    new, old = map(archive, ("development.sha256", "files.sha256"))
    assert not set(new) & set(old) and not set(new.values()) & set(old.values())
    assert not {n[:10] for n in new} & {n[:10] for n in old}
    assert len(new) == 576 and len(old) == 1824
    return parse(checked("development.csv.gz"), new)


def parse(compressed, files):
    data = gzip.decompress(compressed).decode().splitlines()
    rows = {}
    for i, r in enumerate(csv.DictReader(data), 2):
        t, s = int(r["time"]), r["site"]
        assert source(t) in files and t % 60 == 30 and s in ("A", "B")
        row = dict(t=t, s=s, night=utc(t-43200).date().isoformat(),
                   echo=Decimal(r["share"]) >= Decimal(".300"),
                   clicks=int(r["clicks"]), channels=int(r["channels"]),
                   way=Decimal(r["way"]), gap=Decimal(r["gap"]), level=Decimal(r["level"]))
        for site in ("", "A", "B", "C"):
            v, q = Decimal(r["voice"+site]), Decimal(r["quality"+site])
            row[site] = v if v.is_finite() and q.is_finite() and q >= 2 and v > Decimal("5.750") else None
        row["pulse"] = row[s]
        rows[i] = row
    return rows


def angle(a, b):
    d = abs(a["way"] - b["way"])
    return min(d, 360-d)


def pair(a, b):
    return (a["pulse"] is not None and b["pulse"] is not None
            and angle(a, b) >= 3 and abs(a["pulse"] - b["pulse"]) >= Decimal(".100"))


def screen(rows):
    """Necessary conditions only. The labeling step needs every train in these minutes."""
    groups = defaultdict(list)
    for x in rows.values():
        if not x["echo"] and x["channels"] >= 4:
            groups[x["t"], x["s"]].append(x)
    return sorted({t for (t, s), g in groups.items()
                   if (t, "B" if s == "A" else "A") in groups
                   and any(pair(a, b) for a, b in combinations(g, 2))})


def windows(minutes):
    by_file = defaultdict(list)
    for t in sorted(minutes):
        spans = by_file[source(t)]
        start = t % 600 - 30
        lo, hi = max(0, start-20), min(600, start+70)
        if spans and spans[-1][1] >= lo:
            spans[-1][1] = hi
        else:
            spans.append([lo, hi])
    for name, spans in by_file.items():
        for lo, hi in spans:
            yield name, lo, hi


def arrivals(rows, times):
    needed = {i for i, r in rows.items() if r["t"] in times}
    with (HERE / "cuts.csv").open(encoding="ascii") as f:
        cuts = [(r["file"], int(r["lo"]), int(r["hi"])) for r in csv.DictReader(f)]
        if cuts != list(windows(times)):
            raise ValueError("Unexpected recording windows")
    with (HERE / "arrivals.csv").open(encoding="ascii") as f:
        for r in csv.DictReader(f):
            i = int(r["line"])
            needed.remove(i)
            rows[i]["at"] = {h: set(map(int, r[h].split())) for h in ("C", "A1", "B1")}
            assert not rows[i]["at"]["C"] or rows[i]["channels"] >= 4
    if needed:
        raise ValueError(sorted(needed))


def exported(rows):
    """The two gates in T-2686 decisive.py, applied before the C requirement."""
    groups = defaultdict(list)
    for i, r in rows.items():
        if not r["echo"]:
            groups[r["t"], r["s"]].append(i)
    keep = set()
    for (t, s), ids in groups.items():
        far = "B" if s == "A" else "A"
        for i, j in permutations(ids, 2):
            a, b = rows[i], rows[j]
            if (a[s] and b[s] and angle(a, b) >= 3 and (a["C"] or a[far])):
                keep.update((i, j))
            if not (a[""] and b[""] and angle(a, b) >= 5):
                continue
            for dt in (60, 120, 180):
                for k in groups.get((t+dt, s), ()):
                    z = rows[k]
                    if z[""] and angle(a, z) <= 2 and angle(b, z) >= 3:
                        keep.update((i, j, k))
    return keep


def strong(a, b):
    n = len(a & b)
    return n >= 8 and 2*n >= max(len(a), len(b))


def links(left, right, stamps, counts):
    shared = {(i, q): len(stamps[i] & stamps[q]) for i, q in product(left, right)}
    for (i, q), n in shared.items():
        if n < 8:
            counts["few"] += 1
        elif not strong(stamps[i], stamps[q]):
            counts["partial"] += 1
        elif (any(shared[i, k] >= 3 for k in right if k != q)
              or any(shared[k, q] >= 3 for k in left if k != i)):
            counts["competing"] += 1
        else:
            counts["linked"] += 1
            yield i, q


def control(left, right, stamps, options):
    pool = sorted(set().union(*stamps.values()))
    if len(pool) < 2:
        return Fraction(0)
    total = 0
    for step in range(1, len(pool)):
        move = dict(zip(pool, pool[step:]+pool[:step]))
        shifted = {**stamps, **{i: {move[t] for t in stamps[i]} for i in right}}
        for i, q in links(left, right, shifted, Counter()):
            total += int(i in options) + int(q in options)
    return Fraction(total, len(pool)-1)


def judge(a, b, z):
    if any(x is None or not Decimal(x).is_finite() for x in (a, b, z)):
        return "-"
    d = abs(z-a) - abs(z-b)
    return "W" if d < 0 else "L" if d > 0 else "T"


def trial(rows, i, j, q):
    x, y, z = rows[i], rows[j], rows[q]
    support = all(strong(x["at"][h], z["at"][h]) for h in ("A1", "B1"))
    case = dict(i=i, j=j, q=q, night=x["night"], site=x["s"], time=x["t"],
                overlap=len(x["at"]["C"] & z["at"]["C"]), support=int(support))
    for key in ("pulse", "gap", "level"):
        case[key] = judge(x[key], y[key], z[key])
    case["both"] = case["pulse"] if z["pulse"] is not None else case["gap"]
    return case


def collect(rows, keep):
    groups, stats = defaultdict(list), Counter()
    for i in sorted(keep):
        g = rows[i]
        if not g["echo"] and g.get("at", {}).get("C"):
            groups[g["t"]].append(i)
    cases, null = [], Fraction(0)
    for t, group in sorted(groups.items()):
        left, right = ([i for i in group if rows[i]["s"] == s] for s in "AB")
        if not left or not right:
            continue
        stamps = {i: rows[i]["at"]["C"] for i in group}
        options = {}
        for side in (left, right):
            for i in side:
                rivals = [(angle(rows[i], rows[j]), j) for j in side
                          if pair(rows[i], rows[j]) and len(stamps[i] & stamps[j]) <= 2]
                if rivals:
                    options[i] = min(rivals)[1]
        null += control(left, right, stamps, options)
        for a, b in links(left, right, stamps, stats):
            for i, q in ((a, b), (b, a)):
                if i in options:
                    cases.append(trial(rows, i, options[i], q))
                elif rows[i]["pulse"] is None:
                    stats["unclear-reference"] += 1
                else:
                    stats["no-rival"] += 1
    return cases, stats, null


METHODS = ("both", "gap", "pulse", "level")


def wins(cases):
    return tuple(sum(r[k] == "W" for r in cases) for k in METHODS)


def describe(title, cases):
    print(title, len(cases), *wins(cases))


def passes(cases):
    both, gap, pulse, _ = wins(cases)
    return 4*both >= 3*len(cases) and both > max(gap, pulse)


def ledger(cases):
    keys = "i j q night site overlap support both gap pulse level".split()
    return sorted(" ".join(str(r[k]) for k in keys) for r in cases)


def report(cases, null):
    nights = sorted({r["night"] for r in cases})
    unique = {}
    for r in sorted(cases, key=lambda x: x["site"], reverse=True):
        unique[frozenset((r["i"], r["q"]))] = r
    print("choices, links, minutes, nights, shifted", len(cases), len(unique),
          len({r["time"] for r in cases}), len(nights), round(float(null), 6))
    for k in METHODS:
        print(k, dict(sorted(Counter(r[k] for r in cases).items())))
    for k in ("gap", "pulse"):
        print("paired both/"+k, dict(sorted(Counter(r["both"]+r[k] for r in cases).items())))
    print("set n", *METHODS)
    describe("all", cases)
    describe("fallback", [r for r in cases if r["pulse"] == "-"])
    describe("one-way", list(unique.values()))
    describe("first-sensors", [r for r in cases if r["support"]])
    for s in "AB":
        describe(s, [r for r in cases if r["site"] == s])
    rates, drops = [], []
    for n in nights:
        part = [r for r in cases if r["night"] == n]
        other = [r for r in cases if r["night"] != n]
        describe(n, part)
        describe("omit-"+n, other)
        rates.append([x/len(part) for x in wins(part)])
        drops.append(passes(other))
    print("night means", *(round(mean(seq), 6) for seq in zip(*rates)))
    enough = len(unique) >= 30 and len(nights) >= 3 and len(cases) > 2*null
    print("pooled", passes(cases), "all omissions", bool(drops) and all(drops), "floor", enough)


if __name__ == "__main__":
    rows = read()
    times = screen(rows)
    arrivals(rows, times)
    print("rows, echo, minutes, rebuilt, non-echo with C", len(rows),
          sum(x["echo"] for x in rows.values()), len(times), sum("at" in x for x in rows.values()),
          sum(bool(x.get("at", {}).get("C")) and not x["echo"] for x in rows.values()))
    cases, stats, null = collect(rows, rows)
    print("exclusions and links", dict(stats))
    report(cases, null)
    restricted, _, _ = collect(rows, exported(rows))
    describe("earlier-export", restricted)
    for line in ledger(cases):
        print("case", line)
    print("ledger", sha256("\n".join(ledger(cases)).encode()).hexdigest())
