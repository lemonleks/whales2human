"""Check the geometry of the published pair, using no whale click times."""

import gzip
import hashlib
import math
from pathlib import Path
import runpy
import sys

import numpy as np
import pymupdf


PLOTS = "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"
READER = Path(__file__).resolve().parents[1] / "tagged-course/norway/table.py"
SCALE = 111200 * np.array([math.cos(math.radians(69.45)), 1.0])
ERRORS = (0, 100, 250, 500)
# PDF page, frame L R T B, ticks W E N S in millidegrees from a local origin.
FRAMES = (
    (186, 154, 878, 112, 1344, 470, 570, 60, 0),
    (199, 124, 863, 278, 1178, 460, 600, 60, 0),
    (189, 130, 903, 270, 1186, 360, 480, 100, 50),
    (202, 130, 903, 177, 1278, 360, 480, 110, 50),
    (192, 130, 903, 490, 965, 0, 140, 230, 200),
    (205, 124, 863, 463, 992, 40, 160, 225, 195),
)


def verify(path, expected):
    with open(path, "rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Input digest differs from plan.md")


def rectangle(rgb, frame, red, other, pad):
    page, left, right, top, bottom, west, east, north, south = frame
    r, g, b = rgb[top:bottom + 1, left:right + 1].transpose(2, 0, 1)
    y, x = np.nonzero((r >= red) & (g <= other) & (b <= other))
    if len(x) < 20:
        raise ValueError(f"Insufficient red pixels on page {page}: {len(x)}")
    step = np.array([(east - west) / (right - left), (north - south) / (bottom - top)])
    corners = np.array([[x.min(), -y.max()], [x.max(), -y.min()]])
    padded = corners + np.array([[-pad], [pad]])
    return len(x), (padded * step + [west, north]) * SCALE / 1000


def distances(a, b):
    delta = abs(a.mean(axis=0) - b.mean(axis=0))
    radius = ((a[1] - a[0]) + (b[1] - b[0])) / 2
    return np.linalg.norm([np.maximum(delta - radius, 0), delta, delta + radius], axis=1)


def spread(low, high):
    return max(0.0, np.max(low) - np.min(high))


def show_maps(scores, error):
    low, center, high = np.array(scores).T
    low = np.maximum(low - 2 * error, 0)
    high = high + 2 * error
    drops = [spread(np.delete(low, i), np.delete(high, i)) for i in range(3)]
    print("per tag", error, "lower/center/upper m", np.column_stack((low, center, high)))
    print("third minus first margin %.3f, spread %.3f, omissions" %
          (low[2] - high[0], spread(low, high)), np.array(drops))
    for length in (556.879, 683.362):
        print(length, "admitted by sessions", np.flatnonzero((low <= length) & (length <= high)) + 1)


def maps(path):
    verify(path, PLOTS)
    if pymupdf.VersionBind != "1.26.7":
        raise ValueError("Use PyMuPDF 1.26.7 for the pixel counts")
    with pymupdf.open(path) as pdf:
        panels = []
        for frame in FRAMES:
            pix = pdf[frame[0] - 1].get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
            panels.append(np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3))
    for rule in ((100, 20, 2), (120, 5, 2), (80, 60, 5)):
        print("red, other, padding", *rule)
        boxes = []
        for panel, frame in zip(panels, FRAMES, strict=True):
            n, box = rectangle(panel, frame, *rule)
            print("page", frame[0], "pixels", n, "width and height m", box[1] - box[0])
            boxes.append(box)
        scores = [distances(a, b) for a, b in zip(boxes[::2], boxes[1::2], strict=True)]
        low, _, high = np.array(scores).T
        print("constant possible at %.3f m per tag" % (spread(low, high) / 4))
        for error in ERRORS if rule[0] == 100 else (100,):
            show_maps(scores, error)


def track(data, tag, time):
    which = data["Deploy"] == tag
    rows = np.column_stack([data[k][which] for k in (time, "Lon", "Lat")])
    rows[:, 1:] *= SCALE
    finite = np.isfinite(rows).all(axis=1)
    if time == "mid_time":
        mid = (data["Startcue_UTC"][which] + data["Endcue_UTC"][which]) / 2
        if not np.all(abs(rows[finite, 0] - mid[finite]) <= 0.001):
            raise ValueError("Invalid dive midpoint")
        print(tag, "classes", np.unique(data["latlon_class"][which][finite]))
    rows = rows[finite]
    rows = rows[rows[:, 0].argsort()]
    if np.any(np.diff(rows[:, 0]) <= 0):
        raise ValueError("Repeated time")
    print(tag, time, "kept/total", len(rows), which.sum())
    return rows


def crosscheck(dives, minutes):
    errors = []
    for t, x, y in dives:
        j = np.searchsorted(minutes[:, 0], t)
        if j == len(minutes):
            continue
        if minutes[j, 0] == t:
            point = minutes[j, 1:]
        elif j and minutes[j, 0] - minutes[j - 1, 0] <= 61:
            before, after = minutes[j - 1:j + 1]
            fraction = (t - before[0]) / (after[0] - before[0])
            point = before[1:] + fraction * (after[1:] - before[1:])
        else:
            continue
        errors.append(np.linalg.norm(point - [x, y]))
    return np.array(errors)


def constraints(a, b, speed, error):
    # Either whale may move up to the chosen speed. At any common time
    # between two fixes, their two elapsed times sum to the timestamp gap.
    lag = abs(a[:, None, 0] - b[:, 0])
    distance = np.linalg.norm(a[:, None, 1:] - b[:, 1:], axis=2)
    slack = speed * lag + 2 * error
    return np.maximum(0, distance - slack), distance + slack


def dive_scores(a, b, speed, error):
    print("speed, error", speed, error)
    if min(len(a), len(b)) < 2:
        raise ValueError("Insufficient dive positions")
    if any(np.any(constraints(x, x, speed, error)[0]) for x in (a, b)):
        print("Abstain: within-tag speed conflict")
        return
    low, high = constraints(a, b, speed, error)
    for name, values, index in (("lower", low, low.argmax()), ("upper", high, high.argmin())):
        i, j = np.unravel_index(index, values.shape)
        print(name, "%.3f m" % values[i, j], "A B", i + 1, j + 1,
              "seconds %.3f" % abs(a[i, 0] - b[j, 0]))
    print(low.size, "pairs, spread %.3f m" % spread(low, high))
    if (speed, error) == (3, 100):
        drops = [spread(np.delete(low, i, axis), np.delete(high, i, axis))
                 for axis, count in enumerate(low.shape) for i in range(count)]
        print(len(drops), "omissions, min/max %.3f %.3f m" % (min(drops), max(drops)))


def dives(path):
    reader = runpy.run_path(str(READER))
    verify(path, reader["HASH"])
    with gzip.open(path) as stream:
        raw = stream.read()
    d = reader["frame"](raw, 684560657, ("Deploy", "mid_time", "Startcue_UTC", "Endcue_UTC",
                                         "Lat", "Lon", "latlon_class"))
    m = reader["frame"](raw, reader["AT"], ("Deploy", "datetime", "Lat", "Lon"))
    tracks = []
    for tag in ("sw19_241a", "sw19_241b"):
        rows = track(d, tag, "mid_time")
        errors = crosscheck(rows, track(m, tag, "datetime"))
        print("minute checks", len(errors), "of", len(rows))
        if len(errors):
            print("median and maximum %.3f %.3f m" % (np.median(errors), errors.max()))
        tracks.append(rows)
    for speed in (2, 3, 5):
        for error in ERRORS:
            dive_scores(*tracks, speed, error)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: run.py AppendixB.pdf experiment_clean.RData")
    np.set_printoptions(precision=3, suppress=True)
    maps(sys.argv[1])
    dives(sys.argv[2])
