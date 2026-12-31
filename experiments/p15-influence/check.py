"""Rebuild matches with #1444's offline checker and solve by bounded least squares."""
import csv
import gzip
import runpy
from functools import lru_cache
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
prior = runpy.run_path(str(HERE.parent / "s09_buzz_approach_check.py"))
audit = runpy.run_path(str(HERE / "audit.py"))


def load(suffix):
    path = HERE.parent / ("s09-buzz-" + suffix)
    with (gzip.open if suffix.endswith("gz") else open)(path, "rt") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r["date"] == "2024-01-11"]


case, = [r for r in load("rejected-pairs.tsv") if r["pair_id"] == "P15"]
t, onset, speed = (float(case[key]) for key in ("t_arr_b", "t_buzz", "c_med"))
stations = prior["STATIONS"]
raw = load("click-windows.tsv.gz")
clicks = {s: prior["dedup_leading"](np.array([float(r["t_s"]) for r in raw if r["buoy"] == s]),
                                   0.020) for s in stations}
data = load("nav-windows.tsv.gz")
coords = {s: {int(r["t_s"]): prior["parse_xyz"](r[f"buoy_{s.lower()}_xyz"]) for r in data}
          for s in stations}
nav = {sec: np.stack([coords[s][sec] for s in stations]) for sec in coords["A"]}


def match(role, lo, hi):
    nodes = [r for r in load("track-nodes.tsv") if r["track_id"] == case["track_" + role]]
    track = {"nt": np.array([float(r["t_mid"]) for r in nodes]),
             "nd": np.array([[float(r["d_" + i]) for i in "bcd"] for r in nodes])}
    return prior["match_4st_ind"](clicks, track, lo, np.nextafter(hi, -np.inf))


@lru_cache(None)
def fit(times, lags, query, joint):
    x = np.array(times)
    delays = [0.]
    for y in np.array(lags).T:
        slope, offset = prior["independent_theil_sen"](x, y)
        if joint:
            offset = median(y - slope * x)
        delays.append(offset + slope * query)
    receivers = np.stack([prior["interp_station"](coords, max(nav) + 1, s, query + dt)
                          for s, dt in zip(stations, delays)])

    def residual(p):
        distances = np.linalg.norm(receivers - p, axis=1)
        return distances[1:] - distances[0] - speed * np.array(delays[1:])

    center = receivers.mean(axis=0)
    bounds = ([center[0]-4000, center[1]-4000, 2], [center[0]+4000, center[1]+4000, 500])
    starts = [(0, 0), *product((550, -550), repeat=2)]
    solutions = [least_squares(residual, center + [i, j, 150], bounds=bounds,
                               ftol=1e-11, xtol=1e-11, gtol=1e-11) for i, j in starts]
    best = min(solutions, key=lambda sol: sol.cost)
    assert best.success and max(abs(best.fun)) < .0005 * speed
    return best.x


def position(block, query, choice):
    return fit(tuple(block[:, 0]), tuple(map(tuple, block[:, 1:] - block[:, :1])),
               query, choice == "J")


def verify(sender, before, after, choices="SSS", later=False):
    # Compute the second answer before comparing with the algebraic reconstruction.
    mid = median(after[:, 0])
    pts = dict(A=position(sender, onset, choices[0]), E=position(before, before[0, 0], choices[1]),
               M=position(before, t, choices[1]), L=position(after, mid, choices[2]))
    direction = pts["A"] - pts["M"]
    direction /= np.linalg.norm(direction)
    v0 = np.dot(pts["M"] - pts["E"], direction) / (t - before[0, 0])
    v1 = np.dot(pts["L"] - pts["M"], direction) / (mid - t)
    if later:
        pts["first"] = position(after, after[0, 0], choices[2])
        pts["last"] = position(after, after[-1, 0], choices[2])
        v1 = np.dot(pts["last"] - pts["first"], direction) / np.ptp(after[:, 0])
    check = {}
    original = audit["score"](nav, sender, before, after, later, choices, check)
    result = np.array([v0, v1, v1 - v0])
    errors = [np.linalg.norm(pts[key] - check[key]) for key in pts]
    assert max(errors) <= .001 and max(abs(result - original)) <= .0001
    return result, pts


def main():
    a = match("a", onset - 30, onset + 10)
    b = match("b", t - 40, t)
    d = match("b", t + 20, t + 60)
    collision = float(case["shared_click_t"])
    assert collision in match("a", t - 40, t + 60)[:, 3]
    clean = b[b[:, 3] != collision]
    assert len(clean) == 12
    for left, right in zip((a, b, d), audit["matches"]()[:3]):
        np.testing.assert_array_equal(left, right)
    print("choices (sender/pre/post)    before    after   change (m/s)")
    for label, pre in (("intact", b), ("deleted", clean)):
        anchors = {}
        for combination in product("SJ", repeat=3):
            code = "".join(combination)
            values, anchors[code] = verify(a, pre, d, code)
            print(f"{label:8} {code:15}", " ".join(f"{v:+8.5f}" for v in values))
        values, _ = verify(a, pre, d, later=True)
        print(f"{label:8} later          ", " ".join(f"{v:+8.5f}" for v in values))
        print("anchor shift (m)", *(f"{k}={np.linalg.norm(anchors['JJJ'][k]-anchors['SSS'][k]):.3f}"
                                    for k in "AEML"))
    control = [verify(a, np.delete(b, i, 0), d)[0][2] for i in range(len(b)) if b[i, 3] != collision]
    control += [verify(a, b, np.delete(d, i, 0))[0][2] for i in range(len(d))]
    print(f"ordinary deletions: {len(control)}, range {min(control):+.5f} to {max(control):+.5f}")
    print("All positions agree within 1 mm and projections within 0.0001 m/s.")


if __name__ == "__main__":
    main()
