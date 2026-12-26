"""How fast do hunting whales move over ground? From bearing and range of the tables in minutes/, for whales with a range in three minutes or more. See whale-minutes.md for what a range is.

  python3 speeds.py             writes speeds.csv and prints the summary
  python3 speeds.py made-up     the same for made-up whales with known speeds and the scatter of the real ones: what comes out?

A straight line through all minutes of a whale. along: away from the recorder, across: to the side, both m/s over ground, with their standard errors from the scatter around the line.
What moves a bearing is `across` alone. Over some minutes a whale turns, so this is less than its speed through the water. A current is in it."""

import collections
import csv
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FEWEST, LONG, SURE = 3, 5, 0.15  # minutes with a range; for the summary: minutes with a range, largest standard error of either speed (m/s)


def tracks():
    for path in sorted((HERE / "minutes").glob("*.csv.gz")):
        whales = collections.defaultdict(list)
        with gzip.open(path, "rt") as f:
            for r in csv.DictReader(f):
                if r["range"] and r["bearing"]:
                    whales[r["recording"], r["whale"]].append((60 * float(r["minute"]), float(r["range"]), np.radians(float(r["bearing"]))))
        for (recording, whale), rows in whales.items():
            if len(rows) >= FEWEST:
                yield path.name[:-7], recording, whale, *np.array(sorted(rows)).T


def line(t, x):
    """Slope of a straight line and its standard error"""
    u = t - t.mean()
    slope = u @ x / (u @ u)
    rest = x - x.mean() - slope * u
    return slope, np.sqrt(rest @ rest / (len(t) - 2) / (u @ u))


def speed(t, far, b):
    middle = np.angle(np.exp(1j * b).mean())
    return *line(t, far * np.cos(b - middle)), *line(t, far * np.sin(b - middle))


def summary(rows):
    a = np.array([[r[k] for k in ("minutes", "along", "along_error", "across", "across_error")] for r in rows], float)
    total = np.hypot(a[:, 1], a[:, 3])
    for name, k in (("all", a[:, 0] > 0), (f"{LONG} minutes or more, errors up to {SURE}", (a[:, 0] >= LONG) & (a[:, [2, 4]].max(1) <= SURE))):
        q = lambda x, k=k: "  ".join(f"{v:.2f}" for v in np.percentile(np.abs(x[k]), [10, 25, 50, 75, 90]))
        print(f"{name}: {k.sum()} whales. Tenth, quarter, half, three quarters, nine tenths are slower than, m/s")
        print(
            f"    over ground {q(total)}\n    across      {q(a[:, 3])}\n    along       {q(a[:, 1])}\n    slower than 0.6 over ground {(total[k] < 0.6).mean():.0%}, than 0.3 {(total[k] < 0.3).mean():.0%}"
        )


def measured(found):
    out = []
    for recorder, recording, whale, t, far, b in found:
        along, along_error, across, across_error = speed(t, far, b)
        out.append(
            {"recorder": recorder, "recording": recording, "whale": whale, "minutes": len(t), "seconds": int(t[-1] - t[0]), "range": round(far.mean())}
            | {"along": round(along, 3), "along_error": round(along_error, 3), "across": round(across, 3), "across_error": round(across_error, 3)}
        )
    return out


def made_up(v, rng):
    """The real whales with their minutes and places, but on straight ways with speed v in random directions. The scatter of each around its line is drawn from its own rests"""
    for recorder, recording, whale, t, far, b in tracks():
        middle, u, way = np.angle(np.exp(1j * b).mean()), t - t.mean(), rng.uniform(0, 2 * np.pi)
        x, y = far * np.cos(b - middle), far * np.sin(b - middle)
        size = np.sqrt(len(t) / (len(t) - 2))
        rest = [size * rng.choice(c - c.mean() - line(t, c)[0] * u, len(t)) for c in (x, y)]
        x, y = x.mean() + v * np.cos(way) * u + rest[0], y.mean() + v * np.sin(way) * u + rest[1]
        yield recorder, recording, whale, t, np.hypot(x, y), np.arctan2(y, x)


if __name__ == "__main__":
    if sys.argv[1:] == ["made-up"]:
        rng = np.random.default_rng(0)
        for v in (0.3, 0.6, 0.8, 1.0, 1.2):
            print(f"\nall whales at {v} m/s")
            summary(measured(made_up(v, rng)))
    elif not sys.argv[1:]:
        rows = measured(tracks())
        with (HERE / "speeds.csv").open("w", newline="") as f:
            out = csv.DictWriter(f, rows[0], lineterminator="\n")
            out.writeheader()
            out.writerows(rows)
        summary(rows)
    else:
        sys.exit(__doc__)
