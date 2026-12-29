"""What if some of the whales that stay live in the north? The authors' model of male-only migration, with nothing changed but the home of some residents

    python3 model.py CACHALOT [PICTURE.png]

CACHALOT is a copy of github.com/woestreich/cachalot_seasonal at commit 3b83f194c4. Its simulations have 100 whales, ten years and two hydrophones, one in the south at 5,000 and one in the north at 25,000 units. In the model of male-only migration whales 1 to 50 migrate, whales 51 to 100 stay between 0 and 10,000 units, in the south (partial_migration.R). Here some of these 50 live 20,000 units further north and move there just as they moved in the south, so a resident stands to the northern hydrophone as it stood to the southern one. Fit as in their vis2.R: root mean square difference of the monthly means of years 2 to 10 at both hydrophones from the recordings.
"""

import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(sys.argv[1])
SIM = ROOT / "outputs/files/simulation_outputs"
REACH, SOUTH, NORTH, TIMES = 450, 5000, 25000, 500
NAMES = {"trackers": "all follow the food (the paper's choice)", "nomads": "all wander", "migrants": "all go to and fro", "partial": "only males move, who stays is in the south"}


def near(name, reach=REACH):
    """For year, whale and day: is it within reach of the southern and of the northern hydrophone? And of the northern one if it lived 20,000 units further north"""
    q = pd.read_csv(SIM / f"{name}_lats.csv")
    lat, lon = (q[c].to_numpy().reshape(10, 100, 365) for c in ("latitude", "longitude"))
    global MONTH
    MONTH = q.month.to_numpy().reshape(10, 100, 365)[0, 0]
    return np.hypot(lat - SOUTH, lon) < REACH, np.hypot(lat - NORTH, lon) < reach


def months(day):
    """Percent of the days with a whale, for each year and month"""
    return np.array([[100 * y[MONTH == m].mean() for m in range(1, 13)] for y in day])


p = pd.read_csv(ROOT / "outputs/files/acoustic_outputs/presence.csv")
south = 100 * p.groupby(["year", "month"]).yn.mean().groupby("month").mean().to_numpy()
north = pd.read_csv(ROOT / "data/goa_perc.csv", encoding="utf-8-sig").groupby("month").perc.mean().to_numpy()


def fit(a, b):
    return np.sqrt((((a[1:].mean(axis=0) - south) ** 2).sum() + ((b[1:].mean(axis=0) - north) ** 2).sum()) / 24)


line = lambda x: " ".join(f"{v:3.0f}" for v in x)  # noqa: E731
print(f"{'recordings':46} south {line(south)}\n{'':46} north {line(north)}")
level = {}
for name, title in NAMES.items():
    s, n = near(name)
    a, b = months(s.any(axis=1)), months(n.any(axis=1))
    for x, h in ((a, "h1"), (b, "h2")):
        assert np.allclose(x.ravel(), pd.read_csv(SIM / f"{name}_{h}perc.csv").perc), name  # the authors' own monthly numbers
    level[name] = fit(a, b)
    print(f"{title:46} south {line(a[1:].mean(axis=0))}\n{f'fit {level[name]:.1f} points':46} north {line(b[1:].mean(axis=0))}")

print("\nAll follow the food, but the northern hydrophone hears a little further. Fit in points")
for reach in (450, 495, 540, 585, 630):
    a, b = near("trackers", reach)
    a, b = months(a.any(axis=1)), months(b.any(axis=1))
    print(f"   {reach} units: {fit(a, b):4.1f}")

s, n = near("partial")
r = np.random.default_rng(1229)
move, males_s, males_n = s[:, 50:], s[:, :50].any(axis=1), n[:, :50].any(axis=1)
counts, fits = range(0, 51, 5), []
print("\nOnly males move, some of the 50 that stay live in the north. Fit in points, median of 500 choices (95% of them), and how often it is better than the paper's choice")
for k in counts:
    f, each = [], []
    for _ in range(TIMES if 0 < k < 50 else 1):
        up = np.zeros(50, bool)
        up[r.permutation(50)[:k]] = True
        a, b = months(males_s | move[:, ~up].any(axis=1)), months(males_n | move[:, up].any(axis=1))
        f.append(fit(a, b))
        if k == 25 and len(f) == 1:
            one = a[1:].mean(axis=0), b[1:].mean(axis=0)
        each.append([np.sqrt(((x[1:].mean(axis=0) - y) ** 2).mean()) for x, y in ((a, south), (b, north))])
    fits.append(np.percentile(f, (50, 2.5, 97.5)))
    print(
        f"   {k:2} in the north: {fits[-1][0]:4.1f} ({fits[-1][1]:.1f} to {fits[-1][2]:.1f}), {100 * np.mean(np.array(f) < level['trackers']):3.0f}%. South alone {np.median(each, axis=0)[0]:.1f}, north alone {np.median(each, axis=0)[1]:.1f}"
    )
print(f"{'one choice with 25 in the north':46} south {line(one[0])}\n{'':46} north {line(one[1])}")

if len(sys.argv) > 2:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fits = np.array(fits)
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    ax.fill_between(counts, fits[:, 1], fits[:, 2], color="#c05621", alpha=0.2, lw=0)
    ax.plot(counts, fits[:, 0], color="#c05621", lw=2)
    ax.plot(0, fits[0, 0], "o", color="#c05621")
    ax.axhline(level["trackers"], color="#2b6cb0", lw=2)
    ax.text(1.2, fits[0, 0] + 0.6, "as in the paper: who stays, stays in the south", va="center")
    ax.text(14, fits[2, 0] + 1.4, "only males move", color="#c05621", va="center")
    ax.text(0.3, level["trackers"] - 0.6, "all follow the food, the paper's choice", color="#2b6cb0", va="top")
    ax.set(xlabel="whales that stay in the north, of the 50 that do not move", ylabel="difference from the recordings, points", xlim=(-0.5, 50), ylim=(0, 36))
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(sys.argv[2], dpi=110)
