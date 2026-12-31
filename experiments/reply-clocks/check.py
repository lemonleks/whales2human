"""Second calculation. Sliding windows and integer polynomial coefficients."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from pathlib import Path


def load(path, expected):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def slots(source):
    calendar = load(Path(__file__).resolve().parents[1] /
                    "galapagos-ocean/extensions/dominica/deployments.csv",
                    "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    data = load(source, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    end = {"061b": 26800, "078a": 35570, "085a": 34230, "090b": 32455,
           "106a": 30625, "106b": 32145, "114b": 23360, "119a": 33440, "119b": 31590}
    stamps, omitted = [], Counter()
    for i, row in enumerate(data):
        t = row["Tag"]
        time = Fraction(row["TsTo"])
        dur = Fraction(row["Duration"])
        assert dur > Fraction(1, 100) and Fraction(row["nClicks"]) >= 2
        if row["Focal"] not in {"1.0", "0.0"} or not row["Whale"].strip():
            omitted["unlabelled"] += 1
        elif t[2:] in end and time >= end[t[2:]]:
            omitted["release"] += 1
        else:
            stamps.append((t, row["REC"], time, i, dur,
                           row["Whale"].strip(), row["Bout"].strip()))
    per = {r["tag"]: [0]*7 for r in calendar}
    for (tag, rec), marks in groupby(sorted(stamps), key=lambda x: x[:2]):
        seq = list(marks)
        n = len(seq)
        bad = [any(0 <= j < n and abs(seq[j][2]-item[2])*100 <= 1
                   for j in (i-1, i+1)) for i, item in enumerate(seq)]
        omitted["tied"] += sum(bad)
        edge = [False] + [not bad[j] and not bad[j-1] and
                          seq[j-1][4] <= seq[j][2] - seq[j-1][2] <= 10
                          for j in range(1, n)]
        found = False
        for j in range(3, n):
            if not all(edge[j-2:j+1]):
                continue
            stats = per[tag]
            stats[1] += 1
            stats[2] += seq[j][5] != seq[j-1][5]
            if not edge[j-3]:
                stats[0] += 1
                found = False
                continue
            if found:
                continue
            roles = [m[5] for m in seq[j-4:j+1]]
            bouts = {m[6] for m in seq[j-4:j+1]}
            if (len(bouts) != 1 or "" in bouts or len(set(roles)) != 2 or
                    roles[2:] != roles[:-2]):
                continue
            found = True
            stats[3] += 1
            if j+1 == n or not edge[j+1] or seq[j+1][6] not in bouts:
                stats[5] += 1
            else:
                stats[4 if seq[j+1][5] == roles[1] else 6] += 1
    print("exclusions", *sorted(omitted.items()))
    print("all", *[sum(col) for col in zip(*per.values())][:3])
    selected = defaultdict(list)
    for r in calendar:
        selected[r["date"]].append((per[r["tag"]][1], r["tag"]))
    good = 0
    for date, choices in sorted(selected.items()):
        tag = sorted(choices)[-1][1]
        print(date, tag, *per[tag])
        good += bool(per[tag][4])
    return good


def tails(up, down, abstain, limit):
    # Number of strings giving (nonzero votes, wins). Build the fair null separately.
    ways = {(0, 0): 1}
    fair = [1]
    needed = [1]
    base = up + down + abstain
    yield Fraction(0), Fraction(1)
    for n in range(1, limit+1):
        fair = [a+b for a, b in zip([0]+fair, fair+[0])]
        total, k = 0, n
        while 20*(total + fair[k]) <= sum(fair):
            total += fair[k]
            k -= 1
        needed.append(k+1)
        new = defaultdict(int)
        for (m, wins), weight in ways.items():
            new[m, wins] += weight * abstain
            new[m+1, wins+1] += weight * up
            new[m+1, wins] += weight * down
        ways = new
        assert sum(ways.values()) == base**n
        passed = sum(v for (m, wins), v in ways.items() if wins >= needed[m])
        yield Fraction(passed, base**n), Fraction(ways[0, 0], base**n)


def main(source):
    d = slots(source)
    sizes = {max(0, d-1), d, 14, 80}
    # Work in units of 100 ms and orient the shift positively by symmetry.
    # Noise takes values -2, 0, 0, +2. The lag is +/-6 from the midpoint.
    for h in (0, 1, 2, 4):
        print("q", Fraction(h, 4))
        errors = [0]*6
        for index in range(4):
            z = int(index < h)
            for noise in (-2, 0, 0, 2):
                for lag in (-6, 6):
                    for j, residual in enumerate((lag+z+noise-1, z+noise-1, z+noise,
                                                  -lag+z+noise-1, -2*lag+z+noise-1,
                                                  -2*lag+z+noise)):
                        errors[j] += abs(residual)
        print("MAE", *(Fraction(e*100, 32) for e in errors))
        # Steady: 1 win, 1 loss, 2 ties per 4. Shift: 3 wins, 1 loss.
        # A detected external cue makes all four shifted outcomes abstain.
        settings = {"raw": (4+2*h, 4, 8-2*h)}
        if h == 2:
            settings.update(perfect=(2, 2, 12), miss20=(16, 12, 52))
        for mode, weights in settings.items():
            print(mode, *(Fraction(w, sum(weights)) for w in weights))
            crossed = False
            last = 0
            for n, (p, empty) in enumerate(tails(*weights, 300 if h == 2 and mode == "raw" else 80)):
                if n in sizes:
                    print(f"n={n} reject={float(p):.9f} all_tied={float(empty):.5e}")
                if mode == "raw" and h == 2:
                    if not crossed and 5*p >= 4:
                        print("first", n, f"{float(p):.9f}", "prior", f"{float(last):.9f}")
                        crossed = True
                    if crossed and n >= 80:
                        break
                last = p


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run python3 -IB check.py path/to/S19A.csv")
    main(Path(sys.argv[1]))
