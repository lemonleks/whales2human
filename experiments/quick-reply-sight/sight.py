"""Which of three pause tests notices a planted quick reply? Follows plan.md.

    python3 -IB experiments/quick-reply-sight/sight.py check D
    python3 -IB experiments/quick-reply-sight/sight.py run D [--jobs 8]

D holds S19A/dswp-2014-2016-retagged-maor-2025.csv, outside the repository.
Reading the table, the runs and the bounds are the published programs' own.
"""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP))
import pause_floor as floor  # noqa: E402
import pause_phase as phase  # noqa: E402
import shared_pause as parent  # noqa: E402

CUT, STEP, SPREAD, SEED = 2.5, 10.0, 0.1, 20261230
SHIFTS, WORLDS, EMPTY = 99, 400, 1000
DELAYS = (0.3, 0.6, 1.0, 1.5, 2.3, 3.0)
SHARES = (0.10, 0.25, 0.50, 1.00)
SIZES = {(291, 1049)}         # runs and known starts of T-1268. mended.py adds the repaired table
TESTS = ("fit", "more", "fewer", "scan", "scan-short")


class Run:
    """Calls of one unbroken series. Times are seconds, labels small integers."""

    def __init__(self, date, tag, marks):
        self.date, self.tag = date, tag
        self.start = np.array([float(m.start - marks[0].start) for m in marks])
        self.dur = np.array([float(m.duration) for m in marks])
        names = sorted({m.role for m in marks})
        self.role = np.array([names.index(m.role) for m in marks])
        self.k = len(names)
        self.a, self.b = self.role[:-1], self.role[1:]
        self.change = self.a != self.b
        self.lines = [m.line for m in marks[1:]]

    def pauses(self, start):
        return start[1:] - start[:-1] - self.dur[:-1]

    def bounds(self, start):
        """How far each label can move against the first one, with both ends held."""
        d = np.full((self.k, self.k), np.inf)
        np.fill_diagonal(d, 0.0)
        for a, b, gap, step in zip(self.a, self.b, self.pauses(start), np.diff(start)):
            d[a, b] = min(d[a, b], STEP - step)
            d[b, a] = min(d[b, a], gap)
        first, last = self.role[0], self.role[-1]
        d[first, last] = d[last, first] = 0.0
        for k in range(self.k):
            d = np.minimum(d, d[:, k:k + 1] + d[k:k + 1, :])
        return -d[:, first], d[first]

    def slide(self, start, n, rng):
        """n legal placements, uniform over the joint shifts of the labels."""
        lo, hi = self.bounds(start)
        free = hi - lo > 1e-9
        if not free.any():
            return np.repeat(start[None], n, 0)
        got, need, size = [], n, max(4 * n, 64)
        for _ in range(2000):
            shift = np.zeros((size, self.k))
            shift[:, free] = rng.uniform(lo[free], hi[free], (size, int(free.sum())))
            t = start + shift[:, self.role]
            ok = ((t[:, 1:] - t[:, :-1] - self.dur[:-1] >= -1e-9)
                  & (np.diff(t, axis=1) <= STEP + 1e-9)).all(1)
            t = t[ok][:need]
            got.append(t)
            need -= len(t)
            if not need:
                return np.concatenate(got)
            size = min(4 * size, 200000)
        raise ArithmeticError(f"no legal placement near line {self.lines[0]}")


class Sample:
    """Everything about the known starts (1,049 in the published table) that does not depend on time."""

    def __init__(self, root):
        groups = floor.read_marks(root)
        self.runs = [Run(key[0], key[1], r) for key, marks in sorted(groups.items())
                     for r in floor.runs(marks, False)]
        by_line = {t["line"]: t for t in parent.load(root)[0]}
        rows = [(i, j, run.lines[j]) for i, run in enumerate(self.runs)
                for j in range(2, len(run.lines))]
        if (len(self.runs), len(rows)) not in SIZES or {r[2] for r in rows} != set(by_line):
            raise ValueError("not the sample of T-1268")
        known = [by_line[line] for _, _, line in rows]
        self.y = np.array([t["y"] for t in known])
        self.recorded = np.array([t["p"] for t in known])
        self.fixed = np.array([t["x"][:-1] for t in known])
        self.dates = np.array([t["date"] for t in known])
        self.days = sorted(set(self.dates))
        self.tag = np.array([t["tag"] for t in known])
        best = {}
        for day in self.days:
            tags, count = np.unique(self.tag[self.dates == day], return_counts=True)
            best[day] = max(zip(count, tags))[1]
        self.single = np.array([best[d] == t for d, t in zip(self.dates, self.tag)])
        self.place = [slice(o, o + len(r.lines) - 2) for r, o in zip(
            self.runs, np.cumsum([0] + [len(r.lines) - 2 for r in self.runs]))]

    def table(self, starts):
        """Pause and previous pause at each known start. starts: one array per run, n x calls."""
        n = len(starts[0])
        now, before = np.empty((n, len(self.y))), np.empty((n, len(self.y)))
        for run, where, t in zip(self.runs, self.place, starts):
            p = np.maximum(t[:, 1:] - t[:, :-1] - run.dur[:-1], 0.0)
            now[:, where], before[:, where] = p[:, 2:], p[:, 1:-1]
        return now, before


def logistic(x, y, w):
    """Many weighted ridge logistic fits at once, as in shared_pause.fit. x: n x rows x terms."""
    n, _, k = x.shape
    beta, ridge = np.zeros((n, k)), np.full(k, 2 * parent.RIDGE)
    ridge[0] = 0.0
    xt = x.transpose(0, 2, 1)
    for _ in range(50):
        z = np.clip((x @ beta[:, :, None])[:, :, 0], -700, 700)
        p = 1 / (1 + np.exp(-z))
        grad = (xt @ (w * (p - y))[:, :, None])[:, :, 0] + ridge * beta
        hess = xt @ (x * (w * p * (1 - p))[:, :, None]) + np.diag(ridge)
        step = np.linalg.solve(hess, grad[:, :, None])[:, :, 0]
        beta -= step
        if np.abs(step).max() < 1e-10:
            break
    return beta


def gains(sample, now, before):
    """The fitted test of T-1447 for every table: gain by date, NaN where not scored."""
    n, out = len(now), np.full((len(now), len(sample.days)), np.nan)
    raw = np.concatenate([np.broadcast_to(sample.fixed, (n, *sample.fixed.shape)),
                          np.log1p(before)[:, :, None], np.log1p(now)[:, :, None]], 2)
    for d, day in enumerate(sample.days):
        held = sample.dates == day
        lo, hi = -np.inf, np.inf
        for answer in (0, 1):
            v = now[:, ~held & (sample.y == answer)]
            lo = np.maximum(lo, np.quantile(v, .10, axis=1))
            hi = np.minimum(hi, np.quantile(v, .90, axis=1))
        inside = (now >= lo[:, None]) & (now <= hi[:, None])
        test = inside & held
        ones = (test & (sample.y == 1)).sum(1)
        use = np.flatnonzero((test.sum(1) >= 10) & (ones >= 3) & (test.sum(1) - ones >= 3))
        if not len(use):
            continue
        train = (inside & ~held)[use]
        weight = np.zeros(train.shape)
        for other in sample.days:
            col = np.flatnonzero(sample.dates == other)
            weight[:, col] = train[:, col] / np.maximum(train[:, col].sum(1), 1)[:, None]
        loss = []
        for terms in (slice(0, 6), slice(0, 7)):
            r = raw[use][:, :, terms]
            size = train.sum(1)[:, None]
            mean = (r * train[:, :, None]).sum(1) / size
            sd = np.sqrt((((r - mean[:, None]) ** 2) * train[:, :, None]).sum(1) / size)
            sd[sd == 0] = 1.0
            x = np.concatenate([np.ones((*r.shape[:2], 1)), (r - mean[:, None]) / sd[:, None]], 2)
            most = int(train.sum(1).max())
            pick = np.argsort(~train, axis=1, kind="stable")[:, :most]
            beta = logistic(np.take_along_axis(x, pick[:, :, None], 1), sample.y[pick],
                            np.take_along_axis(weight, pick, 1))
            z = np.clip((x[:, held] @ beta[:, :, None])[:, :, 0], -700, 700)
            miss = (sample.y[held] - 1 / (1 + np.exp(-z))) ** 2
            loss.append((miss * test[use][:, held]).sum(1) / test[use].sum(1))
        out[use, d] = loss[0] - loss[1]
    return out


def largest(rows):
    """For each row of pauses, the largest difference in count from the mean of all rows."""
    n, size = rows.shape
    rows = np.sort(rows, 1)
    pool = np.sort(rows, None)
    rank = np.arange(size)
    below = np.searchsorted(pool, rows, "left") / n - rank
    through = rank + 1 - np.searchsorted(pool, rows, "right") / n
    return np.maximum(below.max(1), through.max(1))


def judge(sample, now, before):
    """Row 0 is the table under test, the others are its own shifts. True: the test fires."""
    n = len(now)
    g = gains(sample, now, before)
    dates = (~np.isnan(g)).sum(1)
    mean = np.nanmean(np.where(dates[:, None] >= 6, g, -np.inf), 1)
    missing = (dates[1:] < 6).sum()
    fit = dates[0] >= 6 and (1 + (mean[1:] >= mean[0]).sum() + missing) / n <= .05
    if missing > .05 * (n - 1):
        fit = False
    switch = sample.y == 1
    short = (now[:, switch] < CUT).sum(1)
    one = now[:, switch & sample.single]
    peak = largest(one)
    count = (one < CUT).sum(1)
    shortage = count.mean() - count[0]
    return dict(zip(TESTS, (
        bool(fit),
        (1 + (short[1:] >= short[0]).sum()) / n <= .05,
        (1 + (short[1:] <= short[0]).sum()) / n <= .05,
        (1 + (peak[1:] >= peak[0] - 1e-9).sum()) / n <= .05,
        shortage > 0 and (1 + (peak[1:] >= shortage - 1e-9).sum()) / n <= .05))), short


def answer(run, start, delay, share, rng):
    """Single plant: some calls after a change of label start 'delay' after the last call ends."""
    t, moved, chosen, chances = start.copy(), 0, 0, 0
    for j in np.flatnonzero(run.change):
        chances += 1
        if rng.random() >= share:
            continue
        chosen += 1
        new = t[j] + run.dur[j] + delay * np.exp(SPREAD * rng.standard_normal())
        after = np.inf if j + 2 == len(t) else t[j + 2]
        if (new - t[j] <= STEP and new + run.dur[j + 1] <= after
                and (after == np.inf or after - new <= STEP)):
            t[j + 1] = new
            moved += 1
    return t, np.array([moved, chosen, chances])


def voice(run, start, delay, share, rng):
    """Whole plant: of 200 legal placements take the one whose changes come nearest to 'delay'."""
    if rng.random() >= share or not run.change.any():
        return start
    t = run.slide(start, 200, rng)
    p = np.maximum((t[:, 1:] - t[:, :-1] - run.dur[:-1])[:, run.change], .01)
    return t[np.abs(np.log(p / delay)).mean(1).argmin()]


@lru_cache(1)
def sample_of(root):
    return Sample(Path(root))


def planted(sample, kind, delay, share, seed):
    rng = np.random.default_rng(seed)
    starts, counts = [], np.zeros(3, int)  # calls moved, chosen, and all changes
    for run in sample.runs:
        t = run.slide(run.start, 1, rng)[0]
        if kind == "single":
            t, some = answer(run, t, delay, share, rng)
            counts += some
        elif kind == "whole":
            t = voice(run, t, delay, share, rng)
        starts.append(t)
    return starts, counts, rng


def world(job):
    root, kind, delay, share, seed = job
    sample = sample_of(root)
    starts, counts, rng = planted(sample, kind, delay, share, seed)
    tables = [np.concatenate([t[None], run.slide(t, SHIFTS, rng)])
              for run, t in zip(sample.runs, starts)]
    now, before = sample.table(tables)
    fired, short = judge(sample, now, before)
    return ([fired[t] for t in TESTS], counts, int(short[0]), float(short[1:].mean()),
            bool((short[1:] > short[0]).all()))


def settings():
    yield "none", 0.0, 0.0, EMPTY
    for delay in DELAYS:
        for share in SHARES:
            yield "single", delay, share, WORLDS
    for delay in DELAYS:
        yield "whole", delay, 1.0, WORLDS


def check(root):
    """Published numbers from this program's own arithmetic, no planted reply."""
    sample = Sample(Path(root))
    now, before = sample.table([r.start[None] for r in sample.runs])
    print("largest difference in a pause from the parent", np.abs(now[0] - sample.recorded).max())
    g = gains(sample, now, before)[0]
    print("recorded gain %.6f on %d dates" % (np.nanmean(g), (~np.isnan(g)).sum()))
    print("short changes", int((now[0, sample.y == 1] < CUT).sum()), "of", int(sample.y.sum()),
          "one tag per date", int((now[0, (sample.y == 1) & sample.single] < CUT).sum()),
          "of", int(((sample.y == 1) & sample.single).sum()))
    # The published shifts themselves, drawn by the published program.
    targets, _ = parent.load(Path(root))
    runs = [r for _, marks in sorted(floor.read_marks(Path(root)).items())
            for r in floor.runs(marks, False)]
    blocks = []
    for run in runs:
        gaps, box, _ = phase.space(run, True)
        blocks.append((gaps, box))
    order = {t["line"]: i for i, t in enumerate(targets)}
    mine = [order[line] for run in sample.runs for line in run.lines[2:]]
    now, before = [], []
    for i in range(999):
        rows = phase.shifted(targets, blocks, 20261222 + i)
        now.append([rows[j]["p"] for j in mine])
        before.append([np.expm1(rows[j]["x"][-1]) for j in mine])
    drawn = gains(sample, np.array(now), np.array(before))
    means = np.nanmean(drawn, 1)
    print("published shifts at or above the recorded gain", int((means >= np.nanmean(g)).sum()),
          "of 999, median %.6f" % np.median(means))
    print("short changes in them", *(int(v) for v in np.quantile(
        (np.array(now)[:, sample.y == 1] < CUT).sum(1), [0, .5, 1])))
    rng = np.random.default_rng(SEED)
    own, prev = sample.table([r.slide(r.start, 999, rng) for r in sample.runs])
    means = np.nanmean(gains(sample, own, prev), 1)
    print("shifts of this program at or above it", int((means >= np.nanmean(g)).sum()),
          "of 999, median %.6f" % np.median(means), "short changes",
          *(int(v) for v in np.quantile((own[:, sample.y == 1] < CUT).sum(1), [0, .5, 1])))


def simulate(root, jobs, shares=None):
    print("kind", "delay", "share", "worlds", *TESTS, "moved/chosen", "moved/changes", "short",
          "expected", "below-all", sep="\t")
    with ProcessPoolExecutor(jobs) as pool:
        for s, (kind, delay, share, n) in enumerate(settings()):
            if shares and share not in shares:
                continue
            work = [(root, kind, delay, share, (SEED, s, w)) for w in range(n)]
            rows = list(pool.map(world, work, chunksize=5))
            fired = np.array([r[0] for r in rows]).sum(0)
            moved, chosen, chances = sum(r[1] for r in rows)
            print(kind, delay, share, n, *fired,
                  *("%.3f" % (moved / of) if of else "-" for of in (chosen, chances)),
                  "%.1f" % np.mean([r[2] for r in rows]), "%.1f" % np.mean([r[3] for r in rows]),
                  sum(r[4] for r in rows), sep="\t", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("what", choices=("check", "run"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    folder = args.root.resolve()
    if folder.is_relative_to(EXP.parent):
        parser.error("keep inputs outside the repository")
    check(str(folder)) if args.what == "check" else simulate(str(folder), args.jobs)
