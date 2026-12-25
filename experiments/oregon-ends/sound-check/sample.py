"""Which ends are to be compared with the sound. Drawn from the tables alone, before any sound was read again.

    python3 sample.py ../tracks       writes sample.csv (drawn and named ends) and slots.txt"""
import csv, os, sys
from datetime import datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, ".."))
import score

SEED, MOST = 2782, 114
BEFORE, AFTER = 180.0, 330.0
NAMED = [("2024-07-17T1825", 6), ("2024-07-18T1620", 7), ("2024-06-16T0015", 6), ("2024-06-23T0030", 8)]     # the maintainer's stretches, slots
utc = lambda s: datetime.strptime(s, "%Y-%m-%dT%H%M").replace(tzinfo=timezone.utc).timestamp()
name = lambda t: datetime.fromtimestamp(t // 300 * 300, timezone.utc).strftime("%Y-%m-%dT%H%M")
slots = lambda e: [name(t) for t in np.arange((e - BEFORE) // 300 * 300, e + AFTER, 300)]


def table(out):
    T = [dict(date=r["date"], stay=r["stay"], **{k: float(r[k]) for k in ("first", "last", "delay")}) for r in csv.DictReader(open(out + ".csv"))]
    for t, r in zip(T, csv.DictReader(open(os.path.join(HERE, "..", "ends.csv")))):
        t["flag"] = int(r["after_1_60"]) >= 0.5 * max(int(r["before_60_0"]), 1)
    return T


def pairs(T):
    """pairs of the score as rows of tracks.csv, and whether their ends are near"""
    out = []
    for i, p in enumerate(T):
        for j in range(i + 1, len(T)):
            q = T[j]
            if q["date"] == p["date"] and abs(p["delay"] - q["delay"]) >= score.APART and min(p["last"], q["last"]) - max(p["first"], q["first"]) >= score.SHARED:
                out.append((i, j, abs(p["last"] - q["last"]) <= score.NEAR))
    return out


if __name__ == "__main__":
    T = table(sys.argv[1])
    P = pairs(T)
    N = [[(i, j) for i, j, n in P if n and T[i]["flag"] + T[j]["flag"] == q] for q in range(3)]
    B = [[k for i, j, n in P if not n for k in (i, j) if T[k]["flag"] == q] for q in (False, True)]
    print(len(P), "pairs. Near, with 0, 1, 2 flagged ends:", *map(len, N), "- ends of other pairs, not flagged, flagged:", *map(len, B))
    rng, rows = np.random.default_rng(SEED), []
    for q, n in ((0, 6), (1, 5), (2, 3)):
        rows += [(f"N{q}", u, i) for u, k in enumerate(rng.choice(len(N[q]), n, replace=False)) for i in N[q][k]]
    b1, b0 = ([(f"B{q}", u, B[q][k]) for u, k in enumerate(rng.integers(0, len(B[q]), n))] for q, n in ((1, 12), (0, 17)))
    need = lambda r: sorted({s for *_, i in r for s in slots(T[i]["last"])})
    turn = [b0, b1]
    while len(need(rows + b1 + b0)) > MOST:
        turn[0].pop()
        turn.reverse()
    rows += b1 + b0
    chosen, named = need(rows), []
    for s, n in NAMED:
        a = utc(s)
        named += [name(a + 300 * k) for k in range(n)]
        rows += [("named " + s, u, i) for u, i in enumerate(i for i, t in enumerate(T) if a <= t["last"] <= a + 300 * n - AFTER)]
    every = sorted({*chosen, *named, "2024-06-16T1005"})
    with open(os.path.join(HERE, "sample.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stratum", "unit", "row", "date", "last", "delay", "flag", "from", "to"])
        for a, u, i in rows:
            t = T[i]
            w.writerow([a, u, i, t["date"], t["last"], t["delay"], int(t["flag"]), slots(t["last"])[0], slots(t["last"])[-1]])
    with open(os.path.join(HERE, "slots.txt"), "w") as f:
        f.write("\n".join(every) + "\n")
    print(len(chosen), "slots for the random sample,", len(named), "named,", len(every), "in all. Drawn:", {s: sum(r[0] == s for r in rows) for s in dict.fromkeys(r[0] for r in rows)})
