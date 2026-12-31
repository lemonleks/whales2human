"""The near plants once more, asked for in review of #5055 by @abarsegov: does the pair pass the whole rule of the finder, and in which second does the finder put it?

    python3 replay.py run CLICKS SOUND REPLAY.csv.gz JOBS    the same 5,000 plants as in plants-near.csv.gz
    python3 replay.py read REPLAY.csv.gz [FOUND.pkl]         with FOUND: the ratio of the score with this recovery"""

import collections
import csv
import gzip
import multiprocessing
import pickle
import sys

import numpy as np
import plants
import voices

BINS = ("0 to 1 s", "1 to 2 s", "2 to 3 s", "later")
ENDS = ("first coda not matched", "planted coda not matched", "neither matched", "both in one row", "pulses not told apart", "same rhythm", "4 degrees or more", *(f"a pair, {b}" for b in BINS), *(f"a pair, reversed, {b}" for b in BINS))


def replay_one(job):
    out = []
    for lag, some, i, j in plants.mixed(job):
        way = after = pair = ""
        if i is None or j is None:
            end = ENDS[2] if i is j else ENDS[0] if i is None else ENDS[1]
        elif i == j:
            end = ENDS[3]
        else:
            a, b = some[i], some[j]
            degrees, after = np.degrees(np.arccos(np.clip(a["way"] @ b["way"], -1, 1))), b["t"][0] - a["t"][0]
            pair = int((min(i, j), max(i, j)) in voices.pairs(some))
            second = BINS[min(int(abs(after)), 3)]
            end = f"a pair, {'reversed, ' if after < 0 else ''}{second}" if pair else ENDS[4] if not voices.two(a, b) else ENDS[5] if voices.echo(a, b) else ENDS[6]
            way, after = f"{degrees:.2f}", f"{after:.4f}"
        out.append((job[0], f"{lag:.4f}", *("" if k is None else k for k in (i, j)), len(some), way, after, pair, end))
    return out


def run(clicks, folder, out, jobs):
    work = plants.trials(clicks, folder, 5000, 4)
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(replay_one, work, chunksize=4) for r in some]
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("encounter lag row_first row_planted rows degrees lag_found pair end".split())
        w.writerows(rows)
    read(out)


def by_found(x, column=4):
    """Recovery as the field sees it: a pair counts in the second in which it is found. x: encounter, planted lag, 0, 0, found lag (-1: no pair)"""
    n, m = (x[:, 1] < 1).sum(), (x[:, 1] >= 1).sum()
    a, b = ((x[:, 4] >= 0) & (x[:, 4] < 1)).sum(), ((x[:, 4] >= 1) & (x[:, 4] < 3)).sum()
    return a / n / (b / m) if n and m and b else np.nan


def read(path, found=None):
    with gzip.open(path, "rt") as f:
        rows = list(csv.DictReader(f))
    lag = np.array([float(r["lag"]) for r in rows])
    count = [collections.Counter(r["end"] for r, g in zip(rows, (lag >= a) & ((lag < a + 1) | (a == 2)), strict=True) if g) for a in range(3)]
    print(f"{len(rows)} plants. Planted in second:".ljust(42), "".join(f"{b:>16}" for b in BINS[:3]))
    print("all".ljust(42), "".join(f"{sum(c.values()):>16}" for c in count))
    for e in ENDS:
        print(e.ljust(42), "".join(f"{c[e]:>7} ({c[e] / sum(c.values()):5.1%})" for c in count))
    x = np.array([[float(r["encounter"]), float(r["lag"]), 0, 0, abs(float(r["lag_found"])) if r["pair"] == "1" else -1] for r in rows])
    old = plants.recovery(np.c_[x[:, :4], x[:, 4] >= 0])
    plants.recovery = by_found  # also inside plants.draws and score.result
    lo, hi = np.percentile(plants.draws(x, 2000, np.random.default_rng(plants.SEED)), [2.5, 97.5])
    print(f"recovery with the whole pair rule, second as planted: {old:.3f}")
    print(f"recovery with the whole pair rule, second as found: {by_found(x):.3f} ({lo:.2f} to {hi:.2f})")
    if found:
        import score

        with open(found, "rb") as f:
            a, b = score.cells(score.cases(pickle.load(f)))
        print(f"all pairs, {a.sum():.0f} and {b.sum():.0f} cells, corrected with it:", score.show(score.result(a, b, x, np.random.default_rng(plants.SEED))))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "run" and len(rest) == 4:
        run(*rest)
    elif step == "read" and len(rest) in (1, 2):
        read(*rest)
    else:
        sys.exit(__doc__)
