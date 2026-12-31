"""Chosen after the planned score of sight.py had been seen. Decides nothing in plan.md.

    python3 -IB experiments/quick-reply-sight/after.py D [--jobs 8]

range    in how many planned seas the fitted test could not score six dates
window   changes after about 'delay' seconds beyond the slides, one tag per date:
         the recording against seas with a planted share, narrow and wide spread
seeds    the decision of #2649 on the recording with 20 other sets of 999 slides
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sight  # noqa: E402

SHARES = (0.02, 0.05, 0.10, 0.15, 0.25)
SPREADS = (0.1, 0.5)
WORLDS = 400


def dates_scored(sample, now):
    """Dates on which the fitted test of #1447 can score one table, without fitting."""
    n = 0
    for day in sample.days:
        held = sample.dates == day
        ends = [np.quantile(now[~held & (sample.y == a)], (.10, .90)) for a in (0, 1)]
        inside = held & (now >= max(e[0] for e in ends)) & (now <= min(e[1] for e in ends))
        ones = int(sample.y[inside].sum())
        n += inside.sum() >= 10 and ones >= 3 and inside.sum() - ones >= 3
    return n


def few(job):
    root, kind, delay, share, seed = job
    sample = sight.sample_of(root)
    starts = sight.planted(sample, kind, delay, share, seed)[0]
    return dates_scored(sample, sample.table([t[None] for t in starts])[0][0]) < 6


def beyond(sample, now):
    """Changes with a pause near each delay, row 0 less the mean of its slides."""
    one = now[:, (sample.y == 1) & sample.single]
    out = []
    for spread in SPREADS:
        for delay in sight.DELAYS:
            edge = np.exp(2.2 * spread)
            n = ((one >= delay / edge) & (one <= delay * edge)).sum(1)
            out.append((n[0], n[0] - n[1:].mean()))
    return np.array(out)


def near(job):
    root, spread, delay, share, seed = job
    sample = sight.sample_of(root)
    sight.SPREAD = spread
    starts, _, rng = sight.planted(sample, "single", delay, share, seed)
    now, _ = sample.table([np.concatenate([t[None], run.slide(t, sight.SHIFTS, rng)])
                           for run, t in zip(sample.runs, starts)])
    which = SPREADS.index(spread) * len(sight.DELAYS) + sight.DELAYS.index(delay)
    return beyond(sample, now)[which, 1]


def again(job):
    """#2649 on the recording: slides whose largest difference reaches the shortage at 2.5 s."""
    root, seed = job
    sample = sight.sample_of(root)
    rng = np.random.default_rng(seed)
    now, _ = sample.table([np.concatenate([r.start[None], r.slide(r.start, 999, rng)])
                           for r in sample.runs])
    one = now[:, (sample.y == 1) & sample.single]
    count = (one < sight.CUT).sum(1)
    return int((sight.largest(one)[1:] >= count.mean() - count[0] - 1e-9).sum())


def main(root, jobs):
    sample = sight.sample_of(root)
    with ProcessPoolExecutor(jobs) as pool:
        print("range", "kind", "delay", "share", "seas", "under six dates", sep="\t")
        for s, (kind, delay, share, n) in enumerate(sight.settings()):
            work = [(root, kind, delay, share, (sight.SEED, s, w)) for w in range(n)]
            print("range", kind, delay, share, n, sum(pool.map(few, work, chunksize=20)),
                  sep="\t", flush=True)
        hits = sorted(pool.map(again, [(root, (sight.SEED, 98, i)) for i in range(20)]))
        print("seeds", "slides of 999 reaching the shortage in 20 sets:", *hits, flush=True)
        rng = np.random.default_rng((sight.SEED, 99))
        real = beyond(sample, sample.table([np.concatenate(
            [r.start[None], r.slide(r.start, 999, rng)]) for r in sample.runs])[0])
        print("window", "spread", "delay", "recorded", "beyond slides", "share",
              "seas p05", "p50", "p95", "seas at or below the recording", "of", sep="\t")
        for i, spread in enumerate(SPREADS):
            for j, delay in enumerate(sight.DELAYS):
                count, extra = real[i * len(sight.DELAYS) + j]
                for k, share in enumerate((0.0, *SHARES)):
                    work = [(root, spread, delay, share, (sight.SEED, 100, i, j, k, w))
                            for w in range(WORLDS)]
                    got = np.array(list(pool.map(near, work, chunksize=20)))
                    print("window", spread, delay, int(count), "%.1f" % extra, share,
                          *("%.1f" % v for v in np.quantile(got, (.05, .5, .95))),
                          int((got <= extra).sum()), WORLDS, sep="\t", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    main(str(args.root.resolve()), args.jobs)
