"""Two whole days as an ICIgram, without place, date or size: which class would you give them?

    python3 blind.py days-whole.csv.gz question.png

days-whole.csv.gz: every recording that two recorders made on one day each, its length and the second of every click of 14 dB or more. A column is five minutes that were recorded, as wide as
they lasted. Colour: how many of its intervals between clicks fall into a step of 0.1 s, against the fullest step. Grey: not recorded. White: recorded, but fewer than 15 intervals from 0.3 to 2 s"""

import csv
import gzip
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STEP, LEAST = np.arange(0.3, 2.05, 0.1), 15


def second(recording):
    return int(recording[9:11]) * 3600 + int(recording[11:13]) * 60 + int(recording[13:15])


def columns(rows):
    """Start in hours, width in hours, and the counts of each five minutes"""
    for r in rows:
        t, length = np.array(r["clicks"].split(), float), float(r["seconds"])
        for a in np.arange(0, length, 300):
            b = min(a + 300, length)
            if b - a >= 60:
                yield (second(r["recording"]) + a) / 3600, (b - a) / 3600, np.histogram(np.diff(t[(t >= a) & (t < b)]), STEP)[0]


days = {}
for r in csv.DictReader(gzip.open(sys.argv[1], "rt")):
    days.setdefault(r["day"], []).append(r)
f, axes = plt.subplots(2 * len(days), 1, figsize=(12, 3.6 * len(days)), sharex=True, gridspec_kw={"height_ratios": (4, 1) * len(days)})
for (day, rows), a, n in zip(sorted(days.items()), axes[0::2], axes[1::2]):
    a.set_facecolor("0.85")
    c = list(columns(rows))
    fast = []
    for x, wide, h in c:
        if h.sum() < LEAST:
            a.add_patch(plt.Rectangle((x, STEP[0]), wide, STEP[-1] - STEP[0], color="white", lw=0))
            continue
        a.pcolormesh([x, x + wide], STEP, (h / h.max())[:, None], cmap="viridis", vmin=0, vmax=1)
        a.plot(x + wide / 2, STEP[h.argmax()] + 0.05, "x", color="w", ms=4, mew=1)
        fast.append(STEP[h.argmax()] < 0.59)
    n.bar([x for x, *_ in c], [h.sum() for *_, h in c], [wide for _, wide, _ in c], align="edge", color="0.35")
    a.set_ylim(STEP[0], STEP[-1])
    a.set_ylabel("time between clicks, s")
    a.set_title(f"Day {day}", loc="left")
    n.set_ylabel("intervals", fontsize=8)
    print(f"day {day}: {len(rows)} recordings, {len(c)} columns, {len(fast)} with {LEAST} intervals or more, fullest step at 0.6 s or less in {sum(fast)}")
axes[-1].set_xlim(0, 24)
axes[-1].set_xlabel("hour of the day")
plt.tight_layout()
plt.savefig(sys.argv[2], dpi=100)
