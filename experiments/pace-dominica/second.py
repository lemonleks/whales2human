"""Second program for plan.md, written from the words of the plan alone.

    python3 -I second.py IPI_dataset.xlsx

Do recordings of one date click at a more similar pace than recordings of two dates?
Steps 1 to 6 are the Rule of ../size-pace/plan.md, the rest is the Rule of plan.md here.
"""
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import numpy as np
import openpyxl

DEALS, RUNS, SEED = 9999, 1000, 1
SHARES = np.arange(81) / 100          # r from 0 to 0.80; the step of 0.01 is my choice
SYSTEMATIC, FIRST = "systematic recordings", "1st clicks"


def whole(value, per_unit):
    """The value in whole small units, a half rounded up. None if it is not a finite number."""
    try:
        number = Decimal(str(value).strip())
    except InvalidOperation:
        return None
    return int((number * per_unit).to_integral_value(ROUND_HALF_UP)) if number.is_finite() else None


def read(path):
    """{sample: {name: {(sheet, date): [(time in µs, estimates in 0.01 ms), ...]}}}"""
    samples = {SYSTEMATIC: defaultdict(dict), FIRST: defaultdict(dict)}
    for sheet in openpyxl.load_workbook(path, read_only=True, data_only=True):
        for row in sheet.iter_rows(min_row=2, values_only=True):
            _, sample, date, name, time, *estimates = row[:8]
            time = whole(time, 1_000_000)
            if time is None:
                continue
            estimates = [e for e in (whole(v, 100) for v in estimates) if e is not None]
            places = samples[sample.strip()][str(name).strip()]
            places.setdefault((sheet.title, date.date()), []).append((time, estimates))
    return samples


def click_size(estimates):
    """Size in 0.005 ms: the sum of the two closest estimates (each in 0.01 ms), or None."""
    e = sorted(estimates)
    if len(e) < 2:
        return None
    if len(e) == 2:
        low, high = e
    elif e[1] - e[0] == e[2] - e[1]:
        if e[1] - e[0] > 10:
            return None
        low = high = e[1]
    else:
        low, high = e[:2] if e[1] - e[0] < e[2] - e[1] else e[1:]
    return low + high if high - low <= 10 and 360 <= low + high <= 1000 else None


def twice_median(values):
    v = sorted(values)
    return v[(len(v) - 1) // 2] + v[len(v) // 2]


def trains(clicks):
    """[(size in 0.0025 ms, log pace), ...] of one recording."""
    clicks = sorted(clicks, key=lambda c: c[0])
    clicks = [c for i, c in enumerate(clicks) if i == 0 or c[0] - clicks[i - 1][0] > 20_000]
    times = [c[0] for c in clicks]
    sizes = [click_size(c[1]) for c in clicks]
    gaps = [b - a for a, b in zip(times, times[1:])]
    runs, run = [], []                               # runs of gap numbers
    for i, gap in enumerate(gaps):
        if not 300_000 <= gap <= 2_000_000:
            runs.append(run)
            run = []
            continue
        if run and 4 * max(gap, gaps[i - 1]) > 5 * min(gap, gaps[i - 1]):
            runs.append(run)
            run = []
        run.append(i)
    runs.append(run)
    found = []
    for run in runs:
        if len(run) < 9:                             # 10 clicks have 9 gaps
            continue
        sized = [s for s in sizes[run[0]:run[-1] + 2] if s is not None]
        if len(sized) < 8:
            continue
        size = twice_median(sized)
        near = sum(abs(2 * s - size) <= 60 for s in sized)          # 0.15 ms
        if 10 * near >= 7 * len(sized):
            found.append((size, np.log(twice_median([gaps[i] for i in run]) / 2e6)))
    return found


class Stratum:
    """One sample, sheet and year: standard paces and the pairs of recordings that count."""

    def __init__(self, key, recordings):             # recordings: [(date, trains), ...]
        self.key, self.n = key, len(recordings)
        self.days = sorted({date for date, _ in recordings})
        self.date = np.array([self.days.index(date) for date, _ in recordings])
        self.rec = np.array([i for i, (_, found) in enumerate(recordings) for _ in found])
        size = np.array([s for _, found in recordings for s, _ in found])
        pace = np.array([p for _, found in recordings for _, p in found])
        self.z = standard(pace)
        a, b = np.triu_indices(len(pace), 1)
        keep = (self.rec[a] != self.rec[b]) & (abs(size[a] - size[b]) >= 60)
        a, b = a[keep], b[keep]
        pair = self.rec[a] * self.n + self.rec[b]    # trains stand in order of recording
        order = np.argsort(pair, kind="stable")
        self.a, self.b = a[order], b[order]
        pairs, self.start, self.count = np.unique(pair[order], return_index=True, return_counts=True)
        self.i, self.j = pairs // self.n, pairs % self.n

    def values(self, z):
        """Mean product of paces for each pair of recordings; z is runs by trains."""
        return np.add.reduceat(z[:, self.a] * z[:, self.b], self.start, axis=1) / self.count

    def deal(self, rng, times):
        return rng.permuted(np.tile(self.date, (times, 1)), axis=1)


def standard(x):
    spread = x.std(axis=-1, keepdims=True)
    return (x - x.mean(axis=-1, keepdims=True)) / np.where(spread > 0, spread, 1)


def score(strata, dates, values):
    """One score per run. A stratum without pairs of both kinds in a run has no say in it."""
    top = bottom = 0
    for s, date, value in zip(strata, dates, values):
        one = date[:, s.i] == date[:, s.j]
        n_one, n_two = one.sum(axis=1), (~one).sum(axis=1)
        both = (n_one > 0) & (n_two > 0)
        sum_one = (value * one).sum(axis=1)
        sum_two = (value * ~one).sum(axis=1)
        gap = sum_one / np.maximum(n_one, 1) - sum_two / np.maximum(n_two, 1)
        top = top + np.where(both, n_one * gap, 0)
        bottom = bottom + np.where(both, n_one, 0)
    return top / bottom


def test(strata, rng):
    """The score and its one-sided p."""
    strata = [s for s in strata if len(s.i)]
    values = [s.values(s.z[None]) for s in strata]
    real = score(strata, [s.date[None] for s in strata], values)[0]
    dealt = score(strata, [s.deal(rng, DEALS) for s in strata], values)
    return real, (1 + (dealt >= real - 1e-12).sum()) / (1 + DEALS)


def made_up(strata, share, rng):
    """Scores of RUNS made-up studies in which a date's common pace is this share of the variance."""
    strata = [s for s in strata if len(s.i)]
    dates, values = [], []
    for s in strata:
        date = s.deal(rng, RUNS)
        common = np.take_along_axis(rng.standard_normal((RUNS, len(s.days))), date, axis=1)
        z = np.sqrt(1 - share) * s.z + np.sqrt(share) * common[:, s.rec]
        dates.append(date)
        values.append(s.values(standard(z)))
    return score(strata, dates, values)


def main(path):
    samples = read(path)
    strata = defaultdict(list)
    for sample, names in samples.items():
        for name, places in names.items():
            if len(places) > 1 or (sample == FIRST and name in samples[SYSTEMATIC]):
                continue
            (sheet, date), clicks = next(iter(places.items()))
            found = trains(clicks)
            if found:
                strata[sample, sheet, date.year].append((date, found))
    strata = [Stratum(key, strata[key]) for key in sorted(strata, key=lambda k: (k[0] == FIRST, k))]

    print(f"{sum(len(s.z) for s in strata)} trains, {sum(s.n for s in strata)} recordings, "
          f"{len({d for s in strata for d in s.days})} dates")
    print("\nsample      sheet year  recordings dates trains  pairs: one date  two dates")
    one_date = both = 0
    for s in strata:
        one = int((s.date[s.i] == s.date[s.j]).sum())
        two = len(s.i) - one
        if one and two:
            both, one_date = both + 1, one_date + one
        print(f"{s.key[0].split()[0]:11} {s.key[1]:5} {s.key[2]} {s.n:11} {len(s.days):5} {len(s.z):6}"
              f" {one:16} {two:10}{'' if one and two else '   no vote'}")
    print(f"{both} strata have pairs of both kinds, with {one_date} pairs from one date")

    rng = np.random.default_rng(SEED)
    real, p = test(strata, rng)
    print(f"\nscore {real:+.4f}, one-sided p {p:.4f} ({DEALS} deals)")

    runs = [made_up(strata, r, rng) for r in SHARES]
    low = np.array([(x <= real + 1e-12).mean() for x in runs])
    high = np.array([(x >= real - 1e-12).mean() for x in runs])
    held = SHARES[(low >= 0.025) & (high >= 0.025)]
    best = SHARES[np.argmin([abs(np.median(x) - real) for x in runs])]
    if len(held):
        print(f"likeness {best:.2f}, 95% range {held[0]:.2f} to {held[-1]:.2f} "
              f"({RUNS} runs for each r, r in steps of 0.01)")
        if held[-1] == SHARES[-1]:
            print("the range reaches the end of the grid")
    else:
        print("no r from 0 to 0.80 fits the score")
    upper = held[-1] if len(held) else None
    verdict = "YES" if p <= 0.05 else "NO" if upper is not None and upper < 0.15 else "OPEN"
    print(f"verdict {verdict}")

    print()
    for sample in (SYSTEMATIC, FIRST):
        real, p = test([s for s in strata if s.key[0] == sample], rng)
        print(f"{sample} alone: score {real:+.4f}, one-sided p {p:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
