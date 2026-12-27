"""Looked at after the count of 2023: every minute with a steady row of clicks from one direction, without asking that it lasts three minutes. python3 minutes_2023.py WORK FOUND > minutes-2023.csv

WORK is the copy made by setup_georges.py with GEORGES=2023, FOUND what listen_georges.py kept. The rule is that of listen.whales in ../../whale-minutes for one window"""

import csv
import pathlib
import sys

import numpy as np

if __name__ == "__main__":
    work, found = (pathlib.Path(x).resolve() for x in sys.argv[1:3])
    sys.path.insert(0, str(work / "whale-distances"))
    from places import listen
    import far
    import lander

    near, apart = np.cos(np.radians([far.HALF, 2 * far.HALF]))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("recorder,recording,at_s,clicks,interval_s,bearing,up,khz".split(","))
    for p in sorted(found.glob("*/*Z.npz")):
        recorder, stamp = p.parent.name, p.name.split(".")[1]
        with np.load(p) as z:
            d, seconds = z["d"], len(z["noise"])
        if len(d) < far.CLICKS:
            continue
        cal = listen.array(recorder, stamp)
        d, u = lander.directions(d[~np.isin(d[:, 0], listen.echoes(d, cal))], cal, 11.8)
        d, u = d[d[:, 8] < far.KHZ], u[d[:, 8] < far.KHZ].astype("f4")
        t = d[:, 0].astype(float)
        for a in np.arange(0, max(seconds, 300) - far.WINDOW + 1, far.STEP):
            i, j = np.searchsorted(t, (a, a + far.WINDOW))
            v = u[i:j]
            count = (v @ v.T > near).sum(1)
            while len(v) and count.max() >= far.CLICKS:
                k = count.argmax()
                g = np.median(v[v @ v[k] > near], 0)
                g /= np.linalg.norm(g)
                own = v @ g > near
                if own.sum() >= far.CLICKS and far.steady(t[i:j][own]) >= far.STEADY:
                    out.writerow([recorder, stamp, a + far.WINDOW / 2, own.sum(), f"{np.median(np.diff(t[i:j][own])):.3f}", f"{np.degrees(np.arctan2(g[1], g[0])):.1f}", f"{np.degrees(np.arcsin(g[2])):.1f}", f"{np.median(d[i:j][own][:, 8]):.2f}"])
                count[v @ g > apart] = count[k] = 0
