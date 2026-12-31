"""Would the check of T-3707 ("could one male have made cue and reply?") say no when two whales answer?

    python3 -I one_maker.py

Made-up encounters. Whales a and b lie 300 m apart, d m apart in depth, and each makes slow
clicks in short series. Eight answers of a to clicks of b are proposed. One that comes too close to
another click of a is dropped, or drops that click. The rule of T-3707: at t = 0, 2, 4, ...
b clicked in [t-4, t-2), not in [t-2, t), a not in [t-14, t). Hit: a's first click in [t, t+10).
Then: is there an owner for every click, at least 2.2 s between two clicks of one whale, such that
one whale made cue and target of a hit (each alone), or of all hits at once (any whale for each, or
b for all, as on the page)? That is a 2-SAT problem. A hit can end on a planted answer without
starting from the click it answers, so the exact pairs are counted too.
Last line, a control: answers after 0.5 to 1.5 s, which the rule never counts, taken directly.
"""
import random
from bisect import bisect_left as left
from collections import Counter
from math import hypot

GAP, HOURS, ENCOUNTERS = 2.2, 20, 200


def series(rng, n, span, step):
    """About n clicks in series of 1 to 8, 'step' seconds apart."""
    out = []
    while len(out) < n:
        t = rng.uniform(100, span - 100)
        for _ in range(rng.randint(1, 8)):
            out.append(t)
            t += rng.uniform(*step)
    out.sort()
    keep = []
    for t in out:
        if not keep or t - keep[-1] >= GAP:
            keep.append(t)
    return keep


def satisfiable(n, clauses):
    """2-SAT by strongly connected components. Literal 2i: click i is a's, 2i+1: it is b's."""
    graph = [[] for _ in range(2 * n)]
    for x, y in clauses:
        graph[x ^ 1].append(y)
        graph[y ^ 1].append(x)
    index, low, comp, stack, count, groups = {}, {}, {}, [], 0, 0
    for root in range(2 * n):
        if root in index:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = count
                count += 1
                stack.append(v)
            for j in range(i, len(graph[v])):
                w = graph[v][j]
                if w not in index:
                    work += [(v, j + 1), (w, 0)]
                    break
                if w not in comp:
                    low[v] = min(low[v], low[w])
            else:
                if low[v] == index[v]:
                    while True:
                        w = stack.pop()
                        comp[w] = groups
                        if w == v:
                            break
                    groups += 1
                if work:
                    u = work[-1][0]
                    low[u] = min(low[u], low[v])
    return all(comp[2 * i] != comp[2 * i + 1] for i in range(n))


def encounter(rng, reply, step, answered, direct=False):
    span = HOURS * 3600
    a, b = series(rng, 225, span, step), series(rng, 140, span, step)
    travel = hypot(300, rng.uniform(0, 300)) / 1500
    free = [t for t in b if left(a, t + 12) == left(a, t - 14)]
    cues = rng.sample(free, min(answered, len(free)))
    true = [t + rng.uniform(*reply) for t in cues]
    a = sorted(a + true)
    a = [t for i, t in enumerate(a) if i == 0 or t - a[i - 1] >= GAP]
    hits = {}
    for t in range(14, span - 10, 2):
        i, j = left(b, t - 4), left(b, t - 2)
        if i == j or left(b, t) > j or left(a, t) > left(a, t - 14):
            continue
        k = left(a, t)
        if k < len(a) and a[k] < t + 10:
            hits[j - 1, k] = a[k] in true
    if direct:
        hits = {(left(b, c), left(a, x)): True for c, x in zip(cues, true) if x in a}
    # Click x on a's list left a at x, or b at x - travel. The same for b's list.
    clicks = [("a", t) for t in a] + [("b", t) for t in b]
    clicks.sort(key=lambda c: c[1])
    where = {c: i for i, c in enumerate(clicks)}
    base = []
    for i, (s, t) in enumerate(clicks):
        for j in range(i + 1, len(clicks)):
            r, u = clicks[j]
            if u - t > GAP + 1:
                break
            for lit, w in ((0, "a"), (1, "b")):
                e, f = (x - travel * (y != w) for y, x in ((s, t), (r, u)))
                if abs(e - f) < GAP:
                    base.append((2 * i + lit ^ 1, 2 * j + lit ^ 1))
    n = len(clicks)
    assert satisfiable(n, base)

    def same(c, k):
        x, y = where["b", b[c]], where["a", a[k]]
        return [(2 * x, 2 * y + 1), (2 * x + 1, 2 * y)]
    alone = [satisfiable(n, base + same(*h)) for h in hits]
    every = satisfiable(n, base + [q for h in hits for q in same(*h)])
    by_b = [(v, v) for c, k in hits for v in (2 * where["b", b[c]] + 1, 2 * where["a", a[k]] + 1)]
    real = [ok for ok, h in zip(alone, hits) if hits[h]]
    pairs = {(c, x) for c, x in zip(cues, true) if x in a}
    exact = [ok for ok, (c, k) in zip(alone, hits) if (b[c], a[k]) in pairs]
    return (sum(alone), len(alone), sum(real), len(real), sum(exact), len(exact), every,
            satisfiable(n, base + by_b), len(pairs))


if __name__ == "__main__":
    print("answers after, steps in a series, answers proposed: one maker possible for hits, "
          "for those that end on a planted answer, for exact pairs of cue and answer, "
          "for all hits of an encounter at once, b for all of them; answers kept")
    for reply in ((4, 8), (2.2, 5)):
        for step in ((5, 8), (3, 5)):
            for answered in (8, 0):
                rng = random.Random(f"{reply}{step}{answered}")
                rows = [encounter(rng, reply, step, answered) for _ in range(ENCOUNTERS)]
                s = [sum(r[i] for r in rows) for i in range(9)]
                print(f"{reply} s, {step} s, {answered}: {s[0]} of {s[1]}, {s[2]} of {s[3]}, "
                      f"{s[4]} of {s[5]}, {s[6]} of {ENCOUNTERS}, {s[7]} of {ENCOUNTERS}; {s[8]}, "
                      f"by encounter {sorted(Counter(r[8] for r in rows).items())}")
    rng = random.Random("control")
    rows = [encounter(rng, (0.5, 1.5), (5, 8), 8, True) for _ in range(ENCOUNTERS)]
    print(f"control: {sum(r[0] for r in rows)} of {sum(r[1] for r in rows)}")
