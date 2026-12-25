"""Whose earlier course foretells the course of a whale: its own or that of another whale? See way-plan.md.

    python3 way.py count NAME [...]        how many whales can be asked, no course is used
    python3 way.py score NAME [...]        names as in who.py, several are taken together

A recorder gives the direction of a whale and not its distance. So the course is only seen as the drift of the bearing: z, degrees per minute over its error, cut at 3.
A whale on bearing a that swims like one on bearing b with drift z drifts by about z * cos(a - b), as in far.py."""
import csv
import gzip
import sys

import numpy as np

import who as W
import far as F

TWO = 0.5                            # ms: here two whales are more than this apart. who.py takes 0.3
TRACKS = {"pace.csv": "tracks.csv.gz", "sides-pace.csv": "sides-tracks.csv.gz", "last-pace.csv": "last-tracks.csv.gz", "inner-pace.csv": "inner-tracks.csv.gz", "again-pace.csv": "again-tracks.csv.gz"}


def load(name):
    d, paths = W.load(name), {}
    folder = W.HERE.parent / "aeon"
    for r in csv.DictReader(gzip.open(folder / TRACKS[W.PACE[name][0]], "rt")):
        if r["tilt"] == "0" and r["station_day"][:-8] == W.PACE[name][1]:
            paths.setdefault((r["recording"], int(r["whale"])), []).append((float(r["second"]), float(r["bearing"])))
    rows = [r for r in csv.DictReader(open(folder / W.PACE[name][0])) if r["station_day"][:-8] == W.PACE[name][1]]
    paths = [np.array(paths[r["recording"], int(r["whale"])]) for r in rows]
    d["way"] = np.array([F.drift(p)[0] if len(p) >= 4 else np.nan for p in paths])
    return d


def pick(d, rel, window):
    """Pairs in different recordings with a drift for both: later, earlier, 1 one whale and -1 two whales"""
    i, j, dt, one, kind = rel
    m = ~one & (dt > window[0]) & (dt < window[1]) & (kind != 0) & np.isfinite(d["way"][i]) & np.isfinite(d["way"][j])
    return i[m], j[m], kind[m]


def strict(D, R, gap=TWO, apart=0):
    """Two whales only if their spacings differ by more than gap ms and their bearings by apart degrees"""
    out = []
    for d, (i, j, dt, one, kind) in zip(D, R):
        bad = (kind == -1) & ((abs(d["best"][i, 0] - d["best"][j, 0]) <= gap) | (abs(F.turn(d["bearing"][i] - d["bearing"][j])) < apart))
        out.append((i, j, dt, one, np.where(bad, 0, kind)))
    return out


def rows(D, R, window=W.EARLIER):
    """One row per whale: its drift, and the drift foretold by its own earlier course and by those of others"""
    out, week = [], []
    for d, r in zip(D, R):
        i, j, kind = pick(d, r, window)
        p = np.cos(np.radians(d["bearing"][i] - d["bearing"][j])) * d["way"][j]
        for x in np.unique(i):
            own, other = p[(i == x) & (kind == 1)], p[(i == x) & (kind == -1)]
            out.append((d["way"][x], own.mean() if len(own) else np.nan, other.mean() if len(other) else np.nan))
            week.append(d["week"][x])
    return np.array(out), np.array(week)


def alike(y, p, week, reps=4000):
    """+1 always the way foretold, 0 no relation, -1 always the other way. Every whale once, whole weeks drawn"""
    g = np.unique(week, return_inverse=True)[1]
    n, m = np.bincount(g, y * p), np.bincount(g, abs(y * p))
    k = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    return n.sum() / m.sum(), np.percentile(n[k].sum(1) / np.maximum(m[k].sum(1), 1e-9), [2.5, 97.5]), len(n)


def main(what, names):
    D = [load(n) for n in names]
    R = strict(D, [W.relate(d) for d in D])
    T, week = rows(D, R)
    own, other = np.isfinite(T[:, 1]), np.isfinite(T[:, 2])
    print(" and ".join(names))
    if what == "count":
        for lab, m in (("its own earlier course", own), ("another whale's", other), ("both", own & other)):
            print(f"  {lab:46s} {m.sum()} whales, {len(np.unique(week[m]))} weeks")
        return
    for lab, m, c in (("its own earlier course", own, 1), ("another whale's", other, 2), ("its own, where both are known", own & other, 1), ("another whale's, where both are known", own & other, 2)):
        v, q, k = alike(T[m, 0], T[m, c], week[m])
        print(f"  {lab:46s} {W.text(v, q)}  {m.sum()} whales, {k} weeks")
    m = own & other
    v, q, b, k = W.fit(T[m, 0], T[m, 1:], week[m])
    print(f"  {'both together, share of the drift':46s} its own {W.text(v[0], q[:, 0])}, another's {W.text(v[1], q[:, 1])}, own less other's {W.text(v[0] - v[1], np.percentile(b[:, 0] - b[:, 1], [2.5, 97.5]))}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
