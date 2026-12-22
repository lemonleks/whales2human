"""Usage: python3 -I experiments/beat_clock.py DATA_DIR [--gate | --test] [--procs N]

Who adjusts: does the wearer wait after a companion's coda, or does the companion keep time with the wearer? Implements
beat-clock-plan.md on the 2014-2016 recordings of T-1232 and T-1315, with their code unchanged. DATA_DIR is the one of
miscredit.py. Nothing is written.

A companion that keeps time can only go by the wearer's beat. Compared at equal phase of that beat, its codas say
nothing more about when the wearer starts. If the wearer waits, the silence stays. --gate prints simulated recordings and
how well they tell the two apart, and nothing new about the real ones. No flag prints the gate and then scores them.
--test runs the self-tests.
"""

import argparse
import copy
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hidden_beat as hb
import miscredit as mc

NAME, HEARD, PATIENCE, AFTER = "S19A", 3, 2.0, (1.0, 3.0)
MADE = (1, 0.8, 0.6, 0.4, 0.2, 0)  # part of the codas just before the wearer's expected start that a companion makes
COMPANIONS = ("by the beat, lost", "by the beat, later", "patient, lost", "patient, later")
WORLDS, ERRORS = 200, 200  # simulated recordings per cell; per line of the error rates
READINGS = {  # (a companion that keeps time fits, a wearer that waits fits)
    (True, True): "not separable",
    (True, False): "only a companion that keeps time fits",
    (False, True): "only a wearer that waits fits",
    (False, False): "neither fits",
}
SECONDS, BEATS, JOINING = range(3)  # columns of a world: log ratio after near codas by either clock, joining


def around(start, bout, steps):
    """For every coda of the wearer, the intervals at these steps from the one that follows it, within its bout."""
    n, out = len(start), np.full((len(start), len(steps)), np.nan)
    gap = np.append(np.where(bout[1:] == bout[:-1], np.diff(start), np.nan), np.nan)
    for c, k in enumerate(steps):
        i = np.arange(max(0, -k), min(n, n - k))
        out[i, c] = np.where(bout[i] == bout[i + k], gap[i + k], np.nan)
    return out


def middle(some, least):
    known, out = (~np.isnan(some)).sum(1) >= least, np.full(len(some), np.nan)
    out[known] = np.nanmedian(some[known], 1)
    return out


def beat(tag):
    """The wearer's usual interval at each of its codas: hidden_beat.usual, and also for the last coda of a bout."""
    return middle(around(tag.start, tag.bout, [k for k in range(-hb.AROUND, hb.AROUND + 1) if k]), hb.LEAST)


def at_risk(tag):
    """miscredit.Tag.at_risk with the clock in beats: every start of the wearer with all its silences that were still
    running at the same part of their own beat. Silences without a known beat are left out."""
    e, last, event = tag.silences().T
    place = {x: i for i, x in enumerate(tag.end)}
    i = np.array([place[x] for x in e], int)
    if not len(i):
        return np.empty((0, 7))
    s, u = tag.start[i], beat(tag)[i]
    known = ~np.isnan(u)
    e, last, event, s, u = e[known], last[known], event[known] == 1, s[known], u[known]
    first, stop = (e - s) / u, (e + last - s) / u
    begun, ends = np.sort(tag.others[:, 0]), np.sort(tag.others[:, 1])
    near, far = (np.sort(tag.others[k, 1]) for k in (~tag.far, tag.far))
    mine = np.sort(tag.end[~tag.bad & ~np.isnan(tag.end)])
    count = lambda x, t, a, b: np.searchsorted(x, t - b, "right") - np.searchsorted(x, t - a, "right")
    rows = []
    for n, k in enumerate(np.flatnonzero(event)):
        j = np.flatnonzero((stop >= stop[k]) & (first < stop[k]))
        t = np.where(j == k, e[j] + last[j], s[j] + stop[k] * u[j])
        rows.append(
            np.column_stack(
                (
                    np.full(len(j), n),
                    j == k,
                    count(near, t, mc.CUE, 0) > 0,
                    count(far, t, mc.CUE, 0) > 0,
                    count(begun, t, mc.ON, 0) > 0,
                    np.log1p(count(ends, t, mc.HORIZON, mc.CUE)),
                    np.log1p(count(mine, t, mc.HORIZON, 0)),
                )
            )
        )
    return np.concatenate(rows) if rows else np.empty((0, 7))


def measure(tags):
    """Log ratio of the wearer's starts after near codas, compared at equal phase of its beat."""
    rows, last = [], 0
    for r in map(at_risk, tags):
        if len(r):
            r[:, 0] += last
            last = r[-1, 0] + 1
            rows.append(r)
    r = np.concatenate(rows).astype(float)
    return mc.fit(r[:, 2:], r[:, 0], r[:, 1] == 1)[0]


def statistics(tags):
    ratios = mc.measure(tags)
    return ratios[mc.CLOSE], measure(tags), ratios[mc.JOINING]


def keep_time(tag, rng, made, patient, later, error=None):
    """A near companion that keeps time with the wearer. It expects the wearer's next coda one beat after the last one,
    the beat being the median of up to three intervals it has heard in this bout. Of its codas that would end within
    2 s before that moment it makes only this part. If patient, it also holds back after that moment, until the wearer
    has called, for at most PATIENCE. The others are lost, or end 1 to 3 s after the wearer's next start.
    With an error, it goes by the wearer's true next start instead, known to within this many seconds."""
    t, s, b = copy.copy(tag), tag.start, tag.bout
    if len(s) < 2 or not len(t.others):
        return t
    o, y = t.others.copy(), t.others[:, 1]
    i = np.searchsorted(s, y, "right") - 1
    following = np.append(np.where(b[1:] == b[:-1], s[1:], np.nan), np.nan)[i]  # nan for i = -1
    due = np.where(i >= 0, (s + middle(around(s, b, range(-HEARD, 0)), 1))[i], np.nan)
    if error is not None:
        due = following + rng.normal(0, error, len(o))
    held = ~t.far & (y > due - mc.CUE) & (y <= due + PATIENCE * patient) & (rng.random(len(o)) >= made)
    if later:
        move = held & ~np.isnan(following)
        o[move] += (following + rng.uniform(*AFTER, len(o)) - y)[move, None]
        held &= ~move
    t.others, t.far, t.their_bout = o[~held], t.far[~held], t.their_bout[~held]
    return t


def mislabel(tag, rng, share):
    """This share of the codas labelled another whale are the wearer's own: each takes the place of a near one."""
    t, near = copy.copy(tag), np.flatnonzero(~tag.far)
    can = np.flatnonzero(~np.isnan(t.end))
    m = min(round(share * len(t.others)), len(can) // 2, len(near))
    if not m:
        return t
    wrong, gone = rng.choice(can, m, replace=False), rng.choice(near, m, replace=False)
    t.others = t.others.copy()
    t.others[gone] = np.column_stack((t.start[wrong], t.end[wrong]))
    own = np.ones(len(t.start), bool)
    own[wrong] = False
    t.start, t.end, t.bout, t.bad = t.start[own], t.end[own], t.bout[own], t.bad[own]
    return t


_JOB = {}


def one(job):
    kind, made, joins, wrong, number = job
    rng = np.random.default_rng((mc.SEED, 17, number, *(round(1000 * x) for x in (made, joins, wrong)), *kind.encode()))
    tags = mc.world(_JOB[NAME], rng, joins=joins)[0]
    if kind == "foresight":
        tags = [keep_time(t, rng, 0, False, False, error=made) for t in tags]
    elif kind in COMPANIONS:
        tags = [keep_time(t, rng, made, kind.startswith("patient"), kind.endswith("later")) for t in tags]
    else:
        tags = [hb.hold(t, rng, made, kind == "returns") for t in tags]
    return statistics([mislabel(t, rng, wrong) for t in tags])


def simulate(cells, procs):
    """{(kind, part made, joins, share of wrong labels): one row of statistics per simulated recording}"""
    jobs = [(*k, i) for k, n in cells.items() for i in range(n)]
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        got = iter(pool.map(one, jobs, chunksize=10))
    return {k: np.array([next(got) for _ in range(n)]) for k, n in cells.items()}


def worlds(cohorts, procs, each=WORLDS):
    _JOB.update(cohorts)
    size = {(kind, x, j, 0): each // 2 for kind in COMPANIONS for x in MADE for j in mc.JOINS}
    size |= {(kind, x, j, 0): each for kind in mc.ANSWERS for x in hb.KEPT for j in mc.JOINS}
    return simulate(size, procs)


def alike(made, kinds, seen):
    """Of the simulated recordings under one explanation, the one in forty most like these in the silence by the clock
    in seconds and in joining."""
    pool, match = np.concatenate([w for k, w in made.items() if k[0] in kinds]), [SECONDS, JOINING]
    off = (((pool[:, match] - np.asarray(seen)[match]) / pool[:, match].std(0)) ** 2).sum(1)
    n = len(pool) // mc.MATCHED
    return pool[np.argpartition(off, n)[:n]]


def verdict(made, seen):
    """p of a companion that keeps time: how often is the silence at equal phase as deep? p of a wearer that waits: how
    often is it as shallow?"""
    a, b = alike(made, COMPANIONS, seen), alike(made, mc.ANSWERS, seen)
    return (1 + (a[:, BEATS] <= seen[BEATS]).sum()) / (1 + len(a)), (1 + (b[:, BEATS] >= seen[BEATS]).sum()) / (
        1 + len(b)
    )


def reading(p):
    return READINGS[bool(p[0] > 0.05), bool(p[1] > 0.05)]


def shown(x):
    return "{:.2f} ({:.2f}-{:.2f})".format(*np.exp(np.percentile(x, (50, 5, 95))))


def gate(cohorts, procs, each=WORLDS, errors=ERRORS):
    tags = cohorts[NAME]
    rows = [at_risk(t) for t in tags]
    known = [mc.measure(tags)[k] for k in (mc.CLOSE, mc.JOINING)]
    print(
        f"== {NAME}, known before: starts after near codas {np.exp(known[0]):.2f}, joining {np.exp(known[1]):.2f}. New: {sum(int(r[:, 1].sum()) for r in rows)} starts have a known beat, compared with {np.mean(np.concatenate([np.unique(r[:, 0], return_counts=True)[1] for r in rows if len(r)])):.0f} silences each at equal phase"
    )
    made = worlds(cohorts, procs, each)
    print(
        "== Simulated recordings with 30% joins, median (5-95%): starts after near codas by the clock in seconds; in beats"
    )
    for (kind, x, j, _), w in made.items():
        if j == 0.3:
            who = "the companion makes" if kind in COMPANIONS else "the wearer makes"
            print(f"  {who} {x:.2f} ({kind}): {shown(w[:, SECONDS])}; {shown(w[:, BEATS])}")
    deep = np.exp(min(np.median(w[:, SECONDS]) for k, w in made.items() if k[0] in COMPANIONS))
    for (_, x, _, _), w in simulate({("foresight", x, 0.3, 0): each for x in (0.25, 0.5, 1, 2)}, procs).items():
        print(
            f"  the companion makes 0.00 and knows the true next start to within {x} s: {shown(w[:, SECONDS])}; {shown(w[:, BEATS])}"
        )
    print(f"  deepest median silence of a companion that keeps time, at any joining: {deep:.2f}")
    print(f"== How often each reading comes out, by what is true in the recordings: {'; '.join(READINGS.values())}")
    truth = [(kind, x, 0) for kind in COMPANIONS for x in (0.4, 0)] + [("patient, lost", 0, 0.04)]
    truth += [(kind, x, 0) for kind in mc.ANSWERS for x in (0.65, 0.5)]
    more = simulate({(kind, x, j, wrong): errors for kind, x, wrong in truth for j in (0.21,)}, procs)
    for (kind, x, _, wrong), w in more.items():
        got = [reading(verdict(made, r)) for r in w]
        who = "the companion makes" if kind in COMPANIONS else "the wearer makes"
        extra = f", and {100 * wrong:.0f}% wrong labels" if wrong else ""
        print(
            f"  {who} {x:.2f} ({kind}){extra}: "
            + "; ".join(f"{got.count(r) / len(got):.2f}" for r in READINGS.values())
        )
    return made


def score(cohorts, made):
    seen = statistics(cohorts[NAME])
    print(
        f"== {NAME}, real: starts after near codas {np.exp(seen[SECONDS]):.2f} by the clock in seconds, {np.exp(seen[BEATS]):.2f} at equal phase of the beat"
    )
    for words, kinds in (("a companion that keeps time", COMPANIONS), ("a wearer that waits", mc.ANSWERS)):
        w = alike(made, kinds, seen)
        print(
            f"  {words}, the most similar recordings: {shown(w[:, SECONDS])} in seconds, {shown(w[:, BEATS])} in beats"
        )
    p = verdict(made, seen)
    print(f"  p of a companion that keeps time {p[0]:.4f}, p of a wearer that waits {p[1]:.4f}")
    print(f"  READING: {reading(p)}")


def self_test():
    rng = np.random.default_rng(1)
    t = mc.toy(rng, 400, 1)[0]
    t.start = np.cumsum(rng.uniform(4.5, 5.5, 400))
    t.end = t.start + 1
    t.bout, t.close = np.zeros(400, int), np.array([t.start[-1] + 1.0])
    x = beat(t)
    assert np.allclose(x[3:-3], hb.usual(t.start, t.bout)[3:-2]) and not np.isnan(x[-1])
    s = np.sort(rng.uniform(0, t.start[-1], 600))
    t.others, t.far, t.their_bout = np.column_stack((s, s + 0.5)), np.zeros(600, bool), np.zeros(600, int)
    quiet = keep_time(t, rng, 0, False, False)
    due = quiet.start + middle(around(quiet.start, quiet.bout, range(-HEARD, 0)), 1)
    y = quiet.others[:, 1]
    i = np.searchsorted(quiet.start, y, "right") - 1
    ahead = due[i[i >= 0]] - y[i >= 0]
    assert 200 < len(y) < 500 and not ((ahead >= 0) & (ahead < mc.CUE)).any()
    moved = keep_time(t, rng, 0, True, True)
    assert len(moved.others) > 590 and len(mislabel(t, rng, 0.1).start) == 340
    held = hb.hold(t, rng, 0.0, True)
    assert measure([held]) < np.log(0.4) and abs(measure([t])) < 0.4
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.test:
        return self_test()
    cohorts = mc.load(args.data)
    made = gate(cohorts, args.procs)
    if not args.gate:
        score(cohorts, made)


if __name__ == "__main__":
    main()
