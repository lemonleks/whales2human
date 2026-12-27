"""After the count of fainter_count.py, so exploratory: how many buzzes are counted in all if every whale is so many dB fainter? Draws fainter.png

    python3 fainter_after.py

Found again, as in the count, follows single buzzes. Of those that were just heard some are lost by chance while others appear, so the sum of all is the fairer number for somebody who counts"""

import csv

import matplotlib
import numpy as np

import again
import fainter_count as F
import night

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

first, copy = again.load(again.FIRST), F.copies()
days = np.unique(first["date"])
rng = np.random.default_rng(5)
take = np.c_[np.ones(len(days)), np.stack([np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) for _ in range(2000)], 1)]


def by_day(d, k, v):
    return np.bincount(np.searchsorted(days, d["date"][k]), v[k], len(days))


def share(top, low):
    q = (top @ take) / (low @ take)
    return q[0], *np.percentile(q[1:], (2.5, 97.5))


def kinds(d, k):
    """Buzzes in minutes of whales 600 m deep or deeper, and less than 400 m"""
    return {"600 m or deeper": k & (d["depth"] >= 600), "400 to 600 m": k & (d["depth"] >= 400) & (d["depth"] < 600), "less than 400 m": k & (d["depth"] < 400)}


assert set(copy["date"]) <= set(days)
every = np.ones(len(first["h"]), bool)
base, rows = by_day(first, every, first["n"]), []
print(f"In the originals {first['n'].sum():.0f} buzzes for both readers in {first['h'].sum():.0f} h of following. In the copies:")
for db in F.LEVELS:
    k = copy["level"] == db
    q, hours = share(by_day(copy, k, copy["n"]), base), share(by_day(copy, k, copy["h"]), by_day(first, every, first["h"]))
    firm = share(by_day(copy, k, copy["all"]), by_day(first, every, first["all"]))
    top, low = (by_day(copy, k, copy["n"]) @ take) / (by_day(copy, k, copy["h"]) @ take), (base @ take) / (by_day(first, every, first["h"]) @ take)
    an_hour = (top / low)[0], *np.percentile((top / low)[1:], (2.5, 97.5))
    rows.append(dict(db_taken=db, buzzes=f"{copy['n'][k].sum():.0f}", share=f"{q[0]:.3f}", low=f"{q[1]:.3f}", high=f"{q[2]:.3f}", share_in_an_hour_of_following=f"{an_hour[0]:.3f}", an_hour_low=f"{an_hour[1]:.3f}", an_hour_high=f"{an_hour[2]:.3f}", share_of_hours_followed=f"{hours[0]:.3f}", share_of_rows_of_the_rule=f"{firm[0]:.3f}"))
    print(f"   {db} dB less: {copy['n'][k].sum():.0f} buzzes, {q[0]:.0%} ({q[1]:.0%} to {q[2]:.0%}). In an hour of following {an_hour[0]:.0%} ({an_hour[1]:.0%} to {an_hour[2]:.0%}). Hours of following {hours[0]:.0%}. All rows of the rule {firm[0]:.0%} ({firm[1]:.0%} to {firm[2]:.0%})")
    print("      by the depth of the whale: " + ", ".join(f"{name} {copy['n'][kinds(copy, k)[name]].sum():.0f} of {first['n'][v].sum():.0f}" for name, v in kinds(first, every).items()))
with open(F.COPIES / "left.csv", "w", newline="") as f:
    o = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    o.writeheader()
    o.writerows(rows)
v = np.array([[float(r[x]) for x in ("share", "low", "high")] for r in rows])
x = np.array(F.LEVELS, float)
slope = (x @ np.log(v[:, 0])) / (x @ x)
print(f"One rate for all four: {np.exp(3 * slope):.0%} are left for each 3 dB, half for each {np.log(.5) / slope:.1f} dB")

print("How many times as many would have to be counted to put it right, beside the formula of Thode and others 2014 for whales in a layer and for whales in the whole volume: " + ", ".join(
    f"{db} dB {1 / q:.1f} ({1 / high:.1f} to {1 / low:.1f}) | {10 ** (db / 10):.1f} | {10 ** (db * .15):.1f}" for db, (q, low, high) in zip(F.LEVELS, v)))
middle = {}
for rec in sorted(set(first["recorder"])):
    for r in night.table(night.TABLES / "whales" / f"{rec}.csv.gz"):
        if r["loud"]:
            middle[rec, r["recording"]] = max(middle.get((rec, r["recording"]), 0), float(r["loud"]))
print("Not the same loss everywhere: buzzes counted of the original in recordings whose loudest whale has, in the middle of its track,")
for name, a, b in (("under 30 dB", 0, 30), ("30 dB or more", 30, 99)):
    here, there = (np.array([a <= middle[r, s] < b for r, s in zip(x["recorder"], x[key])]) for x, key in ((first, "recording"), (copy, "first")))
    print(f"   {name}: " + ", ".join(f"{db} dB less {copy['n'][there & (copy['level'] == db)].sum():.0f} of {first['n'][here].sum():.0f}, {copy['n'][there & (copy['level'] == db)].sum() / first['n'][here].sum():.0%}" for db in F.LEVELS))
print("Of the single buzzes both readers find again, by the level of the buzz itself in the original, dB over the noise (as in ../closing-in/single.md)")
out, _ = F.found_again(copy)
for name, a, b in (("under 11", 0, 11), ("11 to 13", 11, 13), ("13 to 16", 13, 16), ("16 or more", 16, 99)):
    print(f"   {name}: " + ", ".join(f"{db} dB less {out['both'][m].sum()} of {m.sum()}, {out['both'][m].mean():.0%}" for db in F.LEVELS for m in [(out["db"] == db) & (out["strong"] >= a) & (out["strong"] < b)]))
d, _ = F.together()
print("The question of the plan with other recordings as the real ones and copies of whales that were loud themselves (number 5 of the plan), once more")
F.tell("only real ones of dates from which nothing was copied", F.ratio(d, d["apart"] & ~(d["real"] & np.isin(d["date"], days))))
_, at, w = night.draws(d["date"], 5, 2000)
fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [1, 1.35]}, layout="constrained")
a.bar(range(5), np.r_[100, 100 * v[:, 0]], color=["#9aa5ad", *["#2b7a9e"] * 4], width=.72)
a.errorbar(range(1, 5), 100 * v[:, 0], 100 * np.abs(v[:, 1:].T - v[:, 0]), fmt="none", ecolor="#222", lw=1.2, capsize=3)
for i, (q, top) in enumerate(zip(np.r_[1, v[:, 0]], np.r_[1, v[:, 2]])):
    a.text(i, 100 * top + 2, f"{100 * q:.0f}", ha="center", fontsize=12, fontweight="bold")
a.set_xticks(range(5), ["as it was", "3 dB", "6 dB", "9 dB", "12 dB"])
a.set(ylim=(0, 112), ylabel="Buzzes counted, % of the original", xlabel="Whale made fainter by")
for side, colour, name, shift in ((d["real"], "#444f57", "real whales", -.2), (~d["real"] & d["asked"], "#e08a2c", "louder whales made as faint", .2)):
    y = []
    for c in range(len(F.CUTS)):
        k = side & (d["class"] == c)
        with np.errstate(divide="ignore", invalid="ignore"):
            q = (np.bincount(at[k], d["n"][k], w.shape[0]) @ w) / (np.bincount(at[k], d["h"][k], w.shape[0]) @ w)
        y.append((q[0], *np.nanpercentile(q[1:], (2.5, 97.5))))
    y = np.array(y)
    b.errorbar(np.arange(len(y)) + shift, y[:, 0], np.abs(y[:, 1:].T - y[:, 0]), fmt="o", ms=8, color=colour, lw=1.6, capsize=4, label=name)
    for i, q in enumerate(y):
        b.text(i + shift + .07, q[0], f"{q[0]:.1f}", va="bottom", fontsize=10, color=colour)
b.set_xticks(range(len(F.CUTS)), F.NAMES[:-1])
b.set(ylim=(0, None), xlabel="Usual clicks over the noise, dB", ylabel="Buzzes heard in an hour of following")
b.legend(frameon=False, loc="upper left")
for q in (a, b):
    q.spines[["top", "right"]].set_visible(False)
plt.savefig("fainter.png", dpi=110)
