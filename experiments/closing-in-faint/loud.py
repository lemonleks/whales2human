"""How loud must a whale be for its buzzes to be heard? After the count, a description of both sets together, no vote

    python3 loud.py      writes loud.csv and loud.png"""

import csv

import matplotlib
import numpy as np

import after_tables
import night

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CUTS = (0, 15, 18, 21, 24, 27, 30, 35, 99)
d = after_tables.both()
_, at, take = night.draws(d["date"], 5, 2000)


def rate(k, n):
    """Per hour of following, with 95% from whole dates"""
    per = lambda v: np.bincount(at[k], v[k], take.shape[0]) @ take
    with np.errstate(divide="ignore", invalid="ignore"):
        q = per(n) / per(d["h"])
    return q[0], *np.nanpercentile(q[1:], (2.5, 97.5))


rows = []
deep = d["depth"] >= 600
for a, b in zip(CUTS, CUTS[1:]):
    k = (d["db"] >= a) & (d["db"] < b)
    q, other = rate(k, d["n"]), rate(k, d["all"] - d["n"])
    rows.append(dict(loud_from_db=a, loud_to_db=b if b < 99 else "", hours=f"{d['h'][k].sum():.1f}", dates=len(set(d["date"][k])), buzzes=f"{d['n'][k].sum():.0f}", per_hour=f"{q[0]:.2f}", low=f"{q[1]:.2f}", high=f"{q[2]:.2f}",
                     not_a_buzz_for_both_per_hour=f"{other[0]:.2f}", hours_600_m_or_deeper=f"{d['h'][k & deep].sum():.1f}", per_hour_600_m_or_deeper=f"{d['n'][k & deep].sum() / max(d['h'][k & deep].sum(), 1e-9):.2f}"))
    print(f"{a} to {b} dB: {rows[-1]['hours']} h on {rows[-1]['dates']} dates, {rows[-1]['buzzes']} buzzes, {q[0]:.2f} an hour ({q[1]:.2f} to {q[2]:.2f}), rows that are not a buzz for both {other[0]:.2f} ({other[1]:.2f} to {other[2]:.2f}); "
          f"600 m or deeper {d['n'][k & deep].sum():.0f} in {d['h'][k & deep].sum():.1f} h, {d['n'][k & deep].sum() / max(d['h'][k & deep].sum(), 1e-9):.2f}")
with open("loud.csv", "w", newline="") as f:
    o = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    o.writeheader()
    o.writerows(rows)
for text, k in (("21 dB or more", d["db"] >= 21), ("less", d["db"] < 21)):
    print(f"{text}: {d['h'][k].sum() / d['h'].sum():.0%} of the hours, {d['n'][k].sum() / d['n'].sum():.0%} of the buzzes")

print("Is it the whale or the moment? How often louder minutes hold a buzz for each time that fainter ones do")
every = np.full(len(d["h"]), "all")
for limit in (21, 30):
    for text, group in (("all minutes together", every), ("only minutes of the same whale, in the same ten minutes", d["whale"])):
        q = night.ratio(d["db"] >= limit, d["h"], d["n"], d["date"], group)
        print(f"   {limit} dB or more against less, {text}: {q[0]:.1f} ({q[1]:.1f} to {q[2]:.1f})")
print("The loudness of the minute before, which holds no row of the rule itself: buzzes in an hour")
minute = np.array([int((t - night.start(s)).total_seconds() // 60) for t, s in zip(d["when"], d["recording"])])
where = {(w, m): i for i, (w, m) in enumerate(zip(d["whale"], minute))}
pairs = np.array([(where[w, m - 1], i) for (w, m), i in where.items() if (w, m - 1) in where and not d["all"][where[w, m - 1]]])
for a, b in zip((0, 15, 18, 21, 24, 27, 30), (15, 18, 21, 24, 27, 30, 99)):
    k = (d["db"][pairs[:, 0]] >= a) & (d["db"][pairs[:, 0]] < b)
    i = np.zeros(len(d["h"]), bool)
    i[pairs[k, 1]] = True
    q = rate(i, d["n"])
    print(f"   {a} to {b} dB: {d['n'][i].sum():.0f} in {d['h'][i].sum():.1f} h, {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
print("Share of the minutes with a depth in which the whale is 600 m deep or deeper: " + ", ".join(f"{t} {np.mean(d['depth'][k & np.isfinite(d['depth'])] >= 600):.0%}" for t, k in (("under 21 dB", d["db"] < 21), ("21 to 30", (d["db"] >= 21) & (d["db"] < 30)), ("30 or more", d["db"] >= 30))))
fig, ax = plt.subplots(figsize=(8, 4.2))
v = np.array([[float(r[x]) for x in ("per_hour", "low", "high")] for r in rows])
ax.bar(range(len(rows)), v[:, 0], color="#2b7a9e", width=.75)
ax.errorbar(range(len(rows)), v[:, 0], np.abs(v[:, 1:].T - v[:, 0]), fmt="none", ecolor="#222", lw=1.2, capsize=3)
for i, r in enumerate(rows):
    ax.text(i, v[i, 2] + .15, f"{v[i, 0]:.1f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
ax.set_xticks(range(len(rows)), [(f"{r['loud_from_db']} to {r['loud_to_db']}" if r["loud_from_db"] and r["loud_to_db"] else f"under {r['loud_to_db']}" if r["loud_to_db"] else f"{r['loud_from_db']} or more") + f"\n{float(r['hours']):.0f} h" for r in rows])
ax.set_xlabel("How far the usual clicks of the whale stand over the noise, dB. Below: hours of following")
ax.set_ylabel("Buzzes heard in an hour of following")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("loud.png", dpi=110)
