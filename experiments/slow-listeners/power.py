"""How large a silence could the test of plan.md see? Rule 1: do hunting whales stop clicking when another whale begins slow clicks?

    python3 -I power.py > power.txt        10 seconds on a laptop with 6 free cores, under a minute on one. Needs numpy and scipy

Purpose. plan.md says that a silence of one minute in 5% of the listeners is found in 71 of 100 trials, and in 10% of
them in every trial. Those trials start from the listeners of 2023 as they are, who already click 1.1 points less after
than before, they always keep the same listeners, and "found" there means only "interval below 0". Here the trials start
from no average change, draw whole weeks anew, and use the full rule "they react" of plan.md.

Written after the results of all years were known. It describes the test and is not a new test of the whales.
It reads only the bouts, listeners and recordings tables beside it. Every block has its own seed, so the number of
processes changes nothing."""
import csv
import sys
import zlib
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
SETS = {"2023": ["2023"], "test": ["2022", "2024"]}      # 2024 is April 2024 to April 2025
TITLE = {"2023": "2023", "test": "Test years (2022, 2024 to 2025)"}

# The rule, from plan.md
STEP = 5                      # s, one step of the listener tables
STEPS = 12                    # steps in the minute before, and in the minute after
EDGE = 60                     # s from both ends of the recording
QUIET = 90                    # s after the beginning of the bout before
CLICKS = 2                    # clicks in a step that count as clicking
MARGIN = 0.04                 # "they go on hunting": the whole interval inside this

# The trials
SHARES = (0, 0.05, 0.10, 0.15, 0.20)                     # listeners silenced for the minute after
TRIALS = 1000
WEEK_DRAWS = 2000             # draws of weeks for the interval of one trial
MOMENTS = 400                 # random moments kept for every beginning
BAND_DRAWS = 200              # draws for the band of random moments of one trial, as many as slow.py takes
STARTS = {"shift": "shift: the real change is taken off every listener",
          "swapweek": "swap by week: before and after change places in half of the weeks",
          "swapbegin": "swap by beginning: before and after change places at half of the beginnings",
          "random": "random moments: the minutes around a random moment, not around a bout"}
DESIGNS = ("real start, same listeners", "start at 0, same listeners", "real start, weeks drawn")

# The checks of the program
PROMISED = 20, 60             # of 1000 trials without silence, how many may say "they react": 2 to 6%, 5% is the aim
AT_ZERO = 0.005               # a start counts as zero if its average change is under half a point


# ------------------------------------------------------------------ from the tables to cases
def rows(year, table):
    with open(HERE / f"{year}-{table}.csv") as f:
        return list(csv.DictReader(f))


def week(recording):
    """Blocks of 7 days from 1 January 1970, as in slow.py"""
    return (datetime.strptime(recording.split(".")[1], "%Y%m%dT%H%M%SZ") - datetime(1970, 1, 1)).days // 7


def cases(years):
    """One case is one listener at one beginning: recording, seconds, beginning, clicking or not in every step.
    A listener that is silent in both minutes counts too."""
    out = []
    for y in years:
        seconds = {r["recording"]: float(r["seconds"]) for r in rows(y, "recordings")}
        begins, heard = {}, {}
        for r in rows(y, "bouts"):
            begins.setdefault(r["recording"], []).append(float(r["begin"]))
        for r in rows(y, "listeners"):
            if r["who"] == "listener":
                heard.setdefault(r["recording"], []).append(np.array([int(c, 36) >= CLICKS for c in r["clicks_in_5s"]]))
        for name in sorted(begins):
            last = -np.inf
            for t in sorted(begins[name]):
                if EDGE <= t <= seconds[name] - EDGE and t - last >= QUIET:
                    k = int(round(t / STEP))             # the step boundary nearest to the beginning
                    out += [(name, seconds[name], t, on) for on in heard.get(name, []) if STEPS <= k <= len(on) - STEPS]
                last = t
    return out


def load(name):
    """before, after: share of time clicking for every case. w: its week, 0, 1, 2 ... size: cases in every week.
    begin: its beginning, 0, 1, 2 ... before0, after0: the shares at random moments, one row for each of the 400 moments.
    chance: sum of the change at random moments, moment x week"""
    c = cases(SETS[name])
    w = np.unique([week(x[0]) for x in c], return_inverse=True)[1]
    begin = np.unique([f"{x[0]}/{x[2]}" for x in c], return_inverse=True)[1]
    rng, moment = np.random.default_rng(77), {}
    before, after = np.zeros(len(c)), np.zeros(len(c))
    before0, after0 = np.zeros((MOMENTS, len(c))), np.zeros((MOMENTS, len(c)))
    for i, (recording, seconds, t, on) in enumerate(c):
        if (recording, t) not in moment:                 # the listeners of one beginning share its random moments
            moment[recording, t] = np.rint(rng.uniform(EDGE, seconds - EDGE, MOMENTS) / STEP).astype(int)
        total = np.r_[0, np.cumsum(on)]
        minute = lambda k: (total[k + STEPS] - total[k]) / STEPS
        k = int(round(t / STEP))
        before[i], after[i] = minute(k - STEPS), minute(k)
        k = moment[recording, t]
        before0[:, i], after0[:, i] = minute(k - STEPS), minute(k)
    chance = np.array([np.bincount(w, d) for d in after0 - before0])
    return dict(before=before, after=after, w=w, begin=begin, size=np.bincount(w).astype(float), before0=before0, after0=after0, chance=chance)


# ------------------------------------------------------------------ the rule
def interval(change, size, rng, draws):
    """95% interval of the average change, whole weeks drawn. change: its sum in every week"""
    k = rng.integers(0, len(change), (draws, len(change)))
    return np.percentile(change[k].sum(1) / size[k].sum(1), [2.5, 97.5])


def goes_on(c):
    return c[0] > -MARGIN and c[1] < MARGIN


def reacts(s, c, band):
    """Both halves of the rule: the interval leaves out 0, and the change lies outside 95% of random moments"""
    return (c[0] > 0 or c[1] < 0) and not band[0] <= s <= band[1]


# ------------------------------------------------------------------ the real scores
def real(d):
    a, b, w, size = d["before"], d["after"], d["w"], d["size"]
    s = (b - a).mean()
    c = interval(np.bincount(w, b - a), size, np.random.default_rng(5), 20000)
    null = d["chance"].sum(1) / len(a)
    band = np.percentile(null, [2.5, 97.5])
    k = np.random.default_rng(6).integers(0, len(size), (20000, len(size)))
    net = 1 - np.bincount(w, b)[k].sum(1) / np.bincount(w, a)[k].sum(1)
    return dict(cases=len(a), weeks=len(size), before=a.mean(), after=b.mean(), change=s, interval=c, moments=null.mean(), band=band,
                goes_on=goes_on(c), reacts=reacts(s, c, band), to_lose=(b > 0).mean(),
                net=1 - b.mean() / a.mean(), net_interval=np.percentile(net, [2.5, 97.5]), net_one_sided=np.percentile(net, 95))


# ------------------------------------------------------------------ trials
def published(d):
    """The trials of `slow.py plant`, seed by seed: 100 trials, and the same 400 draws of weeks in all of them"""
    out = []
    for p in SHARES[1:]:
        r = []
        for seed in range(100):
            silent = np.random.default_rng(seed).random(len(d["after"])) < p
            c = interval(np.bincount(d["w"], d["after"] * ~silent - d["before"]), d["size"], np.random.default_rng(0), 400)
            r.append((c[1] < 0, goes_on(c)))
        out.append((p, *np.sum(r, 0)))
    return out


def designs(name, d):
    """The published design with 1000 trials and new draws of weeks in each, then with its two choices changed one by one:
    a start at 0, and weeks drawn anew instead of the same listeners. One stream of random numbers runs through all."""
    a, b, w, size = d["before"], d["after"], d["w"], d["size"]
    n, rng, out = len(size), np.random.default_rng(zlib.crc32((name + "base").encode())), []
    for p in SHARES:
        for design in DESIGNS:
            add = -(b - a).mean() if design.startswith("start at 0") else 0
            r = []
            for _ in range(TRIALS):
                silent = rng.random(len(b)) < p
                N, M = np.bincount(w, b * ~silent - a + add), size
                if design.endswith("weeks drawn"):
                    j = rng.integers(0, n, n)
                    N, M = N[j], M[j]
                c = interval(N, M, rng, 400)
                r.append((N.sum() / M.sum(), c[1] < 0, goes_on(c)))
            out.append((design, p, np.array(r, float)))
    return out


def trials(name, start, d):
    """Weeks drawn anew from a start without an average change, a share of the listeners silenced, the full rule applied.
    The silence is not planted into the random moments that the change is compared with."""
    a, b, w, begin, size, chance = d["before"], d["after"], d["w"], d["begin"], d["size"], d["chance"]
    n, rng, out = len(size), np.random.default_rng(zlib.crc32((name + start).encode())), []
    members = [np.flatnonzero(w == v) for v in range(n)]
    off = (b - a).mean()
    for p in SHARES:
        r = []
        for _ in range(TRIALS):
            j = rng.integers(0, n, n)
            M, N = size[j], np.zeros(n)
            for q, v in enumerate(j):                    # a week drawn twice gets its own start and silent listeners each time
                i = members[v]
                x, y, add = a[i], b[i], 0.0
                if start == "shift":
                    add = -off
                elif start == "swapweek":
                    if rng.random() < 0.5:
                        x, y = y, x
                elif start == "swapbegin":               # the listeners of one beginning are swapped together
                    swap = (rng.random(begin.max() + 1) < 0.5)[begin[i]]
                    x, y = np.where(swap, y, x), np.where(swap, x, y)
                elif start == "random":
                    h = rng.integers(MOMENTS)
                    x, y = d["before0"][h, i], d["after0"][h, i]
                silent = rng.random(len(i)) < p          # also falls on listeners with no clicks to lose, as in slow.py
                N[q] = (y * ~silent - x + add).sum()
            s, c = N.sum() / M.sum(), interval(N, M, rng, WEEK_DRAWS)
            band = np.percentile(chance[rng.integers(0, MOMENTS, (BAND_DRAWS, n)), j].sum(1) / M.sum(), [2.5, 97.5])
            react, go = reacts(s, c, band), goes_on(c)
            r.append((s, react, c[1] < 0, go, react and go))
        out.append((p, np.array(r, float)))
    return out


def block(job):
    """One piece of work for one process"""
    name, what = job
    d = load(name)
    if what == "real":
        return real(d), published(d), designs(name, d)
    return trials(name, what, d)


# ------------------------------------------------------------------ print
def share(hits):
    """Share of the trials in %, with the exact (Clopper-Pearson) 95% interval"""
    k, n = int(hits.sum()), len(hits)
    low = beta.ppf(0.025, k, n - k + 1) if k else 0
    high = beta.ppf(0.975, k + 1, n - k) if k < n else 1
    return f"{100 * k / n:5.1f} ({100 * low:.1f}-{100 * high:.1f})".ljust(20)


def show_real(name, r):
    c, m, q = r["interval"], r["band"], r["net_interval"]
    print(f"\n{TITLE[name]}: {r['cases']} listeners, {r['weeks']} weeks")
    print(f"  clicking before {r['before']:.4f} of the time, after {r['after']:.4f}, change {r['change']:+.4f}, 95% [{c[0]:+.4f}, {c[1]:+.4f}]")
    print(f"  random moments {r['moments']:+.4f}, 95% of them [{m[0]:+.4f}, {m[1]:+.4f}]")
    print(f"  -> they react: {'yes' if r['reacts'] else 'no'}. They go on hunting: {'yes' if r['goes_on'] else 'no'}")
    print(f"  listeners with clicks to lose in the minute after: {r['to_lose']:.1%}. The others cannot show a silence")
    print(f"  net share of the clicking time lost, 1 - after/before: {r['net']:.1%}, 95% [{q[0]:.1%}, {q[1]:.1%}]")
    print(f"  -> a net loss above {q[1]:.1%} is excluded (above {r['net_one_sided']:.1%} one-sided; lower end of the change over the average before: {-c[0] / r['before']:.1%})")
    print("     net: stopping minus starting, in clicking time. It is not a count of whales")


def show_published(name, r, pub, des):
    print(f"\n{TITLE[name]}: the trials start at {100 * r['change']:+.1f} points before anyone is silenced")
    print("  as in slow.py, 100 trials: " + ", ".join(f"{p:.0%} silent {k} below 0 and {g} go on" for p, k, g in pub))
    print(f"  {'1000 trials':28s} {'silent':7s} {'mean':8s} {'sd':7s} {'interval below 0, %':20s} they go on hunting, %")
    for design in DESIGNS:
        for g, p, t in des:
            if g == design:
                print(f"  {design:28s} {p:5.0%}   {t[:, 0].mean():+.4f}  {t[:, 0].std():.4f}  {share(t[:, 1])} {share(t[:, 2])}".rstrip())


def show_trials(name, start, table):
    print(f"\n{TITLE[name]}, {STARTS[start]}")
    print(f"  {'silent':7s} {'mean':8s} {'sd':7s} {'they react, %':20s} {'interval below 0, %':20s} {'they go on hunting, %':21s} both react and go on, %")
    for p, t in table:
        print(f"  {p:5.0%}   {t[:, 0].mean():+.4f}  {t[:, 0].std():.4f}  {share(t[:, 1])} {share(t[:, 2])} {share(t[:, 3])}  {share(t[:, 4])}".rstrip())


def at_zero(t):
    return abs(t[:, 0].mean()) < AT_ZERO


def check(first, power):
    """True if the program does what it should. The real start is the counterexample that must be caught"""
    good = []

    def line(ok, text):
        good.append(ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {text}")

    for (name, start), table in power.items():
        t = table[0][1]
        k = int(t[:, 1].sum())
        line(PROMISED[0] <= k <= PROMISED[1], f"{name}, {start}: nobody silenced, they react in {k / len(t):.1%} of the trials, promised 2 to 6%")
        line(at_zero(t), f"{name}, {start}: starts at {t[:, 0].mean():+.4f}, zero means within {AT_ZERO}")
    for name, (_, _, des) in first.items():
        t = next(t for design, p, t in des if design == DESIGNS[2] and p == 0)
        line(not at_zero(t), f"{name}, real start: starts at {t[:, 0].mean():+.4f}, must be seen as not zero. Interval below 0 in {t[:, 1].mean():.1%} with nobody silenced")
    return all(good)


if __name__ == "__main__":
    jobs = [(name, what) for what in ("real", *STARTS) for name in SETS]
    with Pool(6) as pool:
        done = dict(zip(jobs, pool.map(block, jobs, chunksize=1)))
    first = {name: done[name, "real"] for name in SETS}
    power = {(name, start): done[name, start] for name in SETS for start in STARTS}
    print("1. THE REAL SCORES")
    for name in SETS:
        show_real(name, first[name][0])
    print("\n\n2. THE PUBLISHED TRIALS: their start and design. \"Found\" there was: interval below 0")
    for name in SETS:
        show_published(name, *first[name])
    print("\n\n3. WHAT THE RULE CAN SEE: 1000 trials a row, weeks drawn, start without an average change, 95% intervals in brackets")
    for (name, start), table in power.items():
        show_trials(name, start, table)
    print("\n\n4. CHECKS OF THE PROGRAM")
    if not check(first, power):
        sys.exit("a check failed")
