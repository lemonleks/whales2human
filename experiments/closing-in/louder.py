"""Is the loudest whale louder in the minute before one with a buzz? A question that one hydrophone can answer, too. Blake Escarpment, after the counts, so exploratory

    python3 louder.py"""

import collections

import numpy as np

from far import HERE, drawn, table

RECORDERS = "BLE2018-384", "BLE2019-705"

read = {(r["recorder"], r["recording"]) for r in table(HERE / "whales.csv")}
loud = collections.defaultdict(dict)  # the middle level of the usual clicks of the loudest whale in each minute, dB over the noise
for rec in RECORDERS:
    for r in table(HERE.parent / "whale-minutes" / "minutes" / f"{rec}.csv.gz"):
        if (rec, r["recording"]) in read and r["loud"]:
            at = loud[rec, r["recording"]]
            at[int(r["minute"])] = max(at.get(int(r["minute"]), -99), float(r["loud"]))
buzz = {(r["recorder"], r["buzz"].split("_")[1], int(float(r["second_in_recording"]) // 60)) for r in table(HERE / "buzzes.csv") if r["both_say_buzz"] == "yes"}
rows = [(k, at[m], (*k, m + 1) in buzz) for k, at in loud.items() for m in range(0, 10, 2) if m in at and m + 1 in at]
level, hit = np.array([r[1] for r in rows]), np.array([r[2] for r in rows])
where = np.array(["_".join(r[0]) for r in rows])
print(f"{len(rows)} pairs of minutes, none used twice. The second one has a buzz for both readers in {hit.sum()}")
print(f"The loudest whale in the first minute, middle: {np.median(level[hit]):.1f} dB before a buzz, {np.median(level[~hit]):.1f} dB else")
both = [(np.mean(level[(where == r) & hit]) - np.mean(level[(where == r) & ~hit]), r) for r in np.unique(where) if len(set(hit[where == r])) > 1]
x, take = np.array([d for d, _ in both]), drawn(np.array([r.split("T")[0] for _, r in both]))
m = (take * x[:, None]).sum(0) / take.sum(0)
print(f"Within the same recording ({len(x)}): {m[0]:.1f} dB louder ({np.percentile(m[1:], 2.5):.1f} to {np.percentile(m[1:], 97.5):.1f})")
q = np.quantile(level, (0, .25, .5, .75, 1))
for a, b in zip(q, q[1:]):
    k = (level >= a) & (level < b if b < q[-1] else level <= b)
    print(f"   first minute of {a:.0f} to {b:.0f} dB: {hit[k].sum()} of {k.sum()} second minutes have a buzz, {hit[k].mean():.0%}")
