"""Exploratory after the bend and step failures. No additional success test."""
import numpy as np

from trend import adjacency, choices, tail


def shape(n):
    i = np.arange(n)
    return np.array([abs(2*i-n+1), (2*i >= n).astype(int)]).T


def gulf_shape(data):
    """Hold trend, central bend and half contrast, then also own activity."""
    rng = np.random.default_rng(286)
    plant = np.random.default_rng(28550)
    for mode in ("shape", "shape+activity", "activity", "shape+pause", "prior", "shape+prior"):
        stats, sizes, variable = [], [], 0
        slopes = [0., .25, .5, 1.5]
        made = np.zeros((len(slopes), 2000))
        for rows in data.values():
            draws = []
            for row in np.array(rows).reshape(-1, 10, 7):
                r = row[:, 4].astype(int)
                # interval since prior qualifying dive and current dive duration above own median
                activity = np.stack([row[:, 5], row[:, 1]-row[:, 0]], axis=1)
                busy = (activity > np.median(activity, axis=0)).astype(int)
                prior = np.sign(row[:, 5:7] - np.median(row[:, 5:7], axis=0)).astype(int)
                design = {"shape": shape(10), "activity": busy, "prior": prior,
                          "shape+prior": np.column_stack([shape(10), prior]),
                          "shape+pause": np.column_stack([shape(10), busy[:, 0]]),
                          "shape+activity": np.column_stack([shape(10), busy])}[mode]
                pool = r[next(choices(r))]
                pool = pool[np.all(pool @ design == r @ design, axis=1)]
                s = adjacency(pool)
                for j, theta in enumerate(slopes):
                    w = np.exp(theta*9*s)
                    made[j] += plant.choice(s, 2000, p=w/w.sum()) / (len(rows)//10 * len(data))
                sizes.append(len(s))
                variable += int(np.ptp(s) > 1e-12)
                draws.append(np.r_[adjacency(r), s.mean(), rng.choice(s, 49999)])
            stats.append(np.mean(draws, axis=0))
        obs, ref, *sim = np.mean(stats, axis=0)
        print("G", mode, "n variable", variable, "median support", np.median(sizes),
              "observed", obs, "expected", ref, "p/upper", tail(np.r_[obs, sim]))
        exceed = len(sim)-np.searchsorted(np.sort(sim), made-1e-12)
        print("rejections in 2000 at", slopes, ((1+exceed)/50000 <= .05/3).sum(axis=1))
        print("by whale", np.round([v[0]-v[1] for v in stats], 5))


def offsets(data, cohort):
    """Two further checks on the central shape model. Report every shift."""
    from itertools import product
    from collections import defaultdict

    shift = []
    first = defaultdict(list)
    for t, rows in data.items():
        deltas = []
        for j, row in enumerate(np.array(rows).reshape(-1, 10, 7)):
            r = row[:, 4].astype(int)
            v = r[next(choices(r))]
            trend = shape(10)
            pool = v[np.all(v @ trend == r @ trend, axis=1)]
            pause = (row[:, 5] > np.median(row[:, 5])).astype(int)
            design = np.stack([np.roll(pause, k) for k in range(10)], axis=1)
            ok = pool @ design == r @ design
            deltas.append(adjacency(r) - adjacency(pool) @ ok / ok.sum(0))
            if j == 0:
                # All rows have ten untied ranks, hence a common denominator of 297.
                obs = int(r[1:] @ r[:-1])
                scores = (pool[:, 1:] * pool[:, :-1]).sum(1)
                counts = np.bincount(scores-scores.min()).astype(object)
                first[cohort(t)].append((counts, obs-int(scores.min())))
        shift.append(np.mean(deltas, axis=0))
    print("shape, then shifted pause, excess for shifts 0..9", np.round(np.mean(shift, axis=0), 6))

    def exact(items):
        hist, cut = np.array([1], dtype=object), 0
        for counts, d in items:
            hist = np.convolve(hist, counts)
            cut += d
        return sum(hist[cut:]) / sum(hist)

    ps = [exact(row) for row in product(*first.values())]
    print("shape, first stretch, first IDs", ps[0], "range", min(ps), max(ps),
          "at cutoff", sum(p <= .05/3 for p in ps))
    # The two 2007 cohorts overlap in time. Keep the earlier cohort's first tag.
    print("shape, join 2007", exact([v[0] for k, v in first.items() if k != "April"]))
