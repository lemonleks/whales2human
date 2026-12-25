"""Second program, own reading of the file. python3 -I check.py LOGFILE [false month in days]

Eight equal slices of the time between true new moons (Meeus 1998, chapter 49, main terms).
Voyages are cut into blocks of 30 dates from their first day. In each block the encounter days are
compared with the logged days per slice. Errors: whole voyages drawn again, 1,000 times."""
import sys, math, random, bisect
from datetime import date

ORD = 1721424.5


def new_moon(k):
    T = k / 1236.85
    j = 2451550.09766 + 29.530588861 * k + 0.00015437 * T * T
    M = math.radians(2.5534 + 29.10535670 * k)
    A = math.radians(201.5643 + 385.81693528 * k)
    F = math.radians(160.7108 + 390.67050284 * k)
    return j - .40720 * math.sin(A) + .17241 * math.sin(M) + .01608 * math.sin(2 * A) + .01039 * math.sin(2 * F)


NM = [new_moon(k) for k in range(-2700, -950)]
P = float(sys.argv[2]) if len(sys.argv) > 2 else None


def piece(day, lon):
    t = ORD + day - lon / 360
    if P:
        return int(((t - 2378500) / P % 1) * 8)
    i = bisect.bisect_right(NM, t) - 1
    return min(7, int(8 * (t - NM[i]) / (NM[i + 1] - NM[i])))


logs = {}
with open(sys.argv[1], encoding="utf-8") as fh:
    next(fh)
    for line in fh:
        c = line.rstrip("\n").split("\t")
        if c[12] not in ("Maury", "CoML", "Townsend"):
            continue
        try:
            d = date(int(c[6]), int(c[5]), int(c[4])).toordinal()
        except ValueError:
            continue
        rec = logs.setdefault((c[12], c[1]), {}).setdefault(d, ["", set()])
        rec[0] = c[3] or rec[0]
        if c[7] in ("Sight", "Strike"):
            rec[1].add(c[8])
coml = {v for s, v in logs if s == "CoML"}
maury = {v for s, v in logs if s == "Maury"}
BAL = {"Right", "Whale", "Finback", "Humpback", "Bowhead", "Gray", "Blue"}


def tally(kind, daily):
    out = []
    for (s, v), days in sorted(logs.items()):
        if daily != (s != "Townsend") or (s == "Maury" and v in coml) or (s == "Townsend" and (v in coml or v in maury)):
            continue
        a = min(days); lon = 0.0; blocks = {}
        for d in (sorted(days) if daily else range(a, max(days) + 1)):
            r = days.get(d)
            try:
                x = float(r[0]) if r else lon
                lon = x if abs(x) <= 180 else lon
            except ValueError:
                pass
            hit = bool(r) and (("Sperm" in r[1]) if kind == "sperm" else bool(BAL & r[1]))
            b = blocks.setdefault((d - a) // 30, [[0] * 8, [0] * 8])
            q = piece(d, lon); b[0][q] += 1; b[1][q] += hit
        o, e = [0.0] * 8, [0.0] * 8
        for n, y in blocks.values():
            if sum(n) >= 15 and sum(y):
                for i in range(8):
                    o[i] += y[i]; e[i] += n[i] * sum(y) / sum(n)
        if sum(o):
            out.append((o, e))
    return out


def ratio(rows):
    o = [sum(r[0][i] for r in rows) for i in range(8)]; e = [sum(r[1][i] for r in rows) for i in range(8)]
    return [a / b for a, b in zip(o, e)], o


rnd = random.Random(3)
print("slices from new moon: new, crescent, first quarter, gibbous, full, gibbous, last quarter, crescent (each starts at its name)")
for name, kind, daily in (("sperm, daily logs", "sperm", True), ("baleen, daily logs", "baleen", True),
                          ("sperm, catch charts", "sperm", False), ("baleen, catch charts", "baleen", False)):
    rows = tally(kind, daily); r, o = ratio(rows)
    draws = [ratio(rnd.choices(rows, k=len(rows)))[0] for _ in range(1000)]
    sd = [math.sqrt(sum((d[i] - r[i]) ** 2 for d in draws) / 1000) for i in range(8)]
    chi = sum(((a - 1) / s) ** 2 for a, s in zip(r, sd))
    print(f"{name}: {len(rows)} voyages, {int(sum(o))} days\n   days    " + " ".join(f"{int(x):6d}" for x in o)
          + "\n   ratio   " + " ".join(f"{x:6.3f}" for x in r) + "\n   SD      " + " ".join(f"{x:6.3f}" for x in sd)
          + f"\n   sum of squares {chi:.1f} (about 7 by chance)")
