"""T-5046. Exact image paths, synthetic pulse trains, and rejection limits."""
from itertools import product, combinations
from math import sqrt, pi
from pathlib import Path
import sys

import numpy as np
from scipy.signal import hilbert, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peaks import BUDGET, DEPTH, EDGE, Click, margin, visible
from tracks import RATE, SOS


def vertices(depth, up, horizontal=0):
    """Positive z is depth. Centre the regular tetrahedron at the nominal depth."""
    h = EDGE / sqrt(24)
    angle = np.arange(3) * 2 * pi / 3
    base = np.column_stack((EDGE / sqrt(3) * np.cos(angle),
                            EDGE / sqrt(3) * np.sin(angle),
                            np.full(3, up * h)))
    points = np.vstack(([0, 0, -3 * up * h], base)) + [horizontal, 0, depth]
    for x, y in combinations(points, 2):
        assert abs(np.linalg.norm(x-y) - EDGE) < 1e-12
    return points


def image_check():
    """Use exact travel times. No projection approximation generates the data."""
    records = []
    for up, depth, distance, z, speed in product(
            (1, -1), (10, 19), (50, 100, 300, 1000), (5, 20, 100, 300), (1450, 1500)):
        v = vertices(depth, up)
        direct, image = [np.linalg.norm(v - [distance, 0, zz], axis=1) / speed
                         for zz in (z, -z)]
        delta = (image - direct) * RATE
        observed = np.ptp(delta)
        records.append([margin(50, depth, delta[0], observed, budget) for budget in BUDGET])
    print("Exact true surface images", len(records))
    for key, column in zip(("standard", "wide"), np.array(records).T):
        print(key, "false exclusions", sum(column > .001),
              "largest margin_us", f"{column.max():.6f}")
        assert not np.any(column > .001)


def planted(lag, short, depth, x):
    delays = np.linalg.norm(vertices(depth, 1, x) - [100, 0, 100], axis=1) / 1470
    # Centre each Top arrival on the supplied anchor at an integer sample.
    times = (np.arange(6600) - 2500) / RATE
    signal = np.zeros((4, len(times)))
    for k, level in enumerate((1, .5, .7, .4, .45)):
        if k % 2 and not short:
            continue
        t = times[None, :] - (delays - delays[0])[:, None] - lag * k / (2 * RATE)
        signal += level * np.cos(2 * pi * 8000 * t) * np.exp(-.5 * (t / .00006)**2)
    y = sosfiltfilt(SOS, signal, axis=-1)
    return Click(y, abs(hilbert(y[0])), 2500, fixed=True)


def injections():
    nav = np.array([[0., 0., 0., 200., 0., 0.]])
    print("Injected L_ms class long missing diagnostic short diagnostic_std "
          "diagnostic_wide short_std short_wide")
    for short in (True, False):
        passed = 0
        for lag in (500, 700, 800):
            depths = (10, 19)
            pair = [planted(lag, short, h, x) for h, x in zip(depths, (0, 200))]
            flags, _ = visible(pair, lag, 0, nav, depths)
            print("test", lag // 100, "short" if short else "long", *map(int, flags))
            passed += int(flags[6] if short else flags[1])
        print("recovered", passed, "of 3", "pass" if passed >= 2 else "method failure")


def ceilings():
    # Optimistic: r -> infinity, W=0. Even this must be positive on Rec-B.
    print("Upper limit on rejection margin_us, nominal windows, maximum L=9 ms")
    print("comparison max_gap_ms station standard wide")
    for label, samples in (("anchor-to-tau", 450 + 12),
                           ("2tau-to-3tau", 450 + 24),
                           ("anchor-to-L", 900 + 12)):
        for station, depth in zip("AB", DEPTH):
            values = [margin(float("inf"), depth, samples, 0, b) for b in BUDGET]
            print(label, f"{samples / 100:.2f}", station, *(f"{v:.6f}" for v in values))
            if station == "B" and label != "anchor-to-L":
                assert values[1] < 0


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable checks")
    image_check()
    injections()
    ceilings()
