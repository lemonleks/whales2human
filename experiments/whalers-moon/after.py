"""Checks chosen AFTER the score. python3 -I after.py LOGFILE"""
import csv, os, sys
import importlib.util as u
from datetime import date
import numpy as np
s = u.spec_from_file_location("moon", os.path.join(os.path.dirname(os.path.abspath(__file__)), "moon.py"))
m = u.module_from_spec(s); s.loader.exec_module(m)
np.set_printoptions(suppress=True, linewidth=150)
day, cat, info, _ = m.load(sys.argv[1])
fs = m.false_months(400)
off = lambda i: (i * 7.3) % m.SYN


def noise(table, names):
    R = {n: [] for n in names}
    for i, f in enumerate(fs):
        r = table.fit(names, f, off(i))
        for n in names:
            R[n].append(r[n][0])
    return {n: m.Noise(np.array(a)) for n, a in R.items()}


def line(name, fit, N):
    b = fit[0]
    print(f"{name:36s} events {fit[1]:6d}  b {np.round(b, 3)}  SD {np.round(np.sqrt(np.diag(N.V)), 3)}  p {N.p(b)[0]:.3f}"
          f"  swing {100*m.swing(b):.0f}%, limit {100*m.swing_limit(b, N.V):.0f}%", flush=True)


print("1. Parts of the daily logs, each with its own noise")
names = ("sperm", "struck", "first day", "squid")
nd = noise(day, names); fd = day.fit(names)
for n in names:
    line(n, fd[n], nd[n])
nc = noise(cat, ("sperm",))["sperm"]; fc = cat.fit(("sperm",))["sperm"]
line("sperm, catch charts", fc, nc)

print("2. Daily logs and catch charts joined")
Wd, Wc = np.linalg.inv(nd["sperm"].V), np.linalg.inv(nc.V)
A = np.linalg.inv(Wd + Wc)
join = lambda a, b: (A @ (Wd @ a.T + Wc @ b.T)).T
N = m.Noise(join(nd["sperm"].B, nc.B)); b = join(fd["sperm"][0], fc[0])
line("both", (b, fd["sperm"][1] + fc[1]), N)
z = b / np.sqrt(np.diag(N.V)); Z = N.B / np.sqrt(np.diag(N.V))
print("   each term in units of its noise:", np.round(z, 2), " false months with any term as large as the largest:",
      round(float((abs(Z).max(1) >= abs(z).max()).mean()), 3))

print("3. Seas apart (noon position)")
rows = {}; both = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r["Source"] in ("Maury", "CoML"):
        d = date(int(r["Year"]), int(r["Month"]), int(r["Day"])).toordinal()
        x = rows.setdefault((r["Source"], r["VoyageID"]), {}).setdefault(d, [None, None, set()])
        try:
            x[0], x[1] = float(r["Lat"]), float(r["Lon"])
        except ValueError:
            pass
        if r["Encounter"] != "NoEnc":
            x[2].add(r["Species"])
census = {v for a, v in rows if a == "CoML"}; books = {v for a, v in rows if a == "Maury"}
P = []
for src in ("Maury", "CoML"):
    for (a, v) in sorted(k for k in rows if k[0] == src):
        if a == "Maury" and v in census:
            continue
        la = lo = np.nan
        for d in sorted(rows[a, v]):
            x = rows[a, v][d]
            if x[0] is not None:
                la, lo = x[:2]
            P.append((la, lo))
P = np.array(P); assert len(P) == len(day.t)
la, lo = P.T
atl = ((lo > -70) & (lo < 20)) | ((la > 8) & (lo > -100) & (lo < 20))
for n, k in (("tropics, 23.5 S to 23.5 N", abs(la) <= 23.5), ("north of the tropics", la > 23.5), ("south of the tropics", la < -23.5),
             ("Atlantic", atl), ("Pacific and Indian Ocean", ~atl)):
    t = m.Table(day.v[k], day.t[k], {"sperm": day.y["sperm"][k]})
    line(n, t.fit(("sperm",))["sperm"], noise(t, ("sperm",))["sperm"])

print("4. Are the dates right? Voyages copied by both teams: sperm whale days of the Census found in Maury's rows, by shift")
for v in sorted(census & books):
    a, b_ = rows["CoML", v], rows["Maury", v]
    e = [d for d in a if "Sperm" in a[d][2]]
    hit = {h: sum(1 for d in e if d + h in b_ and "Sperm" in b_[d + h][2]) for h in range(-3, 4)}
    n = sum(1 for d in e if d in b_)
    pos = [(abs(a[d][0] - b_[d + h][0]) < .02, h) for h in (-1, 0, 1) for d in a if d + h in b_ and a[d][0] is not None and b_[d + h][0] is not None]
    print("  ", v, "days in both", len(set(a) & set(b_)), "| Census sperm days", n, "found at shift", hit,
          "| same latitude at shift -1, 0, +1:", [sum(p for p, h in pos if h == g) for g in (-1, 0, 1)])
