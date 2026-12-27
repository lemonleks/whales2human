"""After the count, so exploratory. Why fewer buzzes by night among the faint whales, when the first recordings showed no difference?

    python3 after.py"""

import collections

import numpy as np

import after_tables
import night

SETS = after_tables.sets()


def tell(text, d, group, k=None, of="n"):
    k = np.ones(len(d["h"]), bool) if k is None else k
    q = night.ratio(d["night"][k], d["h"][k], d[of][k], d["date"][k], d[group][k])
    n, h, dark, g = d[of], d["h"], d["night"], d[group]
    k = k & np.isin(g, np.intersect1d(g[k & dark], g[k & ~dark]))  # only classes with night and day say something
    print(f"   {text}: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f}), {n[k & dark].sum():.0f} in {h[k & dark].sum():.0f} h by night, {n[k & ~dark].sum():.0f} in {h[k & ~dark].sum():.0f} h by day")


for name, d in SETS:
    by = collections.Counter()
    for x, v in zip(d["date"], d["n"]):
        by[x] += v
    most = [x for x, _ in by.most_common(3)]
    print(f"{name}: buzzes in an hour by night for each one by day")
    tell("as planned", d, "loud")
    tell("like recorder and month only", d, "month")
    tell("like loudness, distance and depth, alone or not", d, "place")
    tell("like noise", d, "quiet")
    tell("only nights and days of the same date", d, "nights")
    tell("without twilight", d, "loud", np.abs(d["height"]) > 6)
    tell("only buzzes in which the usual clicks stop", d, "loud", of="firm")
    tell("all rows of the rule, whatever the readers say", d, "loud", of="all")
    for k in (1, 3):
        tell(f"without the {k} date{'s' * (k > 1)} with the most buzzes ({', '.join(f'{x} {by[x]:.0f}' for x in most[:k])})", d, "loud", ~np.isin(d["date"], most[:k]))
    for parts in (10, 20):
        cut = np.array([np.searchsorted(np.quantile(d["db"][d["recorder"] == r], np.arange(1, parts) / parts), v) for r, v in zip(d["recorder"], d["db"])])
        d["fine"] = np.array([f"{m} {x}" for m, x in zip(d["month"], cut)])
        tell(f"{parts} classes of loudness", d, "fine")
    dark, yes, rows = d["night"], d["n"], d["all"]
    print(f"   of the rows of the rule both readers call a buzz: by night {yes[dark].sum() / rows[dark].sum():.0%} of {rows[dark].sum():.0f}, by day {yes[~dark].sum() / rows[~dark].sum():.0%} of {rows[~dark].sum():.0f}")
    print("   middle by night and by day: " + ", ".join(f"{t} {np.nanmedian(d[v][dark]):.1f} and {np.nanmedian(d[v][~dark]):.1f}" for t, v in (("clicks over the noise, dB", "db"), ("noise, dB", "noise"), ("depth, m", "depth"), ("distance, km", "km"))))
    print("   by the hour of the sun: " + ", ".join(f"{a:02d} to {a + 3:02d} {d['n'][k].sum() / d['h'][k].sum():.1f}" for a in range(0, 24, 3) for k in [(d["hour"] >= a) & (d["hour"] < a + 3)]))
    months = sorted({m[-6:] for m in d["month"]})
    print("   by month, buzzes and hours, night | day: " + ", ".join(f"{m} {d['n'][k & dark].sum():.0f} in {d['h'][k & dark].sum():.0f} | {d['n'][k & ~dark].sum():.0f} in {d['h'][k & ~dark].sum():.0f}" for m in months for k in [np.char.endswith(d["month"], m)]))
print("Both sets, by loudness of the usual clicks over the noise, dB: hours, buzzes in an hour by night and by day")
d = SETS[2][1]
for a, b in ((0, 12), (12, 15), (15, 18), (18, 21), (21, 25), (25, 99)):
    k = (d["db"] >= a) & (d["db"] < b)
    if k.sum():
        print(f"   {a} to {b}: " + ", ".join(f"{t} {d['h'][k & v].sum():.0f} h, {d['n'][k & v].sum():.0f}, {d['n'][k & v].sum() / max(d['h'][k & v].sum(), 1e-9):.2f}" for t, v in (("night", d["night"]), ("day", ~d["night"]))))
