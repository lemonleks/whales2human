"""Post hoc local fits and a recent recording average without pulse selection."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rows import load, prepare
from score import design, folds, interval, numbers, predict


def background(panel, cases):
    windows = []
    for r in cases:
        tracks = panel[r.key]
        now = next(t.time for t in tracks if t.index == r.index)
        row = []
        for lo in (720, 5400):
            paces = [t.pace for t in tracks if lo < now-t.time < lo+4680]
            row.append(np.mean(paces) if paces else np.nan)
        windows.append(row)
    return np.array(windows)


def loss(y, x, week):
    pred = np.zeros(len(y))
    for train, test in folds(week, week, False):
        pred[test] = x[test] @ np.linalg.lstsq(x[train], y[train], rcond=None)[0]
    return (100*(y-pred))**2


def report(label, days, a, b):
    k, lo, hi, *_ = interval(days, a-b)
    print(label, len(a), k, numbers(a.mean(), b.mean(), (a-b).mean(), lo, hi))


def run():
    print("contrast n weeks loss-before loss-after gain week-interval")
    for name, panel in zip(("ADEON", "AEON"), load()[0], strict=True):
        cases = prepare(panel)[0]
        days = np.array([r.day for r in cases])
        w = days//7
        y, x = design(cases, False)
        movement = x[:, [0, 1, 3, 4]]
        full = np.linalg.lstsq(movement, y, rcond=None)[0]
        weights = [np.linalg.lstsq(movement[a], y[a], rcond=None)[0][-1]
                   for a, _ in folds(w, w, False)]
        print(name, "M and F-M slopes, F-M training range", numbers(*full[-2:], min(weights), max(weights)))
        a = predict(cases)
        v = np.array([r.switch for r in cases])
        report("O to O+M", days, a[:, 1], a[:, 3])
        report("O+M to full", days, a[:, 3], a[:, 4])
        report("switchable", days[v], a[v, 3], a[v, 4])
        report("fixed coefficients", days, a[:, 3], a[:, 5])
        scene = background(panel, cases)
        recent = np.column_stack((x[:, :2], scene[:, 0]))
        old = np.column_stack((x[:, :2], scene[:, 1]))
        report("O to O+all", days, a[:, 1], loss(y, recent, w))
        keep = np.isfinite(scene[:, 1])
        own, new, past = [loss(y[keep], m[keep], w[keep]) for m in (x[:, :2], recent, old)]
        report("common O to O+all", days[keep], own, new)
        report("common O to O+older", days[keep], own, past)
        report("common older to recent", days[keep], past, new)


if __name__ == "__main__":
    run()
