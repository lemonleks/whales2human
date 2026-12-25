"""The two feeding tests without the ten dives whose marks are missing (#2964): 200 worlds a cell.

#2964 found that the 2019 table lost its feeding marks in ten dives of sw19_244a and sw19_255b. Its check 'left out'
takes every dive that lost five marks or more out of the baseline, 487 minutes. The same is done here, in memory.
Putting the marks back needs a report that we could not fetch. python3 marks.py WORKERS
"""
import datetime as dt, sys
import numpy as np
import core, s160, report

LOST = {"244a": ["02 15:51", "02 16:51", "02 17:45", "02 18:44", "02 19:40", "02 20:41"],
        "255b": ["12 11:04", "12 13:06", "12 15:05", "12 16:06", "12 17:09", "12 18:14"]}   # start of the dive, September, UTC
CELLS = {"b1": ["zero", "q1_m1", "q0.5_m1", "real_q1_m1"], "b2": ["zero", "r.20", "r.10", "real_r.20"]}


def leave_out():
    o = s160.original()
    if "left" in o:
        return o["left"]
    base = np.asarray(o["fitBool_baseline"], bool).copy()
    before = base.sum()
    for tag, starts in LOST.items():
        w = o["where"][tag]
        depth = o["plain"].depth_first.to_numpy(float)[w]
        t = o["plain"].datetime.to_numpy()[w]
        edge = np.diff(np.r_[False, ~(depth < 15), False].astype(int))
        found = 0
        for a, b in zip(np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)):
            if f"{dt.datetime.fromtimestamp(float(t[a]), dt.UTC):%d %H:%M}" in starts:
                base[w[a:b]] = False
                found += 1
        assert found == len(starts), (tag, found)
    o["left"] = int(before - base.sum())
    o["fitBool_baseline"] = base
    return o["left"]


def module(cell):
    import importlib
    leave_out()
    t, c = cell.split("-", 1)
    return importlib.import_module(t), c


def one(cell, draw):
    m, c = module(cell)
    return m.one(c, draw)


if __name__ == "__main__":
    print("baseline minutes left out:", leave_out())
    pub = {}
    for t in CELLS:
        m, _ = module(t + "-zero")
        o = s160.original()
        r = m.run(o["plain"].set_axis(o["names"]), np.asarray(o["fitBool_baseline"]), False)[0]
        pub[t] = r["stat"]
        print(t, "real record:", {k: r[k] for k in ("stat", "support", "survive", "passed", "cases")}, "published", report.PUBLISHED[t])
    core.drive("marks", [(f"{t}-{c}", 200) for t in CELLS for c in CELLS[t]], "res/marks.csv", int(sys.argv[1]))
    for c, rows in report.load("marks").items():
        if c.endswith("zero"):
            low = report.summary(rows, pub[c[:2]])["low"]
            print(c[:2], "real record inside the middle 95% of the worlds without an answer:", .025 <= low <= .975,
                  "(full run:", .025 <= report.summary(report.load(c[:2])["zero"], report.PUBLISHED[c[:2]])["low"] <= .975, end=")\n")
        s = report.summary(rows, pub[c[:2]])
        print(f"{c:14} n {s['n']} pass {s['passed']:.3f} as low as the real record {s['low']:.3f} ({s['low_ci'][0]:.3f}-{s['low_ci'][1]:.3f})")
