"""Usage: python3 -I experiments/miscredit.py DATA_DIR [--gate | --test] [--procs N]

How many codas credited to the wrong whale would fake the silence after another whale's coda? Implements
miscredit-plan.md on the tag recordings of #929: S19A (2014-2016) and S04 (2018). DATA_DIR is the one of catch_up.py,
which loads them with the unchanged code of #465 and #738. Needs numpy and xlrd. Nothing is written.

--gate checks the two published hazard ratios and makes worlds in which no whale responds and a share of the wearer's
codas is credited to another whale. It computes nothing new about the real recordings. No flag prints the gate and then
compares the real recordings with those worlds. --test runs the self-tests.
"""

import argparse
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

HORIZON, CUE, RIDGE = 60.0, 2.0, 1.0  # s, s: T-465's follow-up and cue; its ridge penalty
EARLY, LATER, ON = 3.0, 4.0, 1.0  # s: T-465's split of the wearer's clock; end of the later band; joining (#737)
MOVE = (3.0, 10.0)  # s by which the other voices of a bout are moved, either way (#1132's bout-preserving shift)
SHARES = (0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.125, 0.15, 0.2, 0.25, 0.3, 0.4)  # of the codas labelled "another whale"
KEPT = (0.9, 0.8, 0.7, 0.6, 0.5, 0.4)  # part of the starts within CUE that a whale that holds back still makes
JOINS = (0, 0.15, 0.3, 0.45)  # share of the wearer's codas before which another whale's coda is made to begin
WORLDS, RUNS, SEED, NEAR = 400, 200, 20261222, 0.10  # worlds per cell; with whole runs of codas; ms, #71's rule
PUBLISHED = {"S19A": 0.776, "S04": 0.676}  # hazard ratios of #929's cohorts, #465's model
LEVELS = (0.5, 0.05)  # how many of the worlds must reach the published value
NAMES = ("0-2 s, own clock under 3 s", "0-2 s, later on it", "2-4 s", "joining")
ALONE, PROFILE, JOINING, SHARE = 0, slice(1, 5), 4, 5  # columns of a world
KINDS = ("mistakes", "holds back")


class Tag:
    """One tag in seconds: the wearer's codas, the codas labelled another whale, and what cuts the follow-up."""

    def __init__(self, unit, rows, clusters, blocks, flagged, near):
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
        self.others = np.array([(at(r["start"]), at(r["end"])) for r in others]).reshape(-1, 2)
        self.their_bout = np.array([place[r["line"]] for r in others], int)
        self.near = np.array([near.get(r["line"], np.nan) for r in others], float)  # 1, 0, or unknown
        self.blocks = [(at(a), at(b)) for a, b in blocks]
        self.flags = [
            (at(r["start"]), at(r["end"] if r["complete"] else r["last"])) for r in rows if r["line"] in flagged
        ]

    def silences(self, own):
        """T-465's intervals, with its later rule for flagged rows: end of a wearer coda, length, and whether it ends in
        the wearer's next start."""
        k, out = np.flatnonzero(own), []
        for i, n in zip(k, [*k[1:], None], strict=True):
            e = self.end[i]
            if np.isnan(e) or self.bad[i]:
                continue
            stop, event = min(e + HORIZON, self.close[self.bout[i]]), False
            if n is not None and self.start[n] > e and self.bout[n] == self.bout[i] and self.start[n] <= stop:
                stop, event = self.start[n], True
            if any(a <= e < b for a, b in self.blocks) or any(a <= e and b >= e - HORIZON for a, b in self.flags):
                continue
            for a, _ in self.blocks:
                if e < a < stop:
                    stop, event = a, False
            for a, _ in self.flags:
                if e < a <= stop:
                    stop, event = a, False
            if (n is None or self.start[n] > e) and stop > e:
                out.append((e, stop - e, event))
        return np.array(out, float).reshape(-1, 3)

    def at_risk(self, own, others):
        """Every start of the wearer with all silences of the tag that lasted as long. Columns: number of the start,
        whether this row is it, seconds since the latest end of another coda, seconds on the wearer's own clock, whether
        another coda began in the last second, and T-465's covariates for recent calling of the others and the wearer."""
        e, last, event = self.silences(own).T
        o = np.argsort(-last, kind="stable")
        e, last, event = e[o], last[o], event[o] == 1
        n = np.searchsorted(-last, -last[event], "right")
        if not len(n):
            return np.empty((0, 7))
        j = np.concatenate([np.arange(k) for k in n])
        t = e[j] + np.repeat(last[event], n)
        begun, ends = np.sort(others[:, 0]), np.sort(others[:, 1])
        mine = np.sort(self.end[own & ~self.bad & ~np.isnan(self.end)])
        since = t - np.append(-np.inf, ends)[np.searchsorted(ends, t, "right")]
        count = lambda x, a, b: np.searchsorted(x, t - b, "right") - np.searchsorted(x, t - a, "right")
        return np.column_stack(
            (
                np.repeat(np.arange(len(n)), n),
                j == np.repeat(np.flatnonzero(event), n),
                since,
                np.repeat(last[event], n),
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


def measure(tags, owns, others):
    """Log hazard ratios: T-465's silence alone, then in one model its parts by the wearer's clock, the later band and
    joining."""
    rows, last = [], 0
    for tag, own, o in zip(tags, owns, others, strict=True):
        r = tag.at_risk(own, o)
        if len(r):
            r[:, 0] += last
            last = r[-1, 0] + 1
            rows.append(r)
    r = np.concatenate(rows)
    who, start, since, clock = r[:, 0], r[:, 1] == 1, r[:, 2], r[:, 3]
    quiet, later = since < CUE, (since >= CUE) & (since < LATER)
    alone = fit(np.column_stack((quiet, r[:, 5:])).astype(float), who, start)
    both = fit(
        np.column_stack((quiet & (clock < EARLY), quiet & (clock >= EARLY), later, r[:, 4:])).astype(float), who, start
    )
    return np.append(alone[0], both[:4])


def real(tags):
    return [np.ones(len(t.start), bool) for t in tags], [t.others for t in tags]


def world(tags, share, rng, joins=0.0, run=1, response=1.0):
    """No whale holds back: the other voices of every bout are moved by a few seconds. joins is the share of the wearer's
    codas before which, by less than ON, the nearest coda of another whale is made to begin. Then a share of the codas
    labelled another whale are really the wearer's: they replace as many others, so the number of labels stays. run > 1
    takes whole runs of the wearer's codas. response < 1 removes starts within CUE of an end instead, all but this part."""
    owns, others, taken = [], [], 0
    for t in tags:
        o = t.others.copy()
        if len(o):
            o += (rng.uniform(*MOVE, len(t.close)) * rng.choice((-1, 1), len(t.close)))[t.their_bout][:, None]
        own = np.ones(len(t.start), bool)
        for i in np.flatnonzero(rng.random(len(own)) < joins):
            k = np.flatnonzero(t.their_bout == t.bout[i])
            if len(k):
                k = k[np.abs(o[k, 0] - t.start[i]).argmin()]
                o[k] += t.start[i] - rng.uniform(0, ON) - o[k, 0]
        if response < 1 and len(o):
            ends = np.append(-np.inf, np.sort(o[:, 1]))
            soon = t.start - ends[np.searchsorted(ends, t.start, "right") - 1] < CUE
            own &= ~(soon & (rng.random(len(own)) > response))
        can = np.flatnonzero(own & ~np.isnan(t.end))
        m = min(round(share * len(o)), len(can) // 2)
        if m:
            first = rng.permutation(len(can))[: -(-m // run)] if run > 1 else rng.choice(len(can), m, replace=False)
            pick = can[np.unique((first[:, None] + np.arange(run)) % len(can))][:m]
            own[pick] = False
            stay = rng.choice(len(o), len(o) - len(pick), replace=False)
            o = np.concatenate((o[stay], np.column_stack((t.start[pick], t.end[pick]))))
            taken += len(pick)
        owns.append(own)
        others.append(o)
    return owns, others, taken / max(sum(map(len, others)), 1)


_JOB = {}


def one(job):
    name, kind, level, joins, number = job
    tags = _JOB[name]
    rng = np.random.default_rng((SEED, number, round(1000 * level), round(100 * joins), len(name), len(kind)))
    if kind == "holds back":
        own, others, got = world(tags, 0, rng, joins, response=level)
    else:
        own, others, got = world(tags, level, rng, joins, 3 if kind == "runs" else 1)
    return np.append(measure(tags, own, others), got)


def worlds(cohorts, procs):
    """{(cohort, kind, level, joins): log hazard ratios and the realized share of mistakes, one row per world}"""
    _JOB.update(cohorts)
    keys = [(name, "mistakes", s, j) for name in cohorts for s in SHARES for j in JOINS]
    keys += [(name, "holds back", r, j) for name in cohorts for r in KEPT for j in JOINS]
    keys += [(name, "runs", s, 0) for name in cohorts for s in SHARES]
    jobs = [(*k, i) for k in keys for i in range(RUNS if k[1] == "runs" else WORLDS)]
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        got = pool.map(one, jobs, chunksize=20)
    out = {k: [] for k in keys}
    for job, g in zip(jobs, got, strict=True):
        out[job[:4]].append(g)
    return {k: np.array(v) for k, v in out.items()}


def needed(made, name, kind, joins, value):
    """Realized shares at which half, and a twentieth, of the worlds fall to this log hazard ratio (interpolated)."""
    some = [made[name, kind, s, joins] for s in SHARES]
    part = np.maximum.accumulate([(w[:, ALONE] <= value).mean() for w in some])
    return [float(np.interp(q, part, [w[:, SHARE].mean() for w in some])) if part[-1] >= q else np.inf for q in LEVELS]


def fits(made, name, kind, values):
    """For every profile (row) and every cell of one explanation (column): how often the worlds of the cell lie as far
    from their centre as the profile, in units of their spread."""
    out = []
    for level in SHARES if kind == "mistakes" else KEPT:
        for j in JOINS:
            w = made[name, kind, level, j][:, PROFILE]
            inverse = np.linalg.inv(np.cov(w.T))
            own, seen = (np.einsum("ni,ij,nj->n", x - w.mean(0), inverse, x - w.mean(0)) for x in (w, values))
            out.append((1 + len(w) - np.searchsorted(np.sort(own), seen, "left")) / (1 + len(w)))
    return np.array(out).T


# ---------------------------------------------------------------- the real recordings


def load(data):
    import catch_up as cu

    m, oc = cu.load(data)
    cohorts, _, clip_of = cu.cohorts(m, oc, data)
    known, out = cu.signatures(cohorts, clip_of), {}
    for name, (_, flagged, _, _, ctx) in cohorts.items():
        out[name] = [
            Tag(oc.U, c["group"], c["clusters"], c["blocks"], flagged, nearness(name, t, c, known, clip_of))
            for t, c in sorted(ctx.items())
            if any(r["focal"] == 1 for r in c["group"])
        ]
    return out


def nearness(name, tag, c, known, clip_of):
    """Whether a coda labelled another whale has the wearer's pulse interval, within NEAR (#71's rule as in #465): the
    median of the wearer's codas outside the same bout (S19A) or clip (S04)."""
    place = {r["line"]: ("cl", k) for k, (_, _, some) in enumerate(c["clusters"]) for r in some}
    all_of = sorted(r["ipi"] for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None)
    usual, out = all_of[len(all_of) // 2] if len(all_of) >= 10 else None, {}
    for r in c["group"]:
        key = place[r["line"]] if name == "S19A" else ("clip", clip_of[r["line"]])
        mine = known.get((tag, *key), usual)
        if r["focal"] == 0 and r["ipi"] is not None and mine is not None:
            out[r["line"]] = float(abs(r["ipi"] - mine) <= NEAR)
    return out


def overlaps(tags):
    """Codas labelled another whale: whether they overlap a coda of the wearer, near its pulse interval, and the bout."""
    rows = []
    for k, t in enumerate(tags):
        good = ~np.isnan(t.end)
        a, b = t.start[good], t.end[good]
        for (s, e), near, bout in zip(t.others, t.near, t.their_bout, strict=True):
            rows.append((((a <= e) & (b >= s)).any(), near, 1000 * k + bout))
    return np.array(rows, float)


def cap(rows, rng, draws=2000):
    """Largest share of all these codas that can be the wearer's (97.5%), if they sit among the near ones and real near
    companions overlap the wearer as often as the far voices do. Bouts are redrawn. Also the overlap of near and far."""
    rows = rows[~np.isnan(rows[:, 1])]
    bouts = [rows[rows[:, 2] == b] for b in np.unique(rows[:, 2])]

    def ratio(r):
        near, far = r[r[:, 1] == 1, 0], r[r[:, 1] == 0, 0]
        return near.mean() / far.mean() if len(near) and far.sum() else np.nan

    drawn = [ratio(np.concatenate([bouts[i] for i in rng.integers(len(bouts), size=len(bouts))])) for _ in range(draws)]
    part = (rows[:, 1] == 1).mean()
    return ratio(rows), np.nanpercentile(drawn, (2.5, 97.5)), part, max(0.0, 1 - np.nanpercentile(drawn, 2.5)) * part


def gate(cohorts, procs):
    print("== Published hazard ratios within 2 s, by this code")
    for name, tags in cohorts.items():
        own, others = real(tags)
        quiet = sum(len(t.silences(o)) for t, o in zip(tags, own, strict=True))
        starts = sum(int(t.silences(o)[:, 2].sum()) for t, o in zip(tags, own, strict=True))
        print(
            f"  {name}: {quiet} silences, {starts} starts, hazard ratio {np.exp(measure(tags, own, others)[0]):.4f}, published {PUBLISHED[name]}"
        )
    made = worlds(cohorts, procs)
    print(f"== Median (5-95%) of {WORLDS} worlds: {'; '.join(NAMES)}")
    for name in cohorts:
        for kind, levels in (("mistakes", SHARES), ("holds back", KEPT)):
            for level in levels:
                for j in JOINS if level in (0, 0.15, 0.3, 0.7) else (0,):
                    w = made[name, kind, level, j]
                    what = (
                        f"{100 * w[:, SHARE].mean():4.1f}% wrong"
                        if kind == "mistakes"
                        else f"makes {level:.1f} of them"
                    )
                    print(f"  {name}, {what}, {100 * j:2.0f}% joins: {shown(w)}")
    print("== How often each explanation fits (some cell with p of 0.05 or more), if the worlds are of the first kind")
    for name in cohorts:
        for kind, level in (("mistakes", 0.125), ("mistakes", 0.3), ("holds back", 0.7), ("holds back", 0.6)):
            for j in JOINS[1:3]:
                got = [
                    (fits(made, name, k, made[name, kind, level, j][:, PROFILE]).max(1) >= 0.05).mean() for k in KINDS
                ]
                print(
                    f"  {name}, {kind} {level}, {100 * j:.0f}% joins: mistakes fit in {got[0]:.2f}, holding back in {got[1]:.2f}"
                )
    print("== Share of wrong labels at which half, and a twentieth, of these worlds reach the published hazard ratio")
    for name in cohorts:
        for kind, words, some in (("mistakes", "single codas", JOINS), ("runs", "runs of three", (0,))):
            for j in some:
                got = [
                    f"{100 * x:.0f}%" if x < np.inf else "over 40%"
                    for x in needed(made, name, kind, j, np.log(PUBLISHED[name]))
                ]
                print(f"  {name}, {words}, {100 * j:.0f}% joins: {got[0]} and {got[1]}")
    return made


def shown(w):
    return "; ".join("{:.2f} ({:.2f}-{:.2f})".format(*np.exp(np.percentile(c, (50, 5, 95)))) for c in w[:, PROFILE].T)


def score(cohorts, made):
    rng = np.random.default_rng(SEED)
    for name, tags in cohorts.items():
        seen = measure(tags, *real(tags))
        print(
            f"== {name}, real: " + "; ".join(f"{n} {np.exp(x):.2f}" for n, x in zip(NAMES, seen[PROFILE], strict=True))
        )
        can = {}
        for kind, levels in (("mistakes", SHARES), ("holds back", KEPT)):
            p = fits(made, name, kind, seen[None, PROFILE])[0].reshape(len(levels), len(JOINS))
            can[kind] = p.max() >= 0.05
            for level, row in zip(levels, p, strict=True):
                what = (
                    f"{100 * made[name, kind, level, 0][:, SHARE].mean():4.1f}% wrong"
                    if kind == "mistakes"
                    else f"makes {level:.1f} of them"
                )
                print(
                    f"  {what}, by joins: "
                    + ", ".join(f"{100 * j:.0f}% p {q:.4f}" for j, q in zip(JOINS, row, strict=True))
                )
        reading = {
            (1, 1): "both fit",
            (1, 0): "only mistakes fit",
            (0, 1): "only holding back fits",
            (0, 0): "neither fits",
        }
        print(f"  READING, the profile: {reading[can['mistakes'], can['holds back']]}")
        above = max(
            (1 + (made[name, "mistakes", s, 0][:, JOINING] >= seen[JOINING]).sum()) / (1 + WORLDS) for s in SHARES
        )
        print(f"  READING, joining: mistakes {'cannot' if above <= 0.025 else 'could'} fake it (largest p {above:.4f})")
        rows = overlaps(tags)
        ratio, (low, high), part, most = cap(rows, rng)
        half, some = needed(made, name, "mistakes", 0, np.log(PUBLISHED[name]))
        near, far = rows[rows[:, 1] == 1, 0], rows[rows[:, 1] == 0, 0]
        print(
            f"  overlap a wearer coda: {near.sum():.0f} of {len(near)} near its pulse interval, {far.sum():.0f} of {len(far)} others; ratio {ratio:.2f} ({low:.2f}-{high:.2f})"
        )
        times = [f"{ratio / (1 - f / part):.1f}" if f < part else "impossibly many" for f in (half, some)]
        print(
            f"  at most {100 * most:.1f}% wrong if near companions overlap as often as the others; {100 * half:.0f}% needs them to overlap {times[0]} times as often, {100 * some:.0f}% {times[1]} times"
        )
        print(
            f"  READING, how many: {'too few for the silence, unless near companions overlap more' if most < some else 'enough of them may exist'}"
        )


# ---------------------------------------------------------------- self-tests


def toy(rng, n=500, tags=4):
    """Tags whose wearer pauses 2 to 7 s after a coda, in one long bout, while another whale calls at random."""
    out = []
    for _ in range(tags):
        t = Tag.__new__(Tag)
        t.start = np.cumsum(rng.uniform(3, 8, n))
        t.end, t.bout, t.bad = t.start + 1, np.zeros(n, int), np.zeros(n, bool)
        s = np.sort(rng.uniform(0, t.start[-1], n))
        t.others, t.their_bout, t.near = np.column_stack((s, s + 1)), np.zeros(n, int), np.zeros(n)
        t.close, t.blocks, t.flags = np.array([t.end[-1] + 70]), [], []
        out.append(t)
    return out


def self_test():
    rng = np.random.default_rng(1)
    tags = toy(rng)
    own, others, got = world(tags, 0.0, rng)
    assert got == 0 and all(o.all() for o in own)
    assert all(
        MOVE[0] <= abs((a - t.others)[0, 0]) <= MOVE[1] and np.ptp(a - t.others) < 1e-9
        for a, t in zip(others, tags, strict=True)
    )
    own, others, got = world(tags, 0.2, rng)
    assert abs(got - 0.2) < 0.01 and all(len(o) == len(t.others) for o, t in zip(others, tags, strict=True))
    assert all((~o).sum() == 100 for o in own)
    own, others, _ = world(tags, 0.2, rng, run=3)
    assert all((np.diff(np.flatnonzero(~o)) == 1).mean() > 0.5 for o in own)
    # without a response or miscredit nothing shows; miscredit fakes a silence and lowers joining; a response is found
    base, wrong, answer = (
        np.mean([measure(tags, *world(tags, f, rng, response=r)[:2]) for _ in range(6)], 0)
        for f, r in ((0, 1), (0.3, 1), (0, 0.5))
    )
    assert np.abs(base).max() < 0.15 and wrong[0] < -0.2 and wrong[JOINING] < -0.2 and answer[0] < -0.4
    assert wrong[1] > wrong[2] + 0.5 and answer[1:3].max() < -0.4  # a hidden own coda cannot sit early on its clock
    # planted joins raise joining and nothing else much
    joined = np.mean([measure(tags, *world(tags, 0, rng, joins=0.2)[:2]) for _ in range(6)], 0)
    assert joined[JOINING] > 0.4 and np.abs(joined[1:4]).max() < 0.25
    # the fit agrees with the partial likelihood written out
    r = tags[0].at_risk(np.ones(500, bool), tags[0].others)
    X = np.column_stack((r[:, 2] < CUE, r[:, 5:])).astype(float)
    b = fit(X, r[:, 0], r[:, 1] == 1)

    def loss(b):
        total = RIDGE * (b**2).sum() / 2
        for k in np.unique(r[:, 0]):
            m = r[:, 0] == k
            total += np.log(np.exp(X[m] @ b).sum()) - X[m & (r[:, 1] == 1)][0] @ b
        return total

    assert all(loss(b) < loss(b + d) for d in 0.01 * np.vstack((np.eye(3), -np.eye(3))))
    # overlap: a coda of the wearer credited to another whale never overlaps its own codas
    t = tags[0]
    t.others = np.column_stack((t.start[::5] + np.repeat((0.5, 1.5), 50), t.start[::5] + np.repeat((0.8, 1.8), 50)))
    t.near, t.their_bout = np.repeat((0.0, 1.0), 50), np.arange(100)
    rows = overlaps([t])
    assert rows[:50, 0].all() and not rows[50:, 0].any()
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
    cohorts = load(args.data)
    made = gate(cohorts, args.procs)
    if not args.gate:
        score(cohorts, made)


if __name__ == "__main__":
    main()
