"""Reviewer's own count, written from the text of plan.md without importing or copying spoken.py.
Part 1 repeats the main comparison. Part 2 attacks it.  python -I check_review.py COML ATLAS"""
import csv
import glob
import json
import re
import sys
from collections import defaultdict
from datetime import date
from math import sqrt

import numpy as np

A, B = sys.argv[1:3]
HUNT = {"sperm", "right", "bowhead", "humpback", "gray", "whale"}
WORDS = re.compile(r"\bgam|spoke|on board|aboard|captain|capt\.|report|letters|clean|no oil|nothing|no thing|no whales|no new", re.I)
WORDS2 = re.compile(r"\bspoke?k?e|\bspock|\bgam|months? out|report|(came|went) on ?board", re.I)
rng = np.random.default_rng(77)


def tsv(name):
    with open(f"{A}/coml_{name}_download_20180104.txt", encoding="utf-8", errors="replace") as f:
        yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)


def daynum(r):
    """Date if it is readable, else the day count of the file (days since 1 January 1600)."""
    try:
        return date(int(r["Year"]), int(r["Month"]), int(r["Day"])).toordinal()
    except ValueError:
        return int(r["Jul"]) + date(1600, 1, 1).toordinal() if r["Jul"].isdigit() else -1


# voyage -> day number -> set of marks
S = defaultdict(lambda: defaultdict(set))
SET = {}
for r in tsv("locations"):
    k = daynum(r)
    m = S[r["VoyageID"]][k]
    SET[r["VoyageID"]] = 1
    if "log" not in m and r["Location"].startswith("AtSea"):
        m.add("sea")
    m.add("log")
for r in tsv("spoken"):
    k = daynum(r)
    m = S[r["VoyageID"]][k]
    m.add("ship")
    if any(r[c].strip() not in ("", "NA", "NULL") for c in ("MonthsSpo", "SpermSpo", "WhaleSpo", "Unspecified")) or WORDS.search(r["Commentx"]):
        m.add("talk")
for r in tsv("whales"):
    if r["Enc"] == "Dead":
        continue
    k = daynum(r)
    m, s = S[r["VoyageID"]][k], r["Species"].lower()
    if s in HUNT:
        m.add("whale")
        if r["Enc"] == "Strike":
            m.add("struck")
    if s in ("finback", "blue"):
        m.add("fin")
first = set(SET)
for p in sorted(glob.glob(f"{B}/voyages/*.json")):
    v = json.load(open(p, encoding="utf-8"))
    if v["id"] in first:
        continue
    SET[v["id"]] = 2
    for d in v["days"]:
        m, t = S[v["id"]][date.fromisoformat(d["date"]).toordinal()], d.get("entry") or ""
        if t and not ({"covered_by", "missing", "through"} & set(d)):
            m.add("log")
            if d["where"] == "at sea":
                m.add("sea")
            if d["where"] == "near land":
                m |= {"sea", "near land"}
        ships = [q for q in d.get("moments", []) if q["kind"] == "ship"]
        if ships:
            m.add("ship")
            if any(q["months_out"] is not None for q in ships) or WORDS2.search(t):
                m.add("talk")
        for e in d["events"]:
            s = e["species"] or "whale"
            if s in HUNT:
                m.add("whale")
                if e["outcome"] in ("caught", "lost"):
                    m.add("struck")
            if s in ("finback", "blue"):
                m.add("fin")

for days in S.values():
    days.pop(-1, None)
# arrays
V = {}
for v, days in S.items():
    lo, n = min(days), max(days) - min(days) + 1
    o = {k: np.zeros(n, bool) for k in ("log", "sea", "ship", "talk", "whale", "struck", "fin", "near land")}
    for k, marks in days.items():
        for x in marks:
            o[x][k - lo] = True
    o["calm"] = o["whale"] & ~o["struck"]
    V[v] = o


def ok(o, w=3, sea="sea"):
    g, out = o[sea] & o["log"], np.ones(len(o["log"]), bool)
    if len(g) <= 2 * w:
        return ~out
    for d in range(-w, w + 1):
        s = np.zeros_like(g)
        if d >= 0:
            s[:len(g) - d] = g[d:]
        else:
            s[-d:] = g[:d]
        out &= s
    return out


def tab(pick, what="whale", lags=(1, 2, 3), only=None):
    T = []
    for v, o in V.items():
        if only and SET.get(v, 1) != only:
            continue
        t = np.flatnonzero(pick(o))
        t = t[(t >= max(lags)) & (t + max(lags) < len(o["log"]))]
        if len(t):
            T.append((len(t), sum(o[what][t - k].sum() for k in lags), sum(o[what][t + k].sum() for k in lags)))
    return np.array(T, float)


def g(T):
    b, a = T[..., 1].sum(-1), T[..., 2].sum(-1)
    return 2 * (a - b) / (a + b)


def draws(T, n=4000):
    return g(T[rng.integers(0, len(T), (n, len(T)))])


def show(name, T):
    q = np.percentile(draws(T), (2.5, 97.5))
    d = T[:, 2] - T[:, 1]
    d = d[d != 0]
    f = np.abs((rng.integers(0, 2, (20000, len(d))) * 2 - 1) @ d) >= abs(d.sum())
    print(f"{name:52s} {int(T[:, 0].sum()):5d} {len(T):4d} {int(T[:, 1].sum()):5d} {int(T[:, 2].sum()):5d}  {g(T):+.3f} ({q[0]:+.3f} to {q[1]:+.3f})  p {(1 + f.sum()) / 20001:.4f}")


talk = lambda o: o["talk"] & ok(o)
mute = lambda o: o["ship"] & ~o["talk"] & ok(o)
print("PART 1. The plan's comparison, own program")
print(f"{'':52s} talks voy. before after gain")
show("both sets", tab(talk))
show("first set", tab(talk, only=1))
show("second set", tab(talk, only=2))
show("finback and blue", tab(talk, "fin"))
show("whales, none struck that day", tab(talk, "calm"))
P, C, F = tab(talk), tab(talk, "calm"), tab(talk, "fin")
print(f"share of draws with a rise when none struck {np.mean(draws(C) > 0):.3f} (0.90 asked)")

print("\nPART 2. Attacks (all chosen after the result)")
print("a. Does it need a talk? Differences drawn over voyages together")


def pair(name, p1, w1, p2, w2):
    R = []
    for o in V.values():
        row = []
        for p, w in ((p1, w1), (p2, w2)):
            t = np.flatnonzero(p(o))
            row += [sum(o[w][t - k].sum() for k in (1, 2, 3)), sum(o[w][t + k].sum() for k in (1, 2, 3))]
        if sum(row):
            R.append(row)
    R = np.array(R, float)
    f = lambda X: 2 * (X[..., 1].sum(-1) - X[..., 0].sum(-1)) / (X[..., 1].sum(-1) + X[..., 0].sum(-1)) - 2 * (X[..., 3].sum(-1) - X[..., 2].sum(-1)) / (X[..., 3].sum(-1) + X[..., 2].sum(-1))
    b = f(R[rng.integers(0, len(R), (4000, len(R)))])
    q = np.percentile(b, (2.5, 97.5))
    print(f"   {name:50s} {f(R):+.3f} ({q[0]:+.3f} to {q[1]:+.3f}), share of draws above 0 {np.mean(b > 0):.3f}")


show("   another ship, no proof of talk", tab(mute))
show("   another ship, talk or not", tab(lambda o: o["ship"] & ok(o)))
pair("talk less no proof of talk", talk, "whale", mute, "whale")
pair("harpoon days less days without harpoon", talk, "struck", talk, "calm")

print("b. Same day counted more than once")
u = [0, 0]
c = [0, 0, 0]
for o in V.values():
    t = np.flatnonzero(talk(o))
    b, a = {x - k for x in t for k in (1, 2, 3)}, {x + k for x in t for k in (1, 2, 3)}
    u[0] += sum(o["whale"][x] for x in b)
    u[1] += sum(o["whale"][x] for x in a)
    c[0] += sum(o["whale"][x] for x in b - a)
    c[1] += sum(o["whale"][x] for x in a - b)
    c[2] += sum(o["whale"][x] for x in a & b)
print(f"   different whale days: before {u[0]}, after {u[1]}; {c[2]} of them are in both columns; only before {c[0]}, only after {c[1]}")

print("c. Farther off, where no news of three days should show")
for l in ((4, 5, 6, 7), tuple(range(8, 15)), tuple(range(15, 31)), tuple(range(31, 61))):
    for w in ("whale", "fin"):
        show(f"   {w}, days {l[0]} to {l[-1]}, all logged at sea" if l[-1] < 15 else f"   {w}, days {l[0]} to {l[-1]}, gaps allowed", tab((lambda o, l=l: o["talk"] & ok(o, l[-1])) if l[-1] < 15 else talk, w, l))

print("d. Edge of a stretch at sea: gain expected from days since the stretch began (days with no ship within 3 days)")
def since(o):
    g0, s, k = o["sea"] & o["log"], np.zeros(len(o["log"]), int), 0
    for i, x in enumerate(g0):
        k = k + 1 if x else 0
        s[i] = k
    return s
def until(o):
    r = {k: x[::-1] for k, x in o.items()}
    return since(r)[::-1]
bins = np.array([0, 1, 3, 6, 10, 15, 25, 40, 60, 100, 9999])
for name, f in (("since start", since), ("before end", until)):
    n, k = np.zeros(11), np.zeros(11)
    for o in V.values():
        near = np.convolve(o["ship"].astype(int), np.ones(7, int), "same") > 0 if len(o["ship"]) >= 7 else o["ship"]
        q = np.flatnonzero(o["sea"] & o["log"] & ~near)
        z = np.digitize(f(o)[q], bins)
        n += np.bincount(z, minlength=11); k += np.bincount(z, o["whale"][q], minlength=11)
    rate = k / np.maximum(n, 1)
    a = b = 0
    for o in V.values():
        t, z = np.flatnonzero(talk(o)), np.digitize(f(o), bins)
        a += sum(rate[z[t + j]].sum() for j in (1, 2, 3)); b += sum(rate[z[t - j]].sum() for j in (1, 2, 3))
    print(f"   {name}: rate by bin {np.round(rate[1:], 3)}; expected gain {2 * (a - b) / (a + b):+.4f}")
for lim in (10, 20, 30):
    show(f"   talks {lim} or more days inside a stretch", tab(lambda o: talk(o) & (since(o) > lim) & (until(o) > lim)))

print("e. Another null: flip blocks, not voyages; and real whales moved against the talks")
for L in (15, 30, 90):
    d = []
    for o in V.values():
        t = np.flatnonzero(talk(o))
        x = sum(o["whale"][t + k].astype(int) - o["whale"][t - k] for k in (1, 2, 3))
        for q in set(t // L):
            d.append(x[t // L == q].sum())
    d = np.array([x for x in d if x])
    z = np.abs((rng.integers(0, 2, (10000, len(d)), dtype=np.int8) * 2 - 1) @ d) >= abs(d.sum())
    print(f"   blocks of {L} days: p {(1 + z.sum()) / 10001:.4f}")
T0, G, tot = P, [], []
for _ in range(1000):
    a = b = 0
    for o in V.values():
        t, n = np.flatnonzero(talk(o)), len(o["log"])
        if not len(t):
            continue
        m = min(60, n // 3)
        x = np.roll(o["whale"], int(rng.integers(m, max(n - m, m + 1)))) & o["sea"] & o["log"]
        a += sum(x[t + k].sum() for k in (1, 2, 3)); b += sum(x[t - k].sum() for k in (1, 2, 3))
    G.append(2 * (a - b) / (a + b)); tot.append(a + b)
G = np.array(G)
w = sqrt(np.mean(tot) / (P[:, 1:].sum()))
print(f"   whales moved: mean {G.mean():+.4f}, sd {G.std():.4f} on {np.mean(tot):.0f} whale days; sd scaled to the real {P[:, 1:].sum():.0f} days {G.std() * w:.4f}; seen gain is {(g(P) - G.mean()) / (G.std() * w):.2f} such sd; as large or larger unscaled {np.mean(np.abs(G) >= g(P)):.3f}")

print("f. Other readings of the plan")
for o in V.values():
    o["open"] = o["sea"] & ~o["near land"]
show("   'near land' days not counted as at sea", tab(lambda o: o["talk"] & ok(o, sea="open")))
show("   ... second set alone", tab(lambda o: o["talk"] & ok(o, sea="open"), only=2))
lone = lambda o: talk(o) & (np.convolve(o["ship"].astype(int), np.ones(7, int), "same") == 1)
show("   lone talks (the usual test uses only these)", tab(lone))
first_of = lambda o: talk(o) & ~np.r_[False, o["ship"][:-1]] & ~np.r_[False, False, o["ship"][:-2]] & ~np.r_[False, False, False, o["ship"][:-3]]
last_of = lambda o: talk(o) & ~np.r_[o["ship"][1:], False] & ~np.r_[o["ship"][2:], False, False] & ~np.r_[o["ship"][3:], False, False, False]
show("   no ship in the 3 days before", tab(first_of))
show("   no ship in the 3 days after", tab(last_of))

print("g. The finback fall: a step at the talk or a slow change over the voyage? And harpoon days farther off")
for l in ((1, 2, 3), tuple(range(4, 8)), tuple(range(8, 15)), tuple(range(15, 31)), tuple(range(31, 61))):
    near_ok = (lambda o, l=l: ok(o, l[-1])) if l[-1] < 15 else ok
    for w, p, nm in (("fin", lambda o: o["ship"] & ~o["talk"] & near_ok(o), "no proof of talk"), ("struck", lambda o: o["talk"] & near_ok(o), "talk")):
        show(f"   {w}, {nm}, days {l[0]} to {l[-1]}", tab(p, w, l))
R = []
for o in V.values():
    t = np.flatnonzero(talk(o))
    if len(t):
        R.append([sum(o[w][t + s * k].sum() for k in (1, 2, 3)) for w in ("whale", "fin") for s in (-1, 1)])
R = np.array(R, float)
b = R[rng.integers(0, len(R), (20000, len(R)))].sum(1)
bw, bf = (2 * (b[:, i + 1] - b[:, i]) / (b[:, i + 1] + b[:, i]) for i in (0, 2))
print(f"   finback gate: share of draws with whales above finbacks {np.mean(bw > bf):.3f}; the same draws with the finback fall taken out (centred on 0) {np.mean(bw > bf - bf.mean()):.3f} (0.90 asked)")
R = R[np.argsort(R[:, 3] - R[:, 2])]
for n in (1, 3, 5, 10):
    q = R[n:].sum(0)
    print(f"   finbacks without the {n} voyages with the largest fall: {q[2]:.0f} to {q[3]:.0f}, {2 * (q[3] - q[2]) / (q[3] + q[2]):+.3f}")

print("h. How sure is the yardstick? Same formula as after.py, at the ends of the 95% range of the gain")
from math import erf  # noqa: E402
phi = lambda x: .5 * (1 + erf(x / sqrt(2)))
se, n = np.std(draws(P)), P[:, 0].sum()
lo, hi = np.percentile(draws(P), (2.5, 97.5))
for x in (lo, g(P), hi):
    s = se * sqrt(n / 1000)
    print(f"   gain {x:.3f}: 1,000 talks find it in {100 * (phi(x / s - 1.96) + phi(-x / s - 1.96)):.0f}% of tries; 80% needs {n * (2.8 * se / x) ** 2:.0f} talks")
