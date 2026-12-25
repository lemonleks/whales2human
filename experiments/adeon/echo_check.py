"""Take out echoes that cannot be the whale's own. See echo-check.md.

    python3 echo_check.py TRACKS.pkl CLICKS_DIR OUT.pkl [--jobs N] [--table TRACKS.csv]      TRACKS.csv: one row for each track

The delay of the echo and the elevation of the direct sound place a whale, and so foretell the elevation at which its echo comes down.
scan.py never compared that with the elevation it measured. In a crowd the "echo" can be a click of another whale in nearly the same direction."""
import argparse
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import lander

LIMIT, LEAST = 5.0, 15                                 # degrees. Bent rays of real water move it by up to 4.6 (rays.py), errors of single clicks by about 2


def misfit(direct, echo, delay, up, depth):
    """elevation of the echo less the one foretold, degrees, click by click"""
    _, low = lander.azel(direct, up)
    _, high = lander.azel(echo, up)
    r, d = lander.locate(low, delay, depth)
    return high - np.degrees(np.arctan2(depth + d, r))


def one(job):
    name, path, cal, depth, old = job
    with np.load(path) as q:
        new, more = lander.whales(q["d"], cal, depth)
    if len(new) != len(old) or not new:
        return name, None, []
    az, el = lander.azel(more["direct"], cal["up"])
    place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, el))}
    out, notes = [], []
    for w in new:
        m = np.flatnonzero(w["paired"])
        i = np.array([place.get((float(a), float(b)), -1) for a, b in zip(w["raw_az"][m], w["raw_el"][m])])
        assert (i >= 0).all()
        # running middle of 15 clicks, as for the track itself
        off = lander.runmed(misfit(more["direct"][i], more["echo"][i], more["delay"][i], cal["up"], depth), 15)
        ok = abs(off) <= LIMIT
        notes.append((float(np.median(off)), len(m), int(ok.sum()), len(new), float(np.std(np.diff(w["lag"][m])))))
        if ok.sum() < LEAST:
            continue
        k, t = m[ok], w["t"]
        lag = np.interp(t, t[m], w["lag"][m])           # the delay of a paired click is the smoothed one of the track
        A = np.interp(t, t[k], lander.runmed(np.degrees(np.unwrap(np.radians(w["raw_az"][k]))), 15))
        E = np.interp(t, t[k], lander.runmed(w["raw_el"][k], 15))
        L = np.interp(t, t[k], lander.runmed(more["delay"][i][ok], 5))
        r, dep = lander.locate(E, L, depth)
        paired = np.zeros(len(t), bool)
        paired[k] = True
        out.append(dict(w, az=A, el=E, lag=L, r=r, dep=dep, paired=paired))
    return name, out, notes


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("tracks"), a.add_argument("clicks"), a.add_argument("out"), a.add_argument("--jobs", type=int, default=4), a.add_argument("--table")
    a = a.parse_args()
    x = pickle.load(open(a.tracks, "rb"))
    jobs, lost = [], 0
    for n, v in sorted(x["files"].items()):
        if v[0]:
            p = Path(a.clicks) / (n.split("/")[-1].replace(".flac", "") + ".npz")
            jobs.append((n, p, x["cal"], x["depth"], v[0]))
    notes, rows = [], []
    with Pool(a.jobs) as pool:
        for n, w, q in pool.imap_unordered(one, jobs, chunksize=4):
            if w is None:
                lost += 1
                continue
            x["files"][n] = (w, *x["files"][n][1:])
            notes += q
            rows += [(n.split("/")[-1].replace(".flac", ""), i, *v[:3]) for i, v in enumerate(q)]
    pickle.dump(x, open(a.out, "wb"))
    if a.table:
        with open(a.table, "w") as f:
            f.write("recording,track,misfit,echoes,fitting\n" + "".join(f"{n},{i},{m:.2f},{p},{k}\n" for n, i, m, p, k in sorted(rows)))
    q = np.array(notes)
    print("  whales by misfit, steps of 2 deg from -20:", np.histogram(np.clip(q[:, 0], -20, 19.9), np.arange(-20, 21, 2))[0].tolist())
    print(f"{Path(a.tracks).stem}: {len(jobs)} recordings, {lost} not remade, {len(q)} whales. Middle misfit {np.median(q[:, 0]):+.1f} deg, beyond {LIMIT:.0f} deg {np.mean(abs(q[:, 0]) > LIMIT):.1%}, "
          f"taken out {np.sum(q[:, 2] < LEAST)} whales ({np.mean(q[:, 2] < LEAST):.1%}), echoes taken out {1 - q[:, 2].sum() / q[:, 1].sum():.1%}")
    for lo, hi, say in ((1, 1, "alone"), (2, 3, "2 or 3"), (4, 6, "4 to 6"), (7, 99, "7 or more")):
        k = (q[:, 3] >= lo) & (q[:, 3] <= hi)
        if k.any():
            print(f"  tracks in the recording {say:9s}: {k.sum():5d}, beyond {LIMIT:.0f} deg {np.mean(abs(q[k, 0]) > LIMIT):.0%}, more than {LIMIT:.0f} deg too low {np.mean(q[k, 0] < -LIMIT):.0%}")
