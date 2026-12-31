"""After scoring, locate the nearest ordinary marks and check third-buoy coverage."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import propose as p
from source import HERE


def diagnose(out):
    rows = p.read(HERE/"hits.csv")
    marked = {(r["target"], r["t4"]) for r in rows
              if r["method"] in p.METHODS[:6] and int(r["near"])}
    peaks = {(r["target"], r["t4"]): r for r in rows if r["method"] == "transfer"}
    cases = []
    for r in p.read(HERE/"proposals.csv"):
        u = r["target"]
        key = u, r["t4"]
        if key in marked or key not in peaks:
            continue
        times = np.array([int(r[f"t{i}"]) for i in range(5)])
        q = int(r["transfer"])
        peak = q+int(peaks[key]["delta"])
        marks, xyz = p.load(out, u)
        nearest = int(marks.t[np.argmin(abs(marks.t-q))])
        others = 0
        for v in p.VIEWS:
            if v[:-1] != u[:-1] or v in (u, r["witness"]):
                continue
            m, pos = p.load(out, v)
            for _, w in p.histories(m):
                diff = times-w
                if abs(diff[-1]) <= 32000 and max(abs(diff-diff[-1])) <= 96:
                    if p.excess({u: xyz, v: pos}, u, v, times, w) <= 10:
                        others += 1
                        break
        cases.append([u, times[-1], q, peak, peaks[key]["hit"], nearest,
                      nearest-q, nearest-peak, others])
    p.write(out, "edges.csv", "target t4 center peak hit nearest from_center from_peak other_buoys", cases)


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    assert __debug__ and not out.is_relative_to(Path(__file__).resolve().parents[2])
    diagnose(out)
