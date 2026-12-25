"""Reads the lunges and depths of S-MINKE and cuts them into dives. No whale is compared with another here,
except that dives of two whales which begin within 30 s of each other are put side by side."""
import datetime as dt
import glob
import os
import numpy as np
import scipy.io as sio

# Table 1 of Allen et al. 2024, start by the clock of the tag. The printed dates are one day late (see plan.md).
EVENTS = [("A", "2018-03-05 17:55", 23, "bb180304-45 bb180305-42b"), ("B", "2019-02-24 16:46", 61, "bb190224-48 bb190224-52"),
          ("C", "2019-02-25 11:05", 425, "bb190225-54 bb190225-55"), ("D", "2019-02-26 19:37", 42, "bb190226-48 bb190226-51 bb190226-53"),
          ("E", "2019-02-26 20:30", 298, "bb190226-48 bb190226-51"), ("F", "2019-02-27 09:32", 450, "bb190226-48 bb190226-51"),
          ("G", "2019-03-02 17:12", 24, "bb190302-48 bb190302-52"), ("H", "2019-03-02 17:39", 113, "bb190302-48 bb190302-52 bb190302-53"),
          ("I", "2019-03-02 19:40", 729, "bb190302-52 bb190302-53"), ("J", "2019-03-04 14:12", 115, "bb190304-45 bb190304-51"),
          ("K", "2019-03-04 10:11", 171, "bb190304-51 bb190304-57"), ("L", "2019-03-04 16:13", 123, "bb190304-51 bb190304-57")]
GROUP = dict(A="1", B="2", C="3", D="4", E="4", F="4", G="5", H="5", I="5", J="6", K="6", L="6")
SURFACE, DEEP, TOGETHER, LEAST = 2.0, 5.0, 30.0, 3


def clock(text):
    d = dt.datetime.strptime(text, "%Y-%m-%d %H:%M")
    return (d.toordinal() + 366) * 86400.0 + d.hour * 3600 + d.minute * 60


def whale(folder, name):
    """Lunge times, lunge depths and dives (start, end) in seconds of one tag."""
    m = sio.loadmat(glob.glob(os.path.join(folder, "**", name + "_lunges.mat"), recursive=True)[0], squeeze_me=True)
    z = np.load(os.path.join(folder, "depth", name + ".npz"))
    p, t0 = z["p"].astype(float), float(z["t0"]) * 86400
    if z["maxstep"] > .15:
        raise SystemExit(name + ": the clock of this tag jumps")
    index = np.sort(np.atleast_1d(m["LungeI"]).astype(int)) - 1
    clock_of = t0 + np.arange(len(p)) / 10.0
    p = np.where(np.isfinite(p), p, 0.0)
    up = p < SURFACE
    edge = np.flatnonzero(np.diff(up.astype(int)))
    starts, ends = edge[~up[edge + 1]] + 1, edge[up[edge + 1]] + 1
    ends = ends[ends > starts[0]] if len(starts) else ends
    dives = [(a, b) for a, b in zip(starts, ends) if p[a:b].max() >= DEEP]
    return dict(t=clock_of[index], d=p[index], dives=np.array([(clock_of[a], clock_of[b]) for a, b in dives]).reshape(-1, 2),
                file=np.sort(np.atleast_1d(m["LungeDN"]).astype(float)) * 86400)


def pair_dives(x, y, start, minutes):
    """Dives of two whales in the window that begin within 30 s of each other, each used once, nearest first."""
    a = x["dives"][(x["dives"][:, 0] >= start) & (x["dives"][:, 0] <= start + 60 * minutes)]
    b = y["dives"][(y["dives"][:, 0] >= start) & (y["dives"][:, 0] <= start + 60 * minutes)]
    if not len(a) or not len(b):
        return [], len(a), len(b)
    gap = np.abs(a[:, None, 0] - b[None, :, 0])
    out = []
    while gap.size and gap.min() <= TOGETHER:
        i, j = np.unravel_index(gap.argmin(), gap.shape)
        out.append((a[i], b[j]))
        gap[i, :], gap[:, j] = np.inf, np.inf
    return sorted(out, key=lambda q: q[0][0]), len(a), len(b)


def inside(w, dive):
    k = (w["t"] >= dive[0]) & (w["t"] <= dive[1])
    return w["t"][k], w["d"][k]


def load(folder):
    """One entry per pair of whales and event: group, names and the paired rows of at least three lunges each."""
    cache, out = {}, []
    for event, start, minutes, names in EVENTS:
        names = names.split()
        for n in names:
            if n not in cache:
                cache[n] = whale(folder, n)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                x, y = cache[names[i]], cache[names[j]]
                pairs, na, nb = pair_dives(x, y, clock(start), minutes)
                rows = []
                for da, db in pairs:
                    (ta, za), (tb, zb) = inside(x, da), inside(y, db)
                    rows.append(dict(a=ta, b=tb, za=za, zb=zb, da=da, db=db))
                used = [r for r in rows if min(len(r["a"]), len(r["b"])) >= LEAST]
                w = lambda v: int(((v["t"] >= clock(start)) & (v["t"] <= clock(start) + 60 * minutes)).sum())
                out.append(dict(event=event, group=GROUP[event], names=(names[i], names[j]), dives=(na, nb), paired=len(pairs), rows=used,
                                lunges=(w(x), w(y)), all_rows=rows))
    return out, cache


if __name__ == "__main__":
    import sys
    data, cache = load(sys.argv[1])
    print("event group whales dives paired rows>=3 lunges in-window, in rows, interior; lunges per row; span s; mean depth apart >=10 m")
    for e in data:
        r = e["rows"]
        print(e["event"], e["group"], *e["names"], e["dives"], e["paired"], len(r), e["lunges"], (sum(len(q["a"]) for q in r), sum(len(q["b"]) for q in r)),
              sum(len(q["a"]) + len(q["b"]) - 4 for q in r), "median n", np.median([len(q["a"]) for q in r] or [0]), "span", np.median([q["a"][-1] - q["a"][0] for q in r] or [0]).round(),
              "apart", sum(abs(q["za"].mean() - q["zb"].mean()) >= 10 for q in r))
