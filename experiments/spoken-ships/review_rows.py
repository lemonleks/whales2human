"""Rows added after the review, 25 December 2026. Nothing here was planned.  python -I review_rows.py COML ATLAS"""
import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spoken as S  # noqa: E402

A, B = sys.argv[1:3]
V = S.load_both(A, B)
rng = np.random.default_rng(2512)

print("1. Were finback and blue whales hunted? Entries of the first set, all days")
c = Counter(r["Enc"] for r in S.rows(A, "whales") if r["Species"] in S.FIN)
print("  ", dict(c.most_common()), "all", sum(c.values()))

print("\n2. Is the finback fall a step at the talk or a slow fall? Slow fall per day of distance, carried back to days 1 to 3")
P = {v: S.meetings(o, "every") for v, o in V.items()}


def far(what, lags):
    a = b = 0
    for v, t in P.items():
        o = V[v]
        t = t[(t >= max(lags)) & (t + max(lags) < o["n"])]
        a += sum(int(o[what][t + k].sum()) for k in lags)
        b += sum(int(o[what][t - k].sum()) for k in lags)
    return 2 * (a - b) / (a + b)


print(f"   seen on days 1 to 3: {far('fin', (1, 2, 3)):+.3f}")
for lo, hi in ((15, 30), (31, 60)):
    g = far("fin", range(lo, hi + 1))
    print(f"   days {lo} to {hi}: {g:+.3f}; a steady fall of that size gives {g * 2 / ((lo + hi) / 2):+.3f} on days 1 to 3")

print("\n3. What the main measures tried before the plan give on the real whales, with the limits for 'no' in force at the time (0.25, then 0.14)")
for name, kind, limit in (("lone talks, limit 0.25", "talk", .25), ("lone talks, limit 0.14", "talk", .14), ("as many ships before as after", "even", .14), ("every talk, the plan", "every", .14)):
    S.LIMIT = limit
    out, q = S.verdict(V, rng, kind=kind)
    print(f"   {name:32s} {q['meetings']:5d} talks  {q['g']:+.3f} ({q['lo']:+.3f} to {q['hi']:+.3f})  p {q['p']:.4f}  {out}")
S.LIMIT = .14

print("\n4. Power by number of talks, at the seen gain and at the ends of its 95% range (same formula as after.py)")
from math import erf, sqrt  # noqa: E402
phi = lambda x: .5 * (1 + erf(x / sqrt(2)))
T = S.table(V, "hunted", "every")
b = S.boot(T, rng, 20000)
se, n = b.std(), T[:, 0].sum()
ends = (np.percentile(b, 2.5), S.ratio(T), np.percentile(b, 97.5))
print("   gain            " + "".join(f"{g:9.3f}" for g in ends))
for m in (100, 300, 1000, 3000):
    s = se * sqrt(n / m)
    print(f"   {m:5d} talks     " + "".join(f"{100 * (phi(g / s - 1.96) + phi(-g / s - 1.96)):8.0f}%" for g in ends))
print("   talks for 80%   " + "".join(f"{n * ((1.96 + .8416) * se / g) ** 2:9.0f}" for g in ends))

print("\n5. Rules that stood only in the program, read the other way (second set)")
import glob  # noqa: E402
import json  # noqa: E402
from datetime import date  # noqa: E402
span = {}
for r in S.rows(A, "locations"):
    if r["Jul"].isdigit():
        j = int(r["Jul"])
        lo, hi = span.get(r["VoyageID"], (j, j))
        span[r["VoyageID"]] = (min(lo, j), max(hi, j))
print("   voyages of the first set dropped for a span above 3,000 days:", sum(hi - lo + 1 > 3000 for lo, hi in span.values()))
nameless = caught = both = 0
for path in glob.glob(f"{B}/voyages/*.json"):
    v = json.load(open(path, encoding="utf-8"))
    o = V.get(v["id"])
    if o is None or o["set"] == 0:
        continue
    o["named"], o["only_caught"] = np.zeros(o["n"], bool), np.zeros(o["n"], bool)
    for x in v["days"]:
        i = date.fromisoformat(x["date"]).toordinal() - o["d0"]
        for e in x["events"]:
            o["named"][i] |= e["species"] in S.HUNTED_ATLAS and e["species"] is not None
            o["only_caught"][i] |= e["species"] in S.HUNTED_ATLAS and e["outcome"] == "caught"
for o in V.values():
    if o["set"] == 0:
        o["named"], o["only_caught"] = o["hunted"], o["struck"]
    o["calm2"] = o["hunted"] & ~o["only_caught"]
print(f"{'':46s} talks voy. before after")
S.row("   as in the program", T, rng)
S.row("   whales without a species left out", S.table(V, "named", "every"), rng)
S.row("   none harpooned, struck = caught or lost", S.table(V, "nostrike", "every"), rng)
C = S.table(V, "calm2", "every")
S.row("   none harpooned, struck = caught alone", C, rng)
print(f"   share of draws with a rise when none harpooned: {np.mean(S.boot(S.table(V, 'nostrike', 'every'), rng, 20000) > 0):.3f}, with caught alone {np.mean(S.boot(C, rng, 20000) > 0):.3f} (0.90 asked)")
