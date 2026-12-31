"""After scoring only. Trace empty windows in the original detector, adapted from T-4624 gates.py."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import HERE, prior, read, wave, write
from links import FS, band, energy, lander, pick

STAGES = ("power", "maximum", "spacing", "usable", "calibration", "centroid")


def trace(x, cal, origin, rows):
    # Record candidates before the spacing rule and at each later stage.
    peaks = []

    def candidates(e, nf, thr, mind):
        m = 1 + np.where((e[:-2] <= e[1:-1]) & (e[1:-1] > e[2:]))[0]
        peaks.append(m[e[m] > nf[m // FS]*thr] + origin)
        return pick(e, nf, thr, mind)

    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = band, energy, candidates
        raw, _ = lander.detect(x)
    finally:
        lander._band, lander._energy, lander._pick = old
    usable = lander.usable(raw).astype("f4")
    fitted, _ = lander.directions(usable, cal, 11.8)
    keep = fitted[:, 8] < 4.6

    def times(d):
        return np.rint(d[:, 0].astype(float)*FS).astype(int) + origin

    normal = times(fitted[keep])
    stages = [peaks[0], times(raw), times(usable), times(fitted), normal]
    for r in rows:
        q = int(r["center"])
        assert not np.any(abs(normal-q) <= 64)
        passes = [not int(r["below"])] + [np.any(abs(s-q) <= 64) for s in stages]
        assert all(a or not b for a, b in zip(passes, passes[1:]))
        stage = STAGES[sum(passes)]
        failed = ""
        if stage == "usable":
            z = raw[abs(stages[1]-q) <= 64]
            norm = np.linalg.norm(z[:, 2:5], axis=1)
            if np.all(z[:, 6] >= .5):
                failed += "R"
            if np.all((norm <= .4) | (norm >= 1.6)):
                failed += "N"
            if np.all(z[:, 7] <= .35):
                failed += "C"
            failed = failed or "mixed"
        peak = q + int(r["delta"])
        closest = int(normal[np.argmin(abs(normal-peak))])
        yield [r["target"], r["t4"], q, peak, r["hit"], r["isolated"], closest, closest-peak,
               stage, failed]


def main(out):
    hits = read(HERE/"hits.csv")
    gaps = defaultdict(list)
    for r in hits:
        if r["method"] in ("transfer", "last", "median", "mean", "trend", "mirror"):
            gaps[r["target"], r["t4"]].append(abs(int(r["center"])-int(r["nearest"])))
    groups = defaultdict(list)
    for r in hits:
        if r["method"] != "transfer":
            continue
        d = gaps[r["target"], r["t4"]]
        assert len(d) == 6
        if min(d) > 64:
            groups[r["target"]].append(dict(r, isolated=int(min(d) > 2464)))
    rows = []
    for k, group in groups.items():
        rows.extend(trace(wave(out, k), prior.CAL["384"], 0, group))
    write(out, "stages.csv", "target t4 center peak hit isolated closest peak_distance stage failed", rows)
    for label in "FR":
        selected = [r for r in rows if r[0][0] == label and int(r[4])]
        print(label, Counter(r[8] for r in selected),
              "nearest mark within 8 ms", sum(abs(r[7]) <= 128 for r in selected))


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    assert __debug__ and not out.is_relative_to(HERE.parents[1])
    main(out)
