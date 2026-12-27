"""From which side large whales are heard, and how fast they click there. Then the same for whales with the same pulses, on both sides within 24 hours

    python3 sides.py seen.csv inside.csv lots.csv [sides.png]

Whales whose spacing was read strictly (count.py), 5 ms or more, 12 m. Looked at without a plan: which side of a recorder is called slow was chosen from these same readings"""

import collections
import datetime
import sys

import after as A
import numpy as np

# compass = SIGN * bearing + DEGREES. From ships that passed (../whale-distances, T-3158)
COMPASS = {"2022": (-1, -128.1), "2023": (-1, -33.2), "2024": (-1, -127.1), "AEON2-507": (1, 95.7), "AEON2ECS-507": (1, 75.2), "AE22023-705": (1, -86.9), "AEON4-504": (1, -12.9), "AEON4JOB-929": (1, 9.4)}
PLACES = {  # recorders, and the arcs that are slow
    "Entrance of the Gulf of Maine": (("2022", "2023", "2024"), ((120, 180), (240, 330))),
    "85 km inside": (("AEON2-507", "AEON2ECS-507", "AE22023-705"), ((270, 360), (0, 30))),
    "Jordan Basin": (("AEON4-504", "AEON4JOB-929"), ()),
}
draw = np.random.default_rng(1)


def times(d):
    b = [np.mean(draw.choice(d, len(d))) for _ in range(10000)]
    return f"{np.exp(np.mean(d)):.2f} times ({np.exp(np.percentile(b, 2.5)):.2f} to {np.exp(np.percentile(b, 97.5)):.2f})"


found = {}
for path in sys.argv[1:4]:
    for r, ok in A.paced(path):
        if ok and r["recorder"] in COMPASS and float(r["pulses"]) >= 5:
            sign, turn = COMPASS[r["recorder"]]
            t = datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ").timestamp() / 3600
            found[r["recorder"], r["recording"], r["bearing"]] = t, (sign * float(r["bearing"]) + turn) % 360, float(r["pulses"]), np.log(float(r["interval"]))
shown = {}
for place, (recorders, arcs) in PLACES.items():
    v = [(k[0], k[1][:8], *x) for k, x in sorted(found.items()) if k[0] in recorders]
    c, gap = np.array([x[3] for x in v]), np.exp([x[5] for x in v])
    shown[place] = c, gap, arcs
    print(f"{place}: {len(v)} readings of large whales. Middle pace by the side they are heard from, s")
    print("   " + "  ".join(f"{a}°: {np.median(gap[k]):.2f} ({k.sum()})" for a in range(0, 360, 30) if (k := (c >= a) & (c < a + 30)).sum() >= 5))
    if not arcs:
        continue
    slow = np.array([any(a <= x < b for a, b in arcs) for x in c])
    days = collections.defaultdict(lambda: ([], []))
    for x, s in zip(v, slow):
        days[x[:2]][0 if s else 1].append(x[5])
    d = np.array([np.mean(a) - np.mean(b) for a, b in days.values() if a and b])
    print(f"   from {' and '.join(f'{a} to {b}°' for a, b in arcs)} {np.median(gap[slow]):.2f} s ({slow.sum()}), from elsewhere {np.median(gap[~slow]):.2f} ({(~slow).sum()}). On the same day {times(d)}, slower on {np.sum(d > 0)} of {len(d)} days")
    for name, alike, but in (
        ("pulses within 0.03 ms, perhaps the same whale", lambda d: d <= 0.03, None),
        ("the same without the whale of 7.96 ms", lambda d: d <= 0.03, 7.96),
        ("pulses 0.30 ms apart or more, certainly another whale", lambda d: d >= 0.3, None),
    ):
        dates, n = collections.defaultdict(list), 0
        for x, s in zip(v, slow):
            if s and not (but and abs(x[4] - but) <= 0.1):
                e = [y[5] for y, s2 in zip(v, slow) if not s2 and y[0] == x[0] and abs(y[2] - x[2]) <= 24 and alike(abs(y[4] - x[4]))]
                if e:
                    dates[x[:2]].append(x[5] - np.mean(e))
                    n += 1
        d = np.array([np.mean(e) for e in dates.values()])
        print(f"   against readings from elsewhere within 24 hours, {name}: {n} readings on {len(d)} dates, {times(d)}, slower on {np.sum(d > 0)}")
if sys.argv[4:]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f, axes = plt.subplots(1, 3, figsize=(14, 4.8), subplot_kw=dict(projection="polar"), gridspec_kw=dict(wspace=0.35))
    for a, (place, (c, gap, _)) in zip(axes, shown.items()):
        a.set_theta_zero_location("N")
        a.set_theta_direction(-1)
        p = a.scatter(np.radians(c), gap, c=gap, cmap="coolwarm_r", vmin=0.4, vmax=1.3, s=9, alpha=0.7, lw=0)
        a.set_ylim(0, 2)
        a.set_yticks([0.5, 1, 1.5], ["0.5 s", "1", "1.5"], fontsize=8)
        a.set_xticks(np.radians([0, 90, 180, 270]), ["N", "E", "S", "W"])
        a.set_title(f"{place}, {len(c)} readings", fontsize=11)
    f.colorbar(p, ax=axes, shrink=0.7, label="time between clicks, s", extend="both")
    f.savefig(sys.argv[4], dpi=100, bbox_inches="tight")
