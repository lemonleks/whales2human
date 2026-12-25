"""Do whales near in direction hide the slow clicks of their neighbour from the program? Are they perhaps one whale written down twice, or fainter than the others? Made after the score.

    python3 ../slow-listeners/slow.py clicks hidden-recordings.csv WORK      30 recordings, 2.2 GB of sound streamed and not kept
    python3 hidden.py WORK                                                   a minute

The recordings: ten of each season, drawn from those over 400 s without slow clicks, with two to six hunting whales, two of them closer than 30 degrees.
Rows of slow clicks are made up, with the number, gap, scatter, loudness and low share of a real row drawn from the tables. The search for rows is the published one."""
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "slow-listeners"))
import slow  # noqa: E402

SEASON = dict(AMAR511="2022", AMAR700="2023", AMAR370="2024")
ROWS = [r for s in SEASON.values() for r in csv.DictReader(open(slow.HERE / f"{s}-bouts.csv"))]
CAL = {s: {k: np.array(v) for k, v in c.items()} for s, c in json.loads((slow.HERE / "array.json").read_text()).items()}
HEARD = {r["recording"]: r["bearings"] for s in SEASON.values() for r in csv.DictReader(open(HERE.parent / "slow-audience" / f"{s}-around.csv"))}
OWN = 6                                     # degrees, usual clicks this near to a direction are those of the whale there
apart = lambda a, b: abs(slow.turn(a - b))


def put(X, seconds, b, rng, own=False):
    """Is a row found that is put at direction b? With own, the whale there stops its usual clicks from 3 s before to 3 s after the row"""
    r = ROWS[rng.integers(len(ROWS))]
    n = int(r["clicks"])
    t = np.r_[0, np.cumsum(float(r["gap"]) * np.exp(rng.normal(0, float(r["scatter"]), n - 1)))]
    if t[-1] > seconds - 4:
        return None
    t += rng.uniform(1, seconds - t[-1] - 2)
    if own:
        X = X[~((apart(X[:, 1], b) < OWN) & (X[:, 0] > t[0] - 3) & (X[:, 0] < t[-1] + 3))]
    row = np.stack([t, slow.turn(b + rng.normal(0, 1, n)), float(r["snr"]) + rng.normal(0, 1, n), np.full(n, float(r["low"]))], 1)
    Z = np.concatenate([X, row])
    Z = Z[np.argsort(Z[:, 0], kind="stable")]
    return any(apart(v[5], b) < 10 and v[0] < t[-1] and v[1] > t[0] for v in slow.bouts(*Z.T))


def close(a, b):
    """Pairs of clicks 0.06 to 0.25 s apart. One whale does not click twice in that time, echoes do"""
    return sum(np.searchsorted(b, a + hi).sum() - np.searchsorted(b, a + lo).sum() for lo, hi in ((0.06, 0.25), (-0.25, -0.06)))


def recording(path):
    z = np.load(path)
    cal, seconds = CAL[SEASON[path.stem.split(".")[0]]], len(z["noise"])
    d, u = slow.lander.directions(z["d"], cal, 11.8)
    X = np.stack([d[:, 0].astype(float), slow.lander.azel(u, cal["up"])[0], d[:, 1], d[:, 9]], 1)
    h = np.array([c for c, _ in slow.listeners(X[:, 0], X[:, 1], [])])
    rng = np.random.default_rng(int(path.stem.split(".")[1][:8]))
    anywhere, listed, pairs, loud = [], [], [], []
    for _ in range(240):
        b = rng.uniform(-180, 180)
        anywhere.append((apart(h, b).min(), put(X, seconds, b, rng)))
    for i, c in enumerate(h):
        near = (apart(np.delete(h, i), c) < 30).sum()
        loud.append((near > 0, np.median(X[apart(X[:, 1], c) < OWN, 2])))
        listed += [(near, own, put(X, seconds, c, rng, own)) for _ in range(60) for own in (False, True)]
        for e in h[:i]:
            a, b = (np.sort(X[apart(X[:, 1], q) < OWN, 0]) for q in (c, e))
            shift = rng.uniform(3, 20, 80) * np.repeat([1, -1], 40)
            pairs.append((apart(c, e), close(a, b), np.mean([close(a, np.sort((b + s) % seconds)) for s in shift])))
    return " ".join(f"{c:.0f}" for c in h) == HEARD[path.stem], anywhere, listed, pairs, np.array(loud, float)


if __name__ == "__main__":
    F = sorted(Path(sys.argv[1]).glob("clicks/*.npz"))
    with Pool(5) as p:
        same, anywhere, listed, pairs, loud = zip(*p.map(recording, F, chunksize=1))
    print(f"{len(F)} recordings, in {sum(same)} our run gives exactly the published directions")
    A = np.array([v for r in anywhere for v in r if v[1] is not None], float)
    print(f"{len(A)} rows put at any direction, {A[:, 1].mean():.0%} found. By the angle to the nearest hunting whale: "
          + ", ".join(f"{lo}-{hi - 1}: {A[g, 1].mean():.0%} of {g.sum()}" for lo, hi in ((0, 6), (6, 10), (10, 13), (13, 20), (20, 30), (30, 60), (60, 181)) for g in [(A[:, 0] >= lo) & (A[:, 0] < hi)]))
    B = np.array([v for r in listed for v in r if v[2] is not None], float)
    for own, name in ((1, "that stops its usual clicks for them"), (0, "whose usual clicks go on")):
        print(f"Rows of a hunting whale {name}: " + ", ".join(f"{n}{' or more' if n == 2 else ''} others closer than 30 degrees {B[g, 2].mean():.0%} of {g.sum()}" for n in range(3) for g in [(np.minimum(B[:, 0], 2) == n) & (B[:, 1] == own)]))
    P = np.array([v for r in pairs for v in r])
    print("Clicks 0.06 to 0.25 s apart in two directions, seen / expected of two whales that do not listen to each other: "
          + ", ".join(f"{lo}-{hi - 1} degrees {P[g, 1].sum() / P[g, 2].sum():.2f} in {g.sum()} pairs" for lo, hi in ((13, 20), (20, 30), (30, 60), (60, 181)) for g in [(P[:, 0] >= lo) & (P[:, 0] < hi)]))
    D = np.array([v[v[:, 0] == 1, 1].mean() - v[v[:, 0] == 0, 1].mean() for v in loud if len(set(v[:, 0])) == 2])
    q = np.percentile(np.random.default_rng(0).choice(D, (4000, len(D))).mean(1), [2.5, 97.5])
    print(f"Loudness of the usual clicks, whales with another closer than 30 degrees minus those without, inside a recording: {D.mean():+.1f} dB ({q[0]:+.1f} to {q[1]:+.1f}) in {len(D)} recordings")
