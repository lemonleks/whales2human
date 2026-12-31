"""T-4429 again with whales known as T-2310 knew them. See plan.md.

    python3 screen.py count | power | score PEAKS.csv.gz
"""
import csv
import glob
import gzip
import hashlib
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "own-other-adeon"))
import own as t4429  # noqa: E402  the fit, the rules and the usual pace of T-4429, unchanged

PINNED = "4e36137fca4b698637db1eeb54fa2427499036663cdb5123cb511bef5c3b499b"


def read_peaks(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != PINNED:
        raise SystemExit("not the pinned peaks.csv.gz, see plan.md")
    out = {}
    for r in csv.DictReader(gzip.open(path, "rt")):
        if r["by_2310"]:
            P = np.array([[float(v) for v in x.split("/")[:2]] for x in r["peaks"].split()])
            out[r["recorder"], r["recording"], r["whale"]] = float(r["by_2310"]), P
    return out


def load(path):
    """the kept whales of T-4429, with the spacing replaced by by_2310 and every peak beside it"""
    K = read_peaks(path)
    D = t4429.load()
    animals = {(r["recorder"], r["day"]) for r in t4429.rows(t4429.W / "days.csv") if r["kind"] == "other"}
    for name, d in D.items():
        fit = {r["recording"]: r["fit"] for r in t4429.rows(t4429.W / "recordings" / f"{name}.csv.gz")}
        p, peaks, times = [], [], []
        for r in t4429.rows(t4429.W / "whales" / f"{name}.csv.gz"):
            if (name, r["recording"][:8]) in animals or not fit[r["recording"]] or float(fit[r["recording"]]) < 70:
                continue
            if not r["uneven"] or not 0.5 <= float(r["uneven"]) < 10 or not r["steady"] or float(r["steady"]) < 60 or not r["interval"]:
                continue
            best, P = K.get((name, r["recording"], r["whale"]), (np.nan, None))
            p.append(best)
            peaks.append(P)
            times.append((datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ") - datetime(2017, 1, 1)).total_seconds() / 3600)
        assert np.array_equal(times, d["t"]), name  # the same rows in the same order
        d["p"], d["peaks"] = np.array(p), peaks
    return D


def shows(P, best, x):
    """does a track with spacing `best` and peaks P show a trace of spacing x?"""
    near = (P[:, 0] > 4) & (P[:, 0] < 9.3)
    height = P[near][np.argmin(abs(P[near, 0] - best)), 1]
    return bool((near & (abs(P[:, 0] - x) < 0.12) & (P[:, 1] >= max(4.0, 0.15 * height))).any())


def links(d, lo=12, hi=90, same=0.1, own_near=181.0, screen=True):
    has = np.isfinite(d["p"])
    out = []
    for i in np.flatnonzero(has):
        dt = (d["t"][i] - d["t"]) * 60
        early = has & (dt > lo + 1e-6) & (dt < hi - 1e-6)
        if not early.any():
            continue
        gap = np.round(abs(np.where(early, d["p"], np.nan) - d["p"][i]), 6)
        turn = abs((d["b"] - d["b"][i] + 180) % 360 - 180)
        own = np.flatnonzero((gap < same) & (turn <= own_near))
        other = np.array([j for j in np.flatnonzero(gap > 0.3)
                          if not screen or not (shows(d["peaks"][i], d["p"][i], d["p"][j]) or shows(d["peaks"][j], d["p"][j], d["p"][i]))], int)
        nb = other[turn[other] <= 10]
        if len(own) or len(other):
            out.append((i, own, other, nb))
    return out


def count(D):
    T = t4429.table(D, {n: links(d) for n, d in D.items()}, {n: d["y"] * 0 for n, d in D.items()})
    print(sum(len(d["t"]) for d in D.values()), "kept whales,", int(sum(np.isfinite(d["p"]).sum() for d in D.values())), "with a spacing")
    for label, cols in (("with an own", [2]), ("with an other", [3]), ("own and other", [2, 3]), ("own and neighbour in direction", [2, 4])):
        m = np.isfinite(T[:, cols]).all(1)
        print(f"targets {label}: {m.sum()} in {len(np.unique(T[m, 0]))} recorder-weeks")


def power(D, worlds=500):
    L = {n: links(d) for n, d in D.items()}
    rng = np.random.default_rng(1)
    for a, c in ((0, 0), (.5, 0), (.5, .1), (.5, .25)):
        got = {1: {}, 2: {}, 3: {}, 4: {}}
        for _ in range(worlds):
            Z = {}
            for n, d in D.items():
                y = d["y"].copy()
                for w in np.unique(d["week"]):
                    k = np.flatnonzero(d["week"] == w)
                    y[k] = y[rng.permutation(k)]
                Z[n] = t4429.usual(d, y)
            T = t4429.table(D, L, Z)
            made = T[:, 1] + a * np.nan_to_num(T[:, 2]) + c * np.nan_to_num(T[:, 3])
            for r, v in t4429.rules(T, reps=1000, quiet=True, y=made).items():
                got[r][v] = got[r].get(v, 0) + 1
        print(f"own {a}, other {c}: " + "; ".join(f"rule {r}: " + ", ".join(f"{v} {n / worlds:.0%}" for v, n in sorted(g.items())) for r, g in got.items()), flush=True)


def score(D):
    Z = {n: t4429.usual(d, d["y"]) for n, d in D.items()}
    base = {n: links(d) for n, d in D.items()}
    T = t4429.table(D, base, Z)
    v = t4429.rules(T)
    print("VERDICTS:", "; ".join(f"rule {k}: {x}" for k, x in v.items()))
    print("Without a vote")
    for label, kw in (("own within 10 degrees", dict(own_near=10)), ("no trace screen", dict(screen=False)), ("lags 12 to 30 minutes", dict(hi=30)),
                      ("lags 30 to 90 minutes", dict(lo=30)), ("own within 0.05 ms", dict(same=0.05))):
        print(label)
        t4429.rules(t4429.table(D, {n: links(d, **kw) for n, d in D.items()}, Z))
    print("without the Blake recorders")
    t4429.rules(t4429.table({n: d for n, d in D.items() if not n.startswith("BLE")}, base, Z))
    print("every recorder-day alike")
    t4429.rules(T, weight=lambda t: 1 / np.bincount(t[:, 5].astype(int))[t[:, 5].astype(int)])
    A, M, H = {}, {}, {}
    for n, d in D.items():
        X = np.column_stack([np.ones(len(d["t"]))] + [np.where(np.isfinite(d[c]), d[c], np.nanmean(d[c])) for c in ("loud", "noise")])
        A[n] = t4429.usual(d, d["y"] - X[:, 1:] @ np.linalg.lstsq(X, d["y"], rcond=None)[0][1:])
        g = np.unique(d["week"], return_inverse=True)[1]
        M[n] = d["y"] - (np.bincount(g, d["y"]) / np.bincount(g))[g]
        h = (d["t"] % 24).astype(int)
        H[n] = Z[n] - (np.bincount(h, Z[n], 24) / np.maximum(np.bincount(h, minlength=24), 1))[h]
    for label, z in (("loudness and noise taken out", A), ("mean of the recorder-week taken out", M), ("clock hour of the day taken out", H)):
        print(label)
        t4429.rules(t4429.table(D, base, z))


if __name__ == "__main__":
    {"count": count, "power": power, "score": score}[sys.argv[1]](load(sys.argv[2]))
