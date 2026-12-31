"""T-5220 alternative initial-peak screens. Use the two original caches."""
from pathlib import Path
import runpy
from statistics import mean
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
main = runpy.run_path(str(HERE / "score.py"))
FS = main["FS"]


def clear(pos, t, meta, shift):
    """Exclude any peak inside either return probe of any earlier peak."""
    allowed = np.ones(len(t), dtype=bool)
    for name in ("a", "b"):
        center = int(getattr(meta, name))
        f = float(getattr(meta, "y"+name)) + (t-center)*float(getattr(meta, "v"+name))
        lo = np.rint(pos + (f+shift-3)*FS/1000).astype(int)
        hi = np.rint(pos + (f+shift+3)*FS/1000).astype(int)
        if np.any(lo <= pos):
            raise ValueError("nonpositive delay")
        for a, b in zip(np.searchsorted(pos, lo), np.searchsorted(pos, hi, side="right")):
            allowed[a:b] = False
    return allowed


def one(cache, target):
    meta, x = main["load"](cache, target)
    y, level, pos, t = main["locate"](x, meta)
    db = level[pos]
    features = [main["spectra"](y, pos), db[:, None], main["spectra"](y, pos-5921)]
    labels = main["mark"](level, pos, t, meta)
    cut = (meta.start + meta.end)/2
    trimmed = t >= meta.start+.7
    for keep in (trimmed, trimmed & clear(pos, t, meta, 0), trimmed & clear(pos, t, meta, 35)):
        early, late = [main["matches"](labels, t, db, keep & half, 6)
                       for half in (t <= cut-1, t >= cut+1)]
        yield int(sum(keep)), *[main["vote"](f, early, late) for f in features]


def report(cache, script):
    rows = runpy.run_path(str(HERE / script))["selected"]()
    print(script, "id, trim/actual/shift (peaks, spectrum, level, earlier), actual minus shift")
    all_results, changes = [], []
    for row in rows:
        values = list(one(cache, row))
        all_results.append(values)
        delta = None
        if values[1][1] is not None and values[2][1] is not None:
            delta = values[1][1]-values[2][1]
            changes.append(delta)
        print(row["encounter"], *(" ".join(str(x) if x is None or isinstance(x, int)
                                            else f"{x:.6f}" for x in score)
                                 for score in values), "-" if delta is None else f"{delta:+.6f}")
    for name, results in zip(["trim", "veto", "shift"], zip(*all_results)):
        used = [line[1:] for line in results if line[1] is not None]
        print(name, sum(line[0] for line in results), len(used),
              *(f"{mean(series):.9f}" for series in zip(*used)))
    if len(changes) > 1:
        omitted = [mean(changes[:j]+changes[j+1:]) for j in range(len(changes))]
        print("common", len(changes), "delta and omissions",
              *(f"{x:+.9f}" for x in (mean(changes), min(omitted), max(omitted))))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with selector checks")
    report(Path(sys.argv[1]), "candidates.py")
    report(Path(sys.argv[2]), "older.py")
