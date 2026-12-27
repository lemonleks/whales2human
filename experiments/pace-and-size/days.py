"""Three days, first as the pace shows them, then as the pulses do

    python3 days.py days-clicks.csv.gz days-sizes.csv days.png [question.png]        question.png: the same without the answer

On the left every five minutes with 15 intervals or more stand as in the ICIgrams of Solsona-Berga 2022 and Westell 2024: all intervals between clicks, whoever made them, in steps of 0.1 s,
the fullest step marked. On the right each whale that could be read, with its length. days-clicks.csv.gz: second of every click of 14 dB or more in the recordings of these days"""

import collections
import csv
import gzip
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STEP = np.arange(0, 1.65, 0.1)


def hour(recording):
    return int(recording[9:11]) + int(recording[11:13]) / 60 + int(recording[13:15]) / 3600


def pace(clicks):
    """288 times five minutes by 16 steps, and the fullest step of each from 0.3 s on"""
    img = np.zeros((288, len(STEP) - 1))
    for recording, seconds in clicks.items():
        t = np.sort(np.array(seconds))
        for k in range(int(t[-1] // 300) + 1):
            u = t[(t >= 300 * k) & (t < 300 * (k + 1))]
            q = int((hour(recording) * 3600 + 300 * k) // 300)
            if q < 288:
                img[q] += np.histogram(np.diff(u), STEP)[0]
    img[img[:, 3:].sum(1) < 15] = 0
    return img, np.where(img.any(1), img[:, 3:].argmax(1) + 3, -1)


clicks, sizes, names = collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(list), {}
for r in csv.DictReader(gzip.open(sys.argv[1], "rt")):
    clicks[r["day"]][r["recording"]].append(float(r["second"]))
for r in csv.DictReader(open(sys.argv[2])):
    ms = float(r["pulses"])
    small = 4.833 + 1.453 * ms - 0.001 * ms**2
    sizes[r["day"]].append((hour(r["recording"]), small if small < 11 else 1.257 * ms + 5.736))
    names[r["day"]] = r["place"]
for out in sys.argv[3:]:
    blind = out != sys.argv[3]
    f, axes = plt.subplots(3, 1 if blind else 2, figsize=(11 if blind else 13, 7.6), sharex=True, squeeze=False, gridspec_kw={} if blind else {"width_ratios": (1.35, 1)})
    for row, day in zip(axes, sorted(clicks)):
        img, mode = pace(clicks[day])
        share = img / np.maximum(img[:, 3:].max(1, keepdims=True), 1)
        share[~img.any(1)] = np.nan
        row[0].imshow(np.minimum(share, 1).T, origin="lower", aspect="auto", extent=[0, 24, 0, 1.6], cmap="viridis", interpolation="nearest")
        ok = mode >= 0
        row[0].plot((np.flatnonzero(ok) + 0.5) / 12, mode[ok] / 10 + 0.05, "x", color="w", ms=4, mew=1)
        for y in (0.6, 0.8):
            row[0].axhline(y, color="w", lw=0.8, ls="--")
        row[0].set_facecolor("0.92")
        fast, slow = np.mean(mode[ok] < 6), np.mean(mode[ok] >= 8)
        row[0].set_title(f"Day {day}" if blind else f"{day}. {names[day]}", loc="left", fontsize=10)
        print(f"{day}. {names[day]}: {len(clicks[day])} recordings, {ok.sum()} times five minutes, fullest step up to 0.6 s in {fast:.0%}, from 0.8 s in {slow:.0%}. {len(sizes[day])} lengths, middle {np.median([m for _, m in sizes[day]]):.1f} m, 12 m or longer {np.mean([m >= 12 for _, m in sizes[day]]):.0%}")
        if not blind:
            h, m = np.array(sizes[day]).T
            row[1].axhspan(7, 11, color="#f7ead9", lw=0)
            row[1].plot(h, m, "o", ms=5, alpha=0.6, mec="none", color="#1b1b3a")
            row[1].set_ylim(7.5, 16.8)
            row[1].set_title(f"by the pulses: middle {np.median(m):.1f} m", loc="left", fontsize=10)
            row[1].yaxis.set_label_position("right")
            row[1].yaxis.tick_right()
    axes[1][0].set_ylabel("time from click to click, s")
    axes[2][0].set_xlabel("hour of the day, UTC. Grey: no recording, or few clicks")
    if not blind:
        axes[1][1].set_ylabel("length of the whale, m")
        axes[2][1].set_xlabel("hour of the day, UTC")
        axes[2][1].text(0.4, 8, "females and young: up to 11 m", fontsize=9, color="#8a4b1f")
    axes[0][0].set_xlim(0, 24)
    plt.tight_layout()
    plt.savefig(out, dpi=100)
