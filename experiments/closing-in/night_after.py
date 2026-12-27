"""After the count of night.py, so exploratory: is the night's noise really taken out by comparing whales of like loudness over the noise?

    python3 night_after.py"""

import numpy as np

import night

d = night.load()
dark, h, n, date, month = d["night"], d["h"], d["n"], d["date"], d["month"]
rows = {}
for rec in sorted(set(d["recorder"])):
    path = night.TABLES / "minutes" / f"{rec}.csv.gz"
    side = {(r["recording"], r["whale"]): r["bearing"] for r in night.table(night.TABLES / "whales" / f"{rec}.csv.gz")}
    for r in night.table(path):
        if r["loud"]:
            rows[f"{rec}_{r['recording']}_{side[r['recording'], r['whale']]}", int(r["minute"])] = float(r["loud"])
minute = [int((t - night.start(s)).total_seconds() // 60) for t, s in zip(d["when"], d["recording"])]
loud = np.array([rows[w, m] for w, m in zip(d["whale"], minute)])
print(f"Usual clicks over the noise, middle: night {np.median(loud[dark]):.1f} dB, day {np.median(loud[~dark]):.1f} dB")
gap = [np.median(loud[dark & (d["loud"] == g)]) - np.median(loud[~dark & (d["loud"] == g)]) for g in set(d["loud"]) if len(set(dark[d["loud"] == g])) == 2]
print(f"within the classes of the plan night less day, middle of the classes: {np.median(gap):+.1f} dB")
for parts in (3, 5, 10, 20):
    k = np.array([np.searchsorted(np.quantile(loud[d["recorder"] == r], np.arange(1, parts) / parts), v) for r, v in zip(d["recorder"], loud)])
    q = night.ratio(dark, h, n, date, np.array([f"{m} {x}" for m, x in zip(month, k)]))
    print(f"   {parts} classes of loudness: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
q = night.ratio(dark, h, n, date, month)
for kept in (.65, .6, .5):
    print(f"   like recorder and month only, if the night's noise lets {kept:.0%} through: {q[0] / kept:.2f} ({q[1] / kept:.2f} to {q[2] / kept:.2f})")
