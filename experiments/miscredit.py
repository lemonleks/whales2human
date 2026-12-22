"""Usage: python3 -I experiments/miscredit.py DATA_DIR [--gate | --test] [--near MS] [--procs N]

Do codas credited to the wrong whale explain the silence after another whale's coda? Implements miscredit-plan.md on the
tag recordings of #929: S19A (2014-2016) and S04 (2018). DATA_DIR is the one of catch_up.py, which loads them with the
unchanged code of #465 and #738. Needs numpy and xlrd. Nothing is written.

--gate checks the two published hazard ratios and makes worlds in which no whale responds and a share of the wearer's
codas is credited to another whale. It computes nothing new about the real recordings. No flag prints the gate and then
compares the real recordings with those worlds. --near changes the 0.10 ms. --test runs the self-tests.
"""

import argparse
import copy
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

HORIZON, CUE, RIDGE = 60.0, 2.0, 1.0  # s, s: T-465's follow-up and cue; its ridge penalty
ON = 1.0  # s: how recently another coda must have begun for joining (#737)
MOVE = (3.0, 10.0)  # s by which the other voices of a bout are moved, either way (#1132's bout-preserving shift)
BACK = (2.0, 4.0)  # s after the end at which withheld codas come, in the worlds where they return (#929)
SHARES = (0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.125, 0.15, 0.2, 0.25, 0.3)  # of the codas labelled "another whale"
JOINS = (0, 0.15, 0.3, 0.45)  # share of the wearer's codas before which another whale's coda is made to begin
KEPT = (1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4)  # part of the starts within CUE that a whale that holds back still makes
NOISY = {"25% look far": 0.25, "50% look far": 0.5, "75% look far": 0.75}  # wrong labels with a strange pulse interval
WORLDS, SOME, SEED, NEAR = 400, 100, 20261222, 0.10  # worlds per cell; in cells of side questions; ms, #71's rule
MATCHED = 40  # one in so many worlds of an explanation is compared with the real recordings: the most similar ones
PUBLISHED = {"S19A": 0.776, "S04": 0.676}  # hazard ratios of #929's cohorts, #465's model
NAMES = ("all", "near", "far", "joining")
ALL, CLOSE, FAR, JOINING, SHARE = range(5)  # columns of a world
ANSWERS = ("lost", "returns")  # a whale that holds back after every coda: what becomes of the withheld codas
READINGS = {  # (wrong labels fit, holding back after every coda alike fits)
    (True, True): "not separable",
    (True, False): "only wrong labels fit",
    (False, True): "only holding back fits",
    (False, False): "neither fits",
}


class Tag:
    """One tag in seconds: the wearer's codas, the codas labelled another whale, and what cuts the follow-up. A coda is
    far if its pulse interval is known and differs from the wearer's by more than NEAR."""

    def __init__(self, unit, rows, clusters, blocks, flagged, far):
        zero = min(r["start"] for r in rows)
        at = lambda x: float(x - zero) / unit
        place = {r["line"]: k for k, (_, _, some) in enumerate(clusters) for r in some}
        wear = sorted((r for r in rows if r["focal"] == 1), key=lambda r: (r["start"], r["line"]))
        others = [r for r in rows if r["focal"] == 0 and r["complete"]]
        self.close = np.array([at(b) for _, b, _ in clusters])
        self.start = np.array([at(r["start"]) for r in wear])
        self.end = np.array([at(r["end"]) if r["complete"] else np.nan for r in wear])
        self.bout = np.array([place[r["line"]] for r in wear], int)
        self.bad = np.array([r["line"] in flagged for r in wear], bool)
        self.own_far = np.array([far.get(r["line"], False) for r in wear], bool)
        self.others = np.array([(at(r["start"]), at(r["end"])) for r in others]).reshape(-1, 2)
        self.their_bout = np.array([place[r["line"]] for r in others], int)
        self.far = np.array([far.get(r["line"], False) for r in others], bool)
        self.blocks = [(at(a), at(b)) for a, b in blocks]
        self.flags = [
            (at(r["start"]), at(r["end"] if r["complete"] else r["last"])) for r in rows if r["line"] in flagged
        ]

    def silences(self):
        """T-465's intervals, with its later rule for flagged rows: end of a wearer coda, length, and whether it ends in
        the wearer's next start."""
        out, last = [], len(self.start) - 1
        for i, e in enumerate(self.end):
            if np.isnan(e) or self.bad[i]:
                continue
            stop, event = min(e + HORIZON, self.close[self.bout[i]]), False
            if i < last and self.start[i + 1] > e and self.bout[i + 1] == self.bout[i] and self.start[i + 1] <= stop:
                stop, event = self.start[i + 1], True
            if any(a <= e < b for a, b in self.blocks) or any(a <= e and b >= e - HORIZON for a, b in self.flags):
                continue
            for a, _ in self.blocks:
                if e < a < stop:
                    stop, event = a, False
            for a, _ in self.flags:
                if e < a <= stop:
                    stop, event = a, False
            if (i == last or self.start[i + 1] > e) and stop > e:
                out.append((e, stop - e, event))
        return np.array(out, float).reshape(-1, 3)

    def at_risk(self):
        """Every start of the wearer with all silences of the tag that lasted as long. Columns: number of the start,
        whether this row is it, whether a coda of another whale ended within CUE (any, near, far), whether one began
        within ON, and T-465's covariates for recent calling of the others and of the wearer."""
        e, last, event = self.silences().T
        o = np.argsort(-last, kind="stable")
        e, last, event = e[o], last[o], event[o] == 1
        n = np.searchsorted(-last, -last[event], "right")
        if not len(n):
            return np.empty((0, 8))
        j = np.concatenate([np.arange(k) for k in n])
        t = e[j] + np.repeat(last[event], n)
        begun, ends = np.sort(self.others[:, 0]), np.sort(self.others[:, 1])
        mine = np.sort(self.end[~self.bad & ~np.isnan(self.end)])
        count = lambda x, a, b: np.searchsorted(x, t - b, "right") - np.searchsorted(x, t - a, "right")
        some = [ends, *(np.sort(self.others[k, 1]) for k in (~self.far, self.far))]
        return np.column_stack(
            (
                np.repeat(np.arange(len(n)), n),
                j == np.repeat(np.flatnonzero(event), n),
                *(count(x, CUE, 0) > 0 for x in some),
                count(begun, ON, 0) > 0,
                np.log1p(count(ends, HORIZON, CUE)),
                np.log1p(count(mine, HORIZON, 0)),
            )
        )


def fit(X, who, start):
    """T-465's Cox fit with its ridge penalty; one stratum per start."""
    first = np.flatnonzero(np.append(True, np.diff(who) > 0))
    size = np.diff(np.append(first, len(who)))
    beta, seen = np.zeros(X.shape[1]), X[start].sum(0)
    for _ in range(100):
        eta = X @ beta
        w = np.exp(eta - np.repeat(np.maximum.reduceat(eta, first), size))
        p = w / np.repeat(np.add.reduceat(w, first), size)
        m = np.add.reduceat(p[:, None] * X, first)
        step = np.linalg.solve(
            (X * p[:, None]).T @ X - m.T @ m + RIDGE * np.eye(len(beta)), seen - m.sum(0) - RIDGE * beta
        )
        beta = beta + step
        if np.abs(step).max() < 1e-10:
            return beta
    raise RuntimeError("no convergence")


def measure(tags):
    """Log hazard ratios of the wearer's next start: T-465's silence after any coda, then in one model the silence after
    near and after far codas, and joining."""
    rows, last = [], 0
    for tag in tags:
        r = tag.at_risk()
        if len(r):
            r[:, 0] += last
            last = r[-1, 0] + 1
            rows.append(r)
    r = np.concatenate(rows).astype(float)
    who, start = r[:, 0], r[:, 1] == 1
    return np.append(fit(r[:, [2, 6, 7]], who, start)[0], fit(r[:, 3:], who, start)[:3])


def world(tags, rng, share=0.0, joins=0.0, run=1, strange=None, kept=1.0, back=False):
    """The other voices of every bout are moved by a few seconds, so nobody responds. joins is the share of the wearer's
    codas before which, by less than ON, the nearest coda of another whale is made to begin. kept < 1 plants a response:
    the wearer makes only this part of its starts within CUE of an end; the others are lost or come back after BACK.
    share is the part of the labels "another whale" that are really the wearer's. Such a coda takes the place of a label
    that is near or far like itself, so both numbers stay. run > 1 mislabels whole runs. strange is the share of the
    wrong labels whose pulse interval looks far, instead of the wearer's own share. Returns tags and realized share."""
    out, wrong = [], 0
    for t in tags:
        t = copy.copy(t)
        o, own = t.others.copy(), np.ones(len(t.start), bool)
        if len(o):
            o += (rng.uniform(*MOVE, len(t.close)) * rng.choice((-1, 1), len(t.close)))[t.their_bout][:, None]
        for i in np.flatnonzero(rng.random(len(own)) < joins):
            k = np.flatnonzero(t.their_bout == t.bout[i])
            if len(k):
                k = k[np.abs(o[k, 0] - t.start[i]).argmin()]
                o[k] += t.start[i] - rng.uniform(0, ON) - o[k, 0]
        if kept < 1 and len(o):
            ends = np.append(-np.inf, np.sort(o[:, 1]))
            last = ends[np.searchsorted(ends, t.start, "right") - 1]
            own = (t.start - last >= CUE) | (rng.random(len(own)) < kept)
            if back:
                new, long = last + rng.uniform(*BACK, len(own)), t.end - t.start
                move = ~own & (new + long < np.append(t.start[1:], np.inf))  # it must end before the next one begins
                t.start, t.end = np.where(move, new, t.start), np.where(move, new + long, t.end)
                own |= move
        far = t.far
        can = np.flatnonzero(own & ~np.isnan(t.end))
        m = min(round(share * len(o)), len(can) // 2)
        if m:
            first = rng.permutation(len(can))[: -(-m // run)] if run > 1 else rng.choice(len(can), m, replace=False)
            pick = rng.permutation(can[np.unique((first[:, None] + np.arange(run)) % len(can))])[:m]
            looks = t.own_far[pick] if strange is None else rng.random(len(pick)) < strange
            stay, used = np.ones(len(o), bool), []
            for kind in (False, True):
                a, b = pick[looks == kind], rng.permutation(np.flatnonzero(far == kind))
                stay[b[: len(a)]] = False
                used.append(a[: len(b)])
            o = np.concatenate((o[stay], *(np.column_stack((t.start[a], t.end[a])) for a in used)))
            far = np.concatenate((far[stay], np.zeros(len(used[0]), bool), np.ones(len(used[1]), bool)))
            own[np.concatenate(used)] = False
            wrong += len(used[0]) + len(used[1])
        t.others, t.far = o, far
        t.start, t.end, t.bout, t.bad = t.start[own], t.end[own], t.bout[own], t.bad[own]
        out.append(t)
    return out, wrong / max(sum(len(t.others) for t in out), 1)


_JOB = {}


def one(job):
    name, kind, level, joins, number = job
    rng = np.random.default_rng((SEED, number, round(1000 * level), round(100 * joins), *kind.encode(), *name.encode()))
    how = {"kept": level, "back": kind == "returns"} if kind in ANSWERS else {"share": level}
    tags, got = world(_JOB[name], rng, joins=joins, run=3 if kind == "runs" else 1, strange=NOISY.get(kind), **how)
    return np.append(measure(tags), got)


def worlds(cohorts, procs):
    """{(cohort, kind, level, joins): log hazard ratios and the realized share of wrong labels, one row per world}"""
    _JOB.update(cohorts)
    size = {(name, "mistakes", s, j): WORLDS for name in cohorts for s in SHARES for j in JOINS}
    size |= {(name, kind, k, j): WORLDS // 2 for name in cohorts for kind in ANSWERS for k in KEPT for j in JOINS}
    size |= {(name, kind, s, j): SOME for name in cohorts for kind in NOISY for s in SHARES for j in JOINS}
    size |= {(name, "runs", s, 0): WORLDS for name in cohorts for s in SHARES}
    jobs = [(*k, i) for k, n in size.items() for i in range(n)]
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        got = iter(pool.map(one, jobs, chunksize=20))
    return {k: np.array([next(got) for _ in range(n)]) for k, n in size.items()}


def odds(made, name, kinds, seen, column):
    """The silence after near (or far) codas under one explanation. Of its worlds, take those most similar to these
    recordings after the other kind of codas and in joining. How often is their silence as deep as this one?"""
    pool = np.concatenate([w for k, w in made.items() if k[0] == name and k[1] in kinds])
    match = [CLOSE + FAR - column, JOINING]
    off = (((pool[:, match] - seen[match]) / made[name, "mistakes", 0, 0][:, match].std(0)) ** 2).sum(1)
    n = len(pool) // MATCHED
    return (1 + (pool[np.argpartition(off, n)[:n], column] <= seen[column]).sum()) / (1 + n)


def verdict(made, name, seen):
    """p of wrong labels, from the silence after far codas, and p of holding back after every coda alike, from the
    silence after near codas."""
    return odds(made, name, ("mistakes",), seen, FAR), odds(made, name, ANSWERS, seen, CLOSE)


def reading(p):
    return READINGS[bool(p[0] > 0.05), bool(p[1] > 0.05)]


def together(some):
    """Fisher's combination of the p-values of both sets, for either explanation."""
    return [q * (1 - np.log(q)) for q in np.prod(some, 0)]


def needed(made, name, kind, joins):
    """Realized shares at which half, and a twentieth, of the worlds reach the published hazard ratio (interpolated)."""
    part, share = reach(made, name, kind, joins)
    return [float(np.interp(q, part, share)) if part[-1] >= q else np.inf for q in (0.5, 0.05)]


def reach(made, name, kind, joins):
    """Part of the worlds that reach the published hazard ratio, and the realized share, by share of wrong labels."""
    some = [made[name, kind, s, joins] for s in SHARES]
    part = [(w[:, ALL] <= np.log(PUBLISHED[name])).mean() for w in some]
    return np.maximum.accumulate(part), [w[:, SHARE].mean() for w in some]


# ---------------------------------------------------------------- the real recordings


def load(data):
    import catch_up as cu

    m, oc = cu.load(data)
    cohorts, _, clip_of = cu.cohorts(m, oc, data)
    known, out = cu.signatures(cohorts, clip_of), {}
    for name, (_, flagged, _, _, ctx) in cohorts.items():
        out[name] = [
            Tag(oc.U, c["group"], c["clusters"], c["blocks"], flagged, distant(name, t, c, known, clip_of))
            for t, c in sorted(ctx.items())
            if any(r["focal"] == 1 for r in c["group"])
        ]
    return out


def distant(name, tag, c, known, clip_of):
    """For every coda with a pulse interval, whether it is more than NEAR away from the wearer's (#71's rule as in #465):
    the median of the wearer's codas outside the same bout (S19A) or clip (S04)."""
    place = {r["line"]: ("cl", k) for k, (_, _, some) in enumerate(c["clusters"]) for r in some}
    all_of = sorted(r["ipi"] for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None)
    usual, out = all_of[len(all_of) // 2] if len(all_of) >= 10 else None, {}
    for r in c["group"]:
        mine = known.get((tag, *(place[r["line"]] if name == "S19A" else ("clip", clip_of[r["line"]]))), usual)
        if r["ipi"] is not None and mine is not None:
            out[r["line"]] = abs(r["ipi"] - mine) > NEAR
    return out


def overlaps(tags):
    """Codas labelled another whale: whether they overlap a coda of the wearer, whether they are far, and the bout."""
    rows = []
    for k, t in enumerate(tags):
        good = ~np.isnan(t.end)
        a, b = t.start[good], t.end[good]
        for (s, e), far, bout in zip(t.others, t.far, t.their_bout, strict=True):
            rows.append((((a <= e) & (b >= s)).any(), far, 1000 * k + bout))
    return np.array(rows, float)


def cap(tags, rng, draws=2000):
    """Share of wrong labels from overlaps: a coda of the wearer never overlaps another one of its codas, so wrong labels
    lower the overlap rate of the class they sit in. They look far as often as the wearer's own codas do. Companions
    near and far are taken to overlap the wearer equally often. Estimate and 97.5% limit, bouts redrawn."""
    rows = overlaps(tags)
    looks = np.average([t.own_far.mean() for t in tags], weights=[len(t.others) for t in tags])
    bouts = [rows[rows[:, 2] == b] for b in np.unique(rows[:, 2])]

    def share(r):
        near, far = r[r[:, 1] == 0, 0], r[r[:, 1] == 1, 0]
        return (far.sum() * len(near) - near.sum() * len(far)) / (
            len(r) * (far.sum() * (1 - looks) - near.sum() * looks)
        )

    drawn = [share(np.concatenate([bouts[i] for i in rng.integers(len(bouts), size=len(bouts))])) for _ in range(draws)]
    return rows, looks, share(rows), max(0.0, np.nanpercentile(drawn, 97.5))


def shown(w):
    return "; ".join("{:.2f} ({:.2f}-{:.2f})".format(*np.exp(np.percentile(c, (50, 5, 95)))) for c in w[:, :4].T)


def percent(x):
    return f"{100 * x:.0f}%" if x < np.inf else f"over {100 * max(SHARES):.0f}%"


def gate(cohorts, procs):
    print("== Published hazard ratios within 2 s, by this code")
    for name, tags in cohorts.items():
        quiet = [t.silences() for t in tags]
        n, starts = sum(map(len, quiet)), sum(int(q[:, 2].sum()) for q in quiet)
        near = sum((~t.far).sum() for t in tags)
        print(
            f"  {name}: {n} silences, {starts} starts, hazard ratio {np.exp(measure(tags)[ALL]):.4f}, published {PUBLISHED[name]}; {near} near and {sum(t.far.sum() for t in tags)} far codas; {sum(t.own_far.sum() for t in tags)} of the wearer's {sum(len(t.start) for t in tags)} look far"
        )
    made = worlds(cohorts, procs)
    print(f"== Nobody responds: median (5-95%) of {WORLDS} worlds. Hazard ratio after any coda; near; far; joining")
    for name in cohorts:
        for s in SHARES:
            for j in JOINS if s in (0, 0.125) else (0,):
                w = made[name, "mistakes", s, j]
                print(f"  {name}, {100 * w[:, SHARE].mean():4.1f}% wrong labels, {100 * j:2.0f}% joins: {shown(w)}")
    print("== The wearer holds back after every coda alike, 15% joins, the same four numbers")
    for name in cohorts:
        for kind in ANSWERS:
            for k in KEPT:
                print(f"  {name}, makes {k:.1f} of them, the rest {kind}: {shown(made[name, kind, k, 0.15])}")
    print(f"== How often each reading comes out, by what is true in the worlds: {'; '.join(READINGS.values())}")
    for kind, level in (("mistakes", 0.1), ("mistakes", 0.2), *((a, k) for a in ANSWERS for k in (0.7, 0.6))):
        for j in JOINS[1:3]:
            p = {n: [verdict(made, n, x)[:2] for x in made[n, kind, level, j][: WORLDS // 2]] for n in cohorts}
            p["together"] = [together(x) for x in zip(*p.values(), strict=True)]
            for name, some in p.items():
                got = [reading(x) for x in some]
                rate = "; ".join(f"{got.count(words) / len(got):.2f}" for words in READINGS.values())
                print(f"  {kind} {level}, {100 * j:.0f}% joins, {name}: {rate}")
    print("== Share of wrong labels at which half, and a twentieth, of the worlds reach the published hazard ratio")
    for name in cohorts:
        for kind, words, some in (("mistakes", "single codas", JOINS), ("runs", "runs of three", (0,))):
            for j in some:
                print(
                    f"  {name}, {words}, {100 * j:.0f}% joins: {' and '.join(map(percent, needed(made, name, kind, j)))}"
                )
    return made


def score(cohorts, made):
    rng, both = np.random.default_rng(SEED), []
    for name, tags in cohorts.items():
        seen = measure(tags)
        print(f"== {name}, real: " + "; ".join(f"{n} {np.exp(x):.2f}" for n, x in zip(NAMES, seen, strict=True)))
        wrong, answer = verdict(made, name, seen)
        both.append((wrong, answer))
        print(
            f"  worlds with wrong labels that look the same after near codas: as deep a silence after far codas in {wrong:.4f}"
        )
        print(
            f"  worlds with holding back that look the same after far codas: as deep a silence after near codas in {answer:.4f}"
        )
        print(f"  READING, primary: {reading(both[-1])}")
        for kind in NOISY:
            print(
                f"  if {kind.replace('look', 'of the wrong labels look')}: {odds(made, name, (kind,), seen, FAR):.4f} instead of {wrong:.4f}"
            )
        rows, looks, share, most = cap(tags, rng)
        for far, words in ((0, "near"), (1, "far")):
            r = rows[rows[:, 1] == far, 0]
            print(f"  {r.sum():.0f} of {len(r)} {words} codas overlap a coda of the wearer ({100 * r.mean():.0f}%)")
        part = max(np.interp(most, *reversed(reach(made, name, "mistakes", j))) for j in JOINS)
        print(
            f"  wrong labels by overlaps: {100 * share:.1f}%, at most {100 * most:.1f}% ({100 * looks:.0f}% of the wearer's own codas look far); so many reach the published silence in {100 * part:.1f}% of the worlds"
        )
        print(
            f"  READING, enough wrong labels for the whole silence: {'too few' if part <= 0.025 else 'enough' if part >= 0.1 else 'near tie'}"
        )
    print("== Both sets together (Fisher)")
    p = together(both)
    print(f"  wrong labels {p[0]:.4f}, holding back after every coda alike {p[1]:.4f}")
    print(f"  READING, together: {reading(p)}")


# ---------------------------------------------------------------- self-tests


def toy(rng, n=500, tags=4):
    """Tags whose wearer pauses 2 to 7 s after a coda, in one long bout, while other whales call at random."""
    out = []
    for _ in range(tags):
        t = Tag.__new__(Tag)
        t.start = np.cumsum(rng.uniform(3, 8, n))
        t.end, t.bout, t.bad = t.start + 1, np.zeros(n, int), np.zeros(n, bool)
        t.own_far = rng.random(n) < 0.1
        s = np.sort(rng.uniform(0, t.start[-1], n))
        t.others, t.their_bout, t.far = np.column_stack((s, s + 1)), np.zeros(n, int), rng.random(n) < 0.6
        t.close, t.blocks, t.flags = np.array([t.end[-1] + 70]), [], []
        out.append(t)
    return out


def self_test():
    rng = np.random.default_rng(1)
    tags = toy(rng)
    made, got = world(tags, rng)
    assert got == 0 and all(len(a.start) == len(t.start) for a, t in zip(made, tags, strict=True))
    for a, t in zip(made, tags, strict=True):
        assert np.ptp(a.others - t.others) < 1e-9 and MOVE[0] <= abs((a.others - t.others)[0, 0]) <= MOVE[1]
    made, got = world(tags, rng, share=0.2)
    assert abs(got - 0.2) < 0.01 and all(len(a.start) == 400 for a in made)
    assert all(len(a.far) == len(t.far) and a.far.sum() == t.far.sum() for a, t in zip(made, tags, strict=True))
    held, _ = world(tags, rng, kept=0.0, back=True)
    for a in held:
        ends = np.append(-np.inf, np.sort(a.others[:, 1]))
        wait = a.start - ends[np.searchsorted(ends, a.start, "right") - 1]
        assert (np.diff(a.start) > 0).all() and (a.start[1:] > a.end[:-1]).all() and (wait < CUE).mean() < 0.25
    mean = lambda **how: np.mean([measure(world(tags, rng, **how)[0]) for _ in range(6)], 0)
    base, wrong, strange, answer, joined = (
        mean(),
        mean(share=0.3),
        mean(share=0.3, strange=0.9),
        mean(kept=0.5),
        mean(joins=0.2),
    )
    assert np.abs(base).max() < 0.15
    # wrong labels fake a silence after near codas and hardly one after far codas, unless their pulse intervals are strange
    assert wrong[ALL] < -0.4 and wrong[CLOSE] < -0.8 and wrong[FAR] > -0.25 and strange[FAR] < -0.5
    assert answer[CLOSE] < -0.5 and answer[FAR] < -0.5 and wrong[JOINING] < -0.4
    assert joined[JOINING] > 0.4 and np.abs(joined[:3]).max() < 0.25
    # the fit agrees with the partial likelihood written out
    r = tags[0].at_risk().astype(float)
    X, b = r[:, 3:], fit(r[:, 3:], r[:, 0], r[:, 1] == 1)

    def loss(b):
        total = RIDGE * (b**2).sum() / 2
        for k in np.unique(r[:, 0]):
            m = r[:, 0] == k
            total += np.log(np.exp(X[m] @ b).sum()) - X[m & (r[:, 1] == 1)][0] @ b
        return total

    assert all(loss(b) < loss(b + d) for d in 0.01 * np.vstack((np.eye(5), -np.eye(5))))
    # overlaps: 30% wrong labels are found again, a tenth of them among the far codas
    t = world(toy(rng, 4000, 1), rng, share=0.3)[0][0]
    t.their_bout = np.arange(len(t.others)) // 40
    _, _, share, most = cap([t], rng, 200)
    assert abs(share - 0.3) < 0.08 and share < most < 0.45, (share, most)
    print("self-tests passed")


def main():
    global NEAR
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--near", type=float, default=NEAR)
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.test:
        return self_test()
    NEAR = args.near
    cohorts = load(args.data)
    made = gate(cohorts, args.procs)
    if not args.gate:
        score(cohorts, made)


if __name__ == "__main__":
    main()
