"""Nested date fits and an in-sample upper bound. Run from the repository root."""
import argparse
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unfinished-count"))
import score as parent

DAYS = tuple(parent.DATES)
LABELS = "history five ordinary visible count completion"


def fit(X, mass):
    """Rows are probabilities assigned to the observed class by each component."""
    start = np.eye(X.shape[1])[0]

    def objective(w):
        prob = X @ w
        return -mass @ np.log2(prob), -(mass / prob) @ X / np.log(2)

    result = minimize(objective, start, jac=True, method="SLSQP",
                      bounds=list(zip(.01 * start, np.ones_like(start))),
                      constraints=dict(type="eq", fun=lambda w: w.sum() - 1,
                                       jac=lambda w: np.ones_like(w)),
                      options=dict(ftol=1e-12, maxiter=2000))
    if not result.success:
        raise ArithmeticError(result.message)
    # Remove roundoff from the simplex constraints.
    rest = np.maximum(result.x - .01 * start, 0)
    w = .01 * start + .99 * rest / rest.sum()
    loss, neg = objective(w)
    gap = w @ neg - neg.min()
    assert .99 * gap + .01 * (w @ neg - neg[0]) <= 1e-5
    return w, -loss, gap


def synthetic():
    # Two cued returns in one rotation cell, B previously gave five on both.
    # Same one-row B history, different observed answers (six, five).
    X = np.array([[1/14, 0, .5, 1, 1, 1], [9/14, 1, .5, 1, .5, .5]])
    m = np.array([.5, .5])
    assert fit(X, m)[1] - fit(X[:, :3], m)[1] > .02
    X[:, 2:] = X[:, 1:2]  # Only five-click donors and prefixes.
    assert abs(fit(X, m)[1] - fit(X[:, :3], m)[1]) < 1e-9


def forecast(x, ordinary, estimate):
    y = parent.clip(x.q.n)
    p = ((x.classes[-1] == y) + (1+x.classes.count(y))/(6+len(x.classes))) / 2
    if not x.cue:
        return [p] * 6, None
    extra = (tuple(int(c == parent.clip(x.k)) for c in parent.CLASSES),
             estimate(x.k, Decimal(0)), estimate(x.k, x.wait))
    return [p, float(y == 5), ordinary[y-3], *(v[y-3] for v in extra)], extra


def design(sample, donors):
    """Cache by test date and the exact set of donor dates."""
    @lru_cache(None)
    def day(test, train):
        assert test not in train
        pool = [r for r in donors if r.day in train]
        ordinary = parent.frequencies([parent.clip(r.n) for r in pool])

        @lru_cache(None)
        def estimate(k, wait):
            return parent.completion(pool, k, wait)[0]

        trials = [x for x in sample if x.q.day == test]
        pairs = [forecast(x, ordinary, estimate) for x in trials]
        return trials, np.array([v for v, _ in pairs]), [e for _, e in pairs]
    return day


def combine(day, dates):
    blocks = [day(d, tuple(t for t in dates if t != d))[1] for d in dates]
    blocks = [b for b in blocks if len(b)]
    mass = np.concatenate([np.full(len(b), 1 / (len(b)*len(blocks))) for b in blocks])
    return np.vstack(blocks), mass


def displaced(trials, X, extra, w):
    cells = defaultdict(list)
    logs = np.log2(X @ w)
    for i, x in enumerate(trials):
        if x.cue:
            cells[x.q.tag, x.q.rec, x.classes[-1], x.recent].append(i)
    movable = 0
    for indices in cells.values():
        if len({extra[i] for i in indices}) == 1:
            continue
        movable += len(indices)
        alternatives = np.array([extra[i] for i in indices])
        for i in indices:
            y = parent.clip(trials[i].q.n)
            logs[i] = np.log2(X[i, :3] @ w[:3] + alternatives[:, :, y-3] @ w[3:]).mean()
    return logs, movable


def evaluate(day, dates, detail, cases=False):
    X, mass = combine(day, dates)
    if dates == DAYS and detail == "full":
        replay = mass @ np.log2(.9 + .1 * X[:, [3, 4, 5, 1]] / X[:, :1])
        print("Replay visible count completion five", fmt(replay))
        assert round(replay[0], 6) == -.017202
        assert np.array_equal(replay[1:].round(5), [.01348, .00941, .02930])
    sections = defaultdict(float)
    daily = []
    if detail:
        print(detail, "date returns cues movable wins losses ties | rival rich rotated gain")
        print("weights", LABELS)
    for test in dates:
        train = tuple(t for t in dates if t != test)
        trials, Z, extra = day(test, train)
        if not trials:
            if detail:
                print(test, "unsupported")
            continue
        T, m = combine(day, train)
        b = fit(T[:, :3], m)[0]
        w = fit(T, m)[0]
        base, rich = np.log2(Z[:, :3] @ b), np.log2(Z @ w)
        rotated, movable = displaced(trials, Z, extra, w)
        diff = rich - base
        daily.append([base.mean(), rich.mean(), rotated.mean(), diff.mean()])
        if detail:
            wins, losses = sum(diff > 1e-9), sum(diff < -1e-9)
            print(parent.DATES[test][0], len(Z), sum(x.cue > 0 for x in trials),
                  movable, wins, losses, len(Z)-wins-losses, fmt(daily[-1]))
            print("  rival", fmt(b), "rich", fmt(w))
            if cases:
                for x, a, c, r in zip(trials, base, rich, rotated):
                    sections[x.q.tag, x.q.rec] += (c-r)/len(Z)
                    print("case", x.q.tag, x.previous, x.cue, x.q.line, x.k,
                          parent.clip(x.q.n), parent.REASONS[x.flag], fmt([a, c, c-a, c-r]))
    if sections:
        for (tag, rec), value in sorted(sections.items()):
            if abs(value)/len(daily) > 1e-10:
                print("section", tag, rec, "contribution and remainder",
                      fmt([value/len(daily), (sum(sections.values())-value)/len(daily)]))
    _, simple, _ = fit(X[:, :3], mass)
    w, rich, gap = fit(X, mass)
    if detail:
        print("Hindsight richer weights", fmt(w))
    label = detail or "drop " + next(d for d in DAYS if d not in dates)
    print(label, "mean", fmt(np.mean(daily, axis=0)),
          "hindsight rival rich gain gap upper", fmt([simple, rich, rich-simple, gap, rich-simple+gap]))


def fmt(values):
    return " ".join(f"{v:.8f}" for v in values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    synthetic()
    rows, flags = parent.load(args.folder)
    sample = parent.trials(rows, flags, args.cases)
    donors = [r for r in rows if not r.focal and len(r.times) == r.n]
    cues = [x for x in sample if x.cue]
    hits = [x for x in cues if parent.clip(x.k) == parent.clip(x.q.n)]
    assert (len(sample), len(cues), len(hits), sum(x.recent for x in cues),
            sum(x.recent for x in hits)) == (991, 547, 196, 339, 63)
    print("Rows, B, donors", len(rows), sum(r.focal for r in rows), len(donors))
    print("Donor flags", dict(Counter(parent.REASONS[flags[r.line]] for r in donors)))
    day = design(sample, donors)
    evaluate(day, DAYS, "full", args.cases)
    for omit in DAYS:
        evaluate(day, tuple(d for d in DAYS if d != omit), "")
    guarded = design([x for x in sample if parent.REASONS[x.flag] == "keep"],
                     [r for r in donors if parent.REASONS[flags[r.line]] == "keep"])
    evaluate(guarded, DAYS, "guarded", args.cases)


if __name__ == "__main__":
    main()
