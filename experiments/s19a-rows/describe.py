"""describe.py: where the two faults of S19A stand, counted by type, tag and caller, and how long the pauses are.

  python3 -I describe.py S19A.csv > describe.txt

Uses rows.csv and mend.py beside it. Prints counts, shares and pauses, no rows of the table."""
import csv, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mend import ONE, listed, mend


def main(s19a):
    rows = list(csv.DictReader(open(s19a, encoding="utf-8-sig", newline=""))); R = list(csv.DictReader(open(Path(__file__).with_name("rows.csv"), newline="")))
    two, cut = [int(r["line"]) for r in R if int(r["twice"])], {int(r["line"]): [int(n) for n in r["clicks"].split()] for r in R if " " in r["clicks"]}
    new = mend(rows, cut); at = lambda l: rows[l - 2]
    print(f"{len(rows)} rows. {len(two)} hold a click twice, {len(cut)} hold two or three codas, {len(set(two) | set(cut))} have one of the two faults.")
    small = [g for r in rows for g in listed(r) if g < ONE]; short = {l: sum(g < ONE for g in listed(at(l))) for l in two}; seen = [l for l in two if short[l]]
    twice, clicks = ({int(r["line"]): f(r) for r in R} for f in (lambda r: int(r["twice"]), lambda r: sum(map(int, r["clicks"].split()))))
    name = lambda lines: ", ".join(map(str, lines)); count = lambda l: int(at(l)["nClicks"])
    print(f"\nA click twice. {len(small)} gaps are shorter than 1 ms, in {len(seen)} rows. {sum(g < 1e-5 for g in small)} of these gaps are shorter than 0.01 ms. The next longer gap in the table is {1000 * min(g for r in rows for g in listed(r) if g >= ONE):.2f} ms.")
    zero = [l for l in seen if not any(0 < g < ONE for g in listed(at(l)))]
    print(f"In {len(seen) - len(zero)} of the {len(seen)} rows at least one of the gaps is above zero. In the other {len(zero)} (lines {name(zero)}) they are exactly zero.")
    print(f"In {len(two) - len(seen)} more rows no such gap is listed, but nClicks is higher than the listed gaps allow:", ", ".join(f"line {l} by {twice[l]}" for l in two if not short[l]) + ". Line 396 lists", count(396), "clicks, and a row has 40 gap fields.")
    print(f"So the column twice of rows.csv adds up to {sum(twice.values())}: {sum(short.values())} clicks seen as a short gap and {sum(twice.values()) - sum(short.values())} inferred from the count.")
    right = [l for l in two if count(l) == clicks[l]]
    print(f"In {sum(count(l) > clicks[l] for l in two)} of the {len(two)} rows nClicks is higher than the clicks of the coda or its parts. On the other {len(right)} (lines {name(right)}) it is right, as in S01. There only the gaps need the repair.")
    print(f"In {sum(any(float(at(l)[f'ICI{i}'] or 0) for i in range(int(at(l)['nClicks']), 41)) for l in two if int(at(l)['nClicks']) < 41)} of the rows nClicks stops before the last gap, so a program that reads nClicks - 1 gaps loses the end of the coda.")
    print("\nClicks as listed -> clicks of the coda or its parts, number of rows")
    size = lambda n: str(n) if n < 6 else "6+"
    t = Counter(((size(int(at(int(r["line"]))["nClicks"]))), " + ".join(size(int(n)) for n in r["clicks"].split())) for r in R)
    for (a, b), n in sorted(t.items(), key=lambda x: -x[1]): print(f"  {a:>2} -> {b:12} {n}")
    kind = Counter(r["guy_coda_type"] for r in rows); a, b = Counter(at(l)["guy_coda_type"] for l in two), Counter(at(l)["guy_coda_type"] for l in cut); both = Counter(at(l)["guy_coda_type"] for l in set(two) | set(cut))
    print("\nBy type as listed (guy_coda_type): rows, a click twice, joined, either")
    for k, n in both.most_common(): print(f"  {k:6} {kind[k]:5} {a[k]:3} {b[k]:3} {both[k]:3}  {100 * both[k] / kind[k]:.0f}%")
    print("\nBy tag:", ", ".join(f"{k[2:]} {n}" for k, n in Counter(at(l)["Tag"] for l in set(two) | set(cut)).most_common()))
    print("By caller:", ", ".join(f"{dict(zip(('1.0', '0.0', ''), ('wearer', 'another whale', 'not named')))[k]} {n} of {sum(r['Focal'] == k for r in rows)}" for k, n in Counter(at(l)["Focal"] for l in set(two) | set(cut)).most_common()))
    # pauses: from the last click of a coda to the first click of the next coda of the same voice in the same bout
    voice = defaultdict(list); inside = []
    for l, r in enumerate(rows, 2):
        parts = new.get(l, [r])
        for i, p in enumerate(parts): voice[p["Tag"], p["REC"], p["Bout"], p["Whale"]].append((float(p["TsTo"]), float(p["TsTo"]) + float(p["Duration"]), l, i))
    other = []
    for v in voice.values():
        v.sort()
        for x, y in zip(v, v[1:]): (inside if x[2] == y[2] else other).append(y[0] - x[1])
    inside.sort(); other = sorted(p for p in other if p > 0)
    print(f"\nJoined codas. The {len(inside)} pauses where they are cut last {inside[0]:.2f} to {inside[-1]:.2f} s.")
    print(f"Elsewhere {sum(p < inside[-1] for p in other)} of {len(other)} pauses between two codas of one voice in one bout are as short. One in ten is shorter than {other[len(other) // 10]:.1f} s, half are shorter than {other[len(other) // 2]:.1f} s.")
    print("Clicks of their", sum(map(len, cut.values())), "parts:", ", ".join(f"{k}: {n}" for k, n in sorted(Counter(n for v in cut.values() for n in v).items())))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"): sys.exit(print(__doc__))
    main(sys.argv[1])
