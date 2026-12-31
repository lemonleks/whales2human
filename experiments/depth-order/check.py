"""Independent replay from S2576. Expand the rational weights into identical copies."""
import csv
import gzip
import hashlib
import math
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean, median

import numpy as np

HERE = Path(__file__).resolve().parent


def bearing(rows):
    angles = sorted(r[2] for r in rows)
    if angles[-1] - angles[0] > 180:
        gaps = np.diff(angles + [angles[0] + 360])
        cut = int(gaps.argmax()) + 1
        if cut < len(angles):
            angles = angles[cut:] + [x + 360 for x in angles[:cut]]
    return median(angles) % 360


def cases(season, exclude, dates):
    """Assemble all the directed pairs at each eligible target minute."""
    strict = exclude is not None
    files = defaultdict(lambda: defaultdict(dict))
    with gzip.open(HERE.parent / "forecast" / (season + ".csv.gz"), "rt") as data:
        for row in csv.DictReader(data):
            unit, stamp = row["recording"].split(".")
            start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
            if dates.setdefault(start.date(), season) != season:
                raise ValueError(f"Shared season date at {start}")
            site = row["site"].upper()
            if strict and (site, unit[4:], stamp[:8]) in exclude:
                continue
            t = int(row["minute"])
            if 0 <= t < 30 and row["depth"]:
                table = files[site, unit, start][row["whale"]]
                assert t not in table
                table[t] = tuple(float(row[k]) for k in ("depth", "rate", "bearing", "range"))

    history = defaultdict(list)
    for key, tracks in sorted(files.items()):
        site, unit, start = key
        log = history[site, unit]
        prev = [d for when, d in log if start - when <= timedelta(days=30)]
        log.extend((start, fmean(v[0] for v in tr.values())) for tr in tracks.values())
        if len(prev) < 5 or len(tracks) < 2:
            continue
        usual = fmean(prev)
        mid = {w: bearing(tr.values()) for w, tr in tracks.items()}
        eligible = {}
        for t in range(30):
            past = {w: [tr[m] for m in (t-2, t-1) if m in tr] for w, tr in tracks.items()}
            active = {w for w, p in past.items() if p and
                      (not strict or (len(p) == 2 and max(v[3] for v in p) <= 3500))}
            for b in sorted(active):
                future = [tracks[b][m][0] for m in (t+1, t+2) if m in tracks[b]]
                if len(future) < (2 if strict else 1):
                    continue
                depth, rate = map(fmean, list(zip(*past[b]))[:2])
                z = depth / 500
                features = [1, depth-usual, rate, z, min(z, 0.6), z*z, rate*z]
                for a in sorted(active - {b}):
                    diffs = ([p[2]-q[2] for p, q in zip(past[a], past[b])] if strict
                             else [mid[a]-mid[b]])
                    if all(abs(math.remainder(x, 360)) >= 15 for x in diffs):
                        cue = fmean(v[0] for v in past[a]) - usual
                        eligible.setdefault((b, t), []).append(
                            ((key, a, b), t, features + [cue], fmean(future)-usual))
        for alternatives in eligible.values():
            for example in alternatives:
                yield (*example, len(eligible) * len(alternatives))


def design(rows):
    return [np.array(column) for column in list(zip(*rows))[2:]]


def scores(loss):
    raw, baseline, observed, independent, worst = np.asarray(loss).T
    s = 100 * (baseline - observed) / raw
    w = 100 * (baseline - worst) / raw
    return np.stack((s, 100 * (baseline - independent) / raw, w, w - s/2), axis=-1)


def report(totals):
    blocks = []
    last = None
    for day in sorted(totals):
        if last is None or (day - last).days > 1:
            blocks.append(np.zeros(5))
        blocks[-1] += totals[day]
        last = day
    total = np.sum(blocks, axis=0)
    n = len(blocks)
    draw = np.random.default_rng(2331).integers(n, size=(10000, n))
    limits = np.percentile(scores(np.array(blocks)[draw].sum(axis=1)), [2.5, 97.5], axis=0)
    print(n, "blocks. Columns: observed, independent, worst, worst minus half observed")
    print("all", scores(total).round(7))
    print("intervals", limits.round(7))
    print("deletion minima", scores(total - blocks).min(axis=0).round(7))
    return scores(total)[0]


def replay(train, test, conditional):
    X, target, d = design(train)
    x, y, den = design(test)
    if conditional:
        def fit(k):
            # Extra observations with zero targets supply the ridge penalty.
            A = np.vstack((X[:, :k] / np.sqrt(d[:, None]), math.sqrt(1e-9) * np.eye(k)))
            return np.linalg.lstsq(A, np.r_[target / np.sqrt(d), np.zeros(k)], rcond=None)[0]
        base = x[:, :-1] @ fit(7)
        coef = fit(8)
        residual, signal = y - x[:, :-1] @ coef[:-1], x[:, -1] * coef[-1]
    else:
        cue = X[:, -1]
        beta = np.sum(cue * target / d) / np.sum(cue**2 / d)
        base, residual, signal = np.zeros_like(y), y, x[:, -1] * beta

    pairs = defaultdict(list)
    for j, row in enumerate(test):
        pairs[row[0]].append(j)
    totals = defaultdict(lambda: np.zeros(5))
    for (key, a, b), ix in pairs.items():
        # Every expanded row now has the same mass, so a permutation suffices.
        common = math.lcm(*den[ix].tolist())
        i = np.repeat(ix, common // den[ix])
        u, v = signal[i], residual[i]
        worst = np.sum((np.sort(u) - np.sort(v)[::-1])**2)
        independent = np.sum(u*u + v*v) - 2 * np.sum(u) * np.mean(v)
        sums = np.array([np.sum(y[i]**2), np.sum((y[i] - base[i])**2),
                         np.sum((u-v)**2), independent, worst]) / common
        totals[key[2].date()] += sums
    print("history" if conditional else "alone", "train, audit, pairs, dates",
          len(train), len(test), len(pairs), len(totals))
    return report(totals)


if __name__ == "__main__":
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sha, path = line.split()
        if hashlib.sha256((HERE.parents[1] / path).read_bytes()).hexdigest() != sha:
            raise ValueError(f"Changed input {path}")
    with (HERE.parent / "which-animal/kinds.csv").open() as data:
        other = {(r["recorder"][:3], r["recorder"][-3:], r["day"])
                 for r in csv.DictReader(data) if r["kind"] == "other"}
    for exclude in (None, other):
        print("measurement challenge" if exclude is not None else "original")
        days = {}
        fit_rows, first, last = [list(cases(s, exclude, days))
                                 for s in ("2018-2019", "2017-2018", "2019-2020")]
        audit_rows = first + last
        observed = replay(fit_rows, audit_rows, False)
        if exclude is None and (len(audit_rows) != 3439 or round(observed, 1) != 21.3):
            raise ValueError("Failed to reproduce the parent score")
        replay(fit_rows, audit_rows, True)
