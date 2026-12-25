"""The depth forecast of vertical.py again with nothing from the future in it, and against neighbours from the same day.

    python3 depth_checks.py tracks.pkl [tracks.pkl ...] [--table recordings.csv] [--rows forecasts.csv] [--without names.txt]

vertical.py fits the range over the whole track, the forecast minutes included. Here the range comes from clicks before the forecast time:
  line   a robust straight line, held at its last value after the forecast time
  flat   one median, no change of range at all
Six seconds on both sides of the forecast time are left out, because echo delays are running medians of five clicks."""
import argparse

import numpy as np

import vertical
from earlier import partial
from formation import DEPTH
from heading import STEP, line
from strict import swap

GAP = 6.0


def range_before(x, t0, slope):
    m = x["t"] < t0 - GAP
    if m.sum() < 30:
        return None
    t, r = x["t"][m], x["r"][m]
    s, good, k = t - t.mean(), np.ones(len(t), bool), 0.0
    for _ in range(4):
        if slope and np.ptp(t) >= 90:
            k = np.clip(np.polyfit(s[good], r[good], 1)[0], -2, 2)
        e = r - k * s
        base = np.median(e[good])
        good = abs(e - base) < 2.5 * 1.48 * np.median(abs(e[good] - base)) + 1
    return lambda q: np.maximum(k * (np.minimum(q, t0) - t.mean()) + base, 50)


def move(x, lander, a, b, far):
    """Vertical speed and depth between a and b seconds"""
    y = dict(x, z=vertical.deep(vertical.SOUND * x["lag"], far(x["t"]), lander), far=np.median(far(x["t"])))
    m = (x["t"] >= a) & (x["t"] < b) & x["paired"]
    # vertical.move() asks for 60% of the window, the gap takes up to 10% of it
    return vertical.move(y, a, b) if m.sum() >= 12 else (np.nan, np.nan)


def forecasts(files, slope):
    """day, recording, second, whale | 1, last rate, rate before, depth (3 terms), earlier depth | next rate, neighbours' rate and depth"""
    out = []
    for n, (f, layer) in enumerate(zip(files, vertical.earlier_depth(files))):
        lander = DEPTH[f["station"]]
        for t in np.arange(120, STEP * len(f["v"][0]) - 119, 60):
            far = [range_before(x, t, slope) for x in f["whales"]]
            last = [move(x, lander, t - 60 - GAP, t - GAP, r) if r else (np.nan, np.nan) for x, r in zip(f["whales"], far)]
            for b, x in enumerate(f["whales"]):
                near = [last[a] for a in range(len(last)) if f["apart"][a, b] and np.isfinite(last[a][0])]
                if not near or not far[b] or not np.isfinite(last[b][0]):
                    continue
                before, after = move(x, lander, t - 120 - GAP, t - 60 - GAP, far[b]), move(x, lander, t + GAP, t + 120, far[b])
                if np.isfinite([before[0], after[0]]).all():
                    d = last[b][1]
                    out.append((f["day"], n, t, b, 1, last[b][0], before[0], d / 500, min(d, 300) / 300, (d / 500) ** 2, layer / 500,
                                after[0], np.mean([q[0] for q in near]), np.mean([q[1] for q in near]) / 500))
    return np.array([r[0] for r in out]), np.array([r[1:] for r in out], float).reshape(-1, 13)


def report(files, slope):
    day, z = forecasts(files, slope)
    x, older, y, rate, deep = z[:, 3:9], z[:, 9] - z[:, 6], z[:, 10], z[:, 11], z[:, 12] - z[:, 6]
    e0, e1 = (y - x @ np.array(vertical.OWN)) ** 2, (y - np.c_[x, rate, deep] @ np.array(vertical.NEIGHBOUR)) ** 2
    line("gain, frozen coefficients", day, e0 - e1, e0)
    partial("neighbours' depth", day, x, y, deep)
    m = np.isfinite(older)
    partial("same, given earlier depth", day[m], np.c_[x, older][m], y[m], deep[m])
    partial("neighbours' rate", day, x, y, rate)
    for name, q in (("sinking faster than 0.3", x[:, 1] > 0.3), ("level", abs(x[:, 1]) <= 0.3), ("rising faster than 0.3", x[:, 1] < -0.3)):
        partial("  " + name, day[q], x[q], y[q], deep[q])
    top = max(sorted(set(day)), key=lambda d: (day == d).sum())
    partial(f"  without {top}", day[day != top], x[day != top], y[day != top], deep[day != top])
    swap(day, z[:, 0].astype(int), x, y, deep, lambda new: z[new, 12] - z[:, 6])
    return day, z


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--table")
    p.add_argument("--rows")
    p.add_argument("--without", help="text file with names of recordings to leave out, such as ../adeon-listener.sha256")
    a = p.parse_args()
    files = vertical.load(a.tracks)
    if a.without:
        skip = {w.split("/")[-1] for w in open(a.without).read().split()}
        files = [f for f in files if f["name"].split("/")[-1] not in skip]
    for name, slope in (("line", True), ("flat", False)):
        print(f"range from earlier clicks, {name}")
        day, z = report(files, slope)
        if slope and a.rows:
            with open(a.rows, "w") as f:
                f.write("recording,station_day,second,whale,last_rate,rate_before,depth_m,earlier_depth_m,next_rate,neighbours_rate,neighbours_depth_m\n")
                for d, r in zip(day, z):
                    f.write(f"{files[int(r[0])]['name'].split('/')[-1]},{d},{r[1]:.0f},{r[2]:.0f},{r[4]:.4f},{r[5]:.4f},{500 * r[6]:.1f},"
                            f"{'' if np.isnan(r[9]) else f'{500 * r[9]:.1f}'},{r[10]:.4f},{r[11]:.4f},{500 * r[12]:.1f}\n")
    if a.table:
        scale = vertical.standard(files)
        with open(a.table, "w") as f:
            f.write("recording,station_day,pair_minutes,product_sum,forecasts\n")
            rec = z[:, 0]
            for n, g in enumerate(files):
                s = vertical.together([g], scale)[1]
                if len(s) + (rec == n).sum():
                    f.write(f"{g['name'].split('/')[-1]},{g['day']},{len(s)},{s[:, 0].sum():.4f},{(rec == n).sum()}\n")


if __name__ == "__main__":
    main()
