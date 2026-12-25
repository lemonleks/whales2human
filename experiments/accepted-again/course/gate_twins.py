"""Does the twin index see real echoes? Trains of one direction but different height are often a whale and its surface echo.

    python gate_twins.py CLICK_DIR GEOMETRY.json --recorder AMAR705

Uses click times only; no drift is read.
"""
import argparse, json, pathlib
import numpy as np
import geometry as G, trains as T, verdict as V

p = argparse.ArgumentParser()
p.add_argument("clicks"); p.add_argument("geometry"); p.add_argument("--recorder", required=True)
a = p.parse_args()
trains, _ = T.collect(G.read(a.clicks, a.recorder), np.array(json.loads(pathlib.Path(a.geometry).read_text())["A"]))
by, near, far = {}, [], []
for tr in trains:
    by.setdefault(tr["name"], []).append(tr)
for group in by.values():
    for i, x in enumerate(group):
        for y in group[i + 1:]:
            lo, hi = max(x["t"][0], y["t"][0]), min(x["t"][-1], y["t"][-1])
            if hi - lo >= T.TOGETHER:
                gap = abs(float(T.wrap(T.at(x, (lo + hi) / 2) - T.at(y, (lo + hi) / 2))))
                (near if gap < 4 else far if gap >= T.APART else []).append((*V.twin(x["t"], y["t"]), abs(x["el"] - y["el"])))
for name, v in (("same direction (under 4 degrees apart)", near), ("12 degrees apart or more", far)):
    v = np.array(v); flag = (v[:, 0] >= 0.5) & (v[:, 1] < 0.2)
    print(f"{name}: {len(v)} pairs, flagged {flag.sum()} ({flag.mean():.1%}); T 50/90/99/100%", np.round(np.percentile(v[:, 0], [50, 90, 99, 100]), 3),
          "control, largest", round(v[:, 1].max(), 3))
