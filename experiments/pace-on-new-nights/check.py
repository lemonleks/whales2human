"""Independent count. Enumerate every qualifying rival using integer units and bit masks."""
import csv
import gzip
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def units(s):
    return None if s in ("", "nan") else round(1000*float(s))


def votes(query, target, rival):
    if None in (query, target, rival):
        return "-"
    side = (2*query - target - rival) * (target - rival)
    return "W" if side > 0 else "L" if side < 0 else "T"


def intersection(a, b, masks):
    return (masks[a] & masks[b]).bit_count()


def associations(left, right, masks):
    overlaps = {(a, b): intersection(a, b, masks) for a in left for b in right}
    degree = Counter(r for pair, n in overlaps.items() if n >= 3 for r in pair)
    for (a, b), n in overlaps.items():
        if n >= 8 and all(degree[x] == 1 and masks[x].bit_count() <= 2*n for x in (a, b)):
            yield a, b
            yield b, a


def count():
    path = HERE.parent / "who-clicks" / "development.csv.gz"
    assert sha256(path.read_bytes()).hexdigest() == "18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5"
    with gzip.open(path, "rt") as f:
        voice = dict(enumerate(csv.DictReader(f), 2))
    times = defaultdict(list)
    at = {}
    with (HERE/"arrivals.csv").open(encoding="ascii") as f:
        for line in csv.DictReader(f):
            ix = int(line["line"])
            if float(voice[ix]["share"]) < .3 and line["C"]:
                times[int(voice[ix]["time"])].append(ix)
                at[ix] = {h: set(line[h].split()) for h in ("C", "A1", "B1")}

    def local(i):
        row = voice[i]
        s = row["site"]
        x = units(row["voice"+s])
        if x and x > 5750 and float(row["quality"+s]) >= 2:
            return x
        return None

    def supported(i, q, h):
        a, b = at[i][h], at[q][h]
        return len(a.intersection(b)) >= max(8, len(a)/2, len(b)/2)

    lines, shift = [], Fraction(0)
    for t, ids in times.items():
        left, right = ([i for i in ids if voice[i]["site"] == s] for s in "AB")
        if not left or not right:
            continue
        pool = sorted({u for i in ids for u in at[i]["C"]}, key=int)
        bits = {x: 1 << p for p, x in enumerate(pool)}
        masks = {i: sum(bits[x] for x in at[i]["C"]) for i in ids}
        rivals = defaultdict(list)
        for side in (left, right):
            for i, j in combinations(side, 2):
                if local(i) is None or local(j) is None or abs(local(i)-local(j)) < 100:
                    continue
                d = abs((units(voice[i]["way"])-units(voice[j]["way"])+180000) % 360000 - 180000)
                if d >= 3000 and intersection(i, j, masks) < 3:
                    rivals[i].append((d, j))
                    rivals[j].append((d, i))
        for i, q in associations(left, right, masks):
            if not rivals[i]:
                continue
            j = sorted(rivals[i])[0][1]
            gap, level = [votes(*(units(voice[r][k]) for r in (q, i, j))) for k in ("gap", "level")]
            pulse = votes(*(local(r) for r in (q, i, j)))
            both = gap if pulse == "-" else pulse
            night = datetime.fromtimestamp(t+4*3600-86400, timezone.utc).date()
            first = int(all(supported(i, q, h) for h in ("A1", "B1")))
            lines.append(" ".join(map(str, (i, j, q, night, voice[i]["site"], intersection(i, q, masks),
                                            first, both, gap, pulse, level))))
        size, turned = len(pool), masks.copy()
        for _ in range(1, size):
            for j in right:
                turned[j] = ((turned[j] << 1) & ((1 << size)-1)) | (turned[j] >> (size-1))
            shift += Fraction(sum(bool(rivals[i]) for i, q in associations(left, right, turned)), size-1)
    return sorted(lines), shift


if __name__ == "__main__":
    lines, shifted = count()
    for line in lines:
        print("case", line)
    print("all", len(lines), *(sum(s.split()[k] == "W" for s in lines) for k in range(7, 11)))
    print("shifted", round(float(shifted), 6))
    print("ledger", sha256("\n".join(lines).encode()).hexdigest())
