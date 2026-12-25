"""After the test of plan.md: what rule A is made of, and what it sees when two listeners exchange their roles.

    python3 -I after.py DIR            DIR is experiments/slow-listeners. Twenty seconds

Everything here was looked at after 2022 and 2024 were scored. Nothing is a rule of the plan and nothing is a verdict.

The split. At one beginning the listeners change by d1, d2, ... active steps. G is the sum of |d|, N is |d1 + d2 + ...|,
the change that stays in their sum, and C = G - N is the change that cancels inside the beginning: one listener up
while another is down. A is G across the onset minus G a minute earlier, so A = N + C with the cases of A below both.

The exchange. In tables with the bouts moved to other recordings, at a beginning with a pair of listeners 30 degrees
apart or more, one pair is drawn and with a given chance the two listeners exchange their minute after the onset.
The sum of the two does not change in any step, so the mean of T-2038 cannot see it. This is the case that the page of
T-2038 names: one whale stops while another begins. The order of the draws: rotations as in ways.py, random.Random(20000
+ seed), beginnings by recording name and onset; where there is a pair, first random(), then randrange(pairs) over the
pairs in the order of the listeners table. The pair exchanges when random() is below the chance.

"Called" is the "more change" of ways.py and nothing else: the week interval above 0, every score with one week left
out above 0, and the score above the 488th of the 500 scores of rotations 500 to 999, with 200 cases in 12 weeks.
For C the same rule is read on C. The split, the exchange and the count of changed cases follow a note written for the
owner by ChatGPT after the test, with a program of its own. The rule on C and the last table are ours."""
import random
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ways as W

K = W.K
KEYS = ("A", "N", "C")
RATES = (10, 20, 30, 50, 100)


def sums(L, R):
    """For every recording and onset step: earlier, before and after of each listener, in active steps"""
    out = {}
    for name, ls in L.items():
        on = [[c >= W.ACTIVE for c in s] for _, s in ls]
        out[name] = {i: [tuple(map(sum, W.minutes(o, i))) for o in on] for i in range(W.FIRST, R[name] // 5 + 1) if W.fits(i, R[name])}
    return out


def pairs(L):
    return {name: [(u, v) for u in range(len(ls)) for v in range(u + 1, len(ls)) if W.away(ls[u][0], ls[v][0]) >= W.APART * 10] for name, ls in L.items()}


def split(cases):
    """A, N and C of one beginning, as whole numbers of steps"""
    g = sum(abs(b - a) - abs(a - e) for e, a, b in cases)
    n = abs(sum(b - a for e, a, b in cases)) - abs(sum(a - e for e, a, b in cases))
    return {"A": g, "N": n, "C": g - n}


def events(R, B, L, T):
    """Week and the listeners of every beginning that has one, in the order of ways.beginnings"""
    return [(W.week(name), name, T[name][i]) for name, i, _, _ in W.beginnings(R, B) if name in L]


def weekly(rows):
    """rows: week and the split of a beginning with its number of cases. Per key the sums of the weeks, and the cases."""
    weeks = sorted({w for w, _, _ in rows})
    tot = {k: [sum(s[k] for w, s, _ in rows if w == u) for u in weeks] for k in KEYS}
    return tot, sum(m for _, _, m in rows), len(weeks), [sum(m for w, _, m in rows if w == u) for u in weeks]


def draws(n):
    if n not in W.DRAWS:                                                  # the draws of ways.interval
        rng = random.Random(0)
        W.DRAWS[n] = [[rng.randrange(n) for _ in range(n)] for _ in range(W.REPS)]
    return W.DRAWS[n]


def called(v, cases, weeks, top):
    """The "more change" of ways.verdict for sums v of the weeks. The 101st of 4000 sorted draws is above 0 when at most 100 draws are not."""
    total = sum(v)
    if cases < W.LEAST[0] or weeks < W.LEAST[1]:
        return None
    if Q(total, cases * K) <= top or any(total - x <= 0 for x in v):
        return False
    below = 0
    for pick in draws(weeks):
        below += sum(v[k] for k in pick) <= 0
        if below > 100:
            return False
    return True


def ends(v, m, per=K):
    """95% interval of whole weeks for sums v and cases m of the weeks, as ways.interval"""
    d = sorted((sum(v[k] for k in pick) / sum(m[k] for k in pick) for pick in draws(len(v))))
    k = int(0.025 * W.REPS)
    return d[k] / per, d[W.REPS - 1 - k] / per


def describe(folder, seasons):
    R, S, B, L = W.read(folder, seasons)
    T = sums(L, R)
    ev = events(R, B, L, T)
    rows = [(w, split(c), len(c)) for w, _, c in ev]
    tot, cases, weeks, m = weekly(rows)
    null = {k: [] for k in KEYS}
    for seed in range(W.NULLS):
        r = [(w, split(c), len(c)) for w, _, c in events(R, W.rotated(R, S, B, seed), L, T)]
        for k in KEYS:
            null[k].append(sum(s[k] for _, s, _ in r) / sum(n for _, _, n in r) / K)
    multi = [c for _, _, c in ev if len(c) > 1]
    mixed = lambda c, f: min(f(x) for x in c) < 0 < max(f(x) for x in c)
    g = [sum(abs(a - e) for c in ev for e, a, b in c[2]), sum(abs(b - a) for c in ev for e, a, b in c[2])]
    n = [sum(abs(sum(a - e for e, a, b in c[2])) for c in ev), sum(abs(sum(b - a for e, a, b in c[2])) for c in ev)]
    print(f"\n{'+'.join(seasons)}: {cases} cases at {len(ev)} beginnings in {weeks} weeks, {len(multi)} beginnings with two listeners or more")
    print(f"  all change, steps: {g[0]} a minute earlier, {g[1]} across the onset")
    print(f"  staying in the sum: {n[0]}, {n[1]}. Cancelling inside a beginning: {g[0] - n[0]}, {g[1] - n[1]}")
    print(f"  beginnings where listeners change opposite ways: {sum(mixed(c, lambda x: x[1] - x[0]) for c in multi)} a minute earlier, "
          f"{sum(mixed(c, lambda x: x[2] - x[1]) for c in multi)} across the onset, "
          f"{sum(mixed(c, lambda x: x[1] - x[0]) and mixed(c, lambda x: x[2] - x[1]) for c in multi)} both")
    print("  score, 95% of whole weeks, and 95% of the scores of 500 rotations")
    for k, name in (("A", "A, whole"), ("N", "N, staying in the sum"), ("C", "C, cancelling")):
        low, high = ends(tot[k], m)
        print(f"  {name:24s} {sum(tot[k]) / cases / K:+.5f}  [{low:+.5f}, {high:+.5f}]   rotations [{W.middle(null[k])[0]:+.5f}, {W.middle(null[k])[1]:+.5f}], mean {W.mean(null[k]):+.5f}")
    return {k: Q(sum(tot[k]), cases * K) for k in KEYS}


def stress(folder, seasons, seen):
    R, S, B, L = W.read(folder, seasons)
    T, P = sums(L, R), pairs(L)
    ref = {k: [] for k in KEYS}
    for seed in range(W.NULLS, 2 * W.NULLS):
        r = [(split(c), len(c)) for _, _, c in events(R, W.rotated(R, S, B, seed), L, T)]
        for k in KEYS:
            ref[k].append(Q(sum(s[k] for s, _ in r), sum(n for _, n in r) * K))
    top = {k: W.middle(ref[k])[1] for k in KEYS}
    rot = [events(R, W.rotated(R, S, B, seed), L, T) for seed in range(W.NULLS)]

    def run(how, rate, trials):
        """Calls of A and C, their mean scores, the share of cases with another number of active steps, trials at or below the score seen"""
        calls, score, low = {k: 0 for k in KEYS}, {k: [] for k in KEYS}, {k: 0 for k in KEYS}
        changed = cases_all = 0
        for seed in range(trials):
            rng = random.Random((10000 if how == "extreme" else 20000) + seed)
            rows = []
            for w, name, cases in rot[seed]:
                new = list(cases)
                if how == "extreme":                                      # the plant of ways.py: silent or active in all twelve steps
                    for j, (e, a, b) in enumerate(cases):
                        r = rng.random()
                        new[j] = (e, a, b if r >= Q(rate, 100) else 0 if r < Q(rate, 200) else K)
                elif how == "swap" and P[name]:
                    r = rng.random()
                    u, v = P[name][rng.randrange(len(P[name]))]
                    if r < rate / 100:
                        new[u], new[v] = cases[u][:2] + cases[v][2:], cases[v][:2] + cases[u][2:]
                changed += sum(x != y for x, y in zip(cases, new))
                rows.append((w, split(new), len(new)))
            tot, m, weeks, _ = weekly(rows)
            cases_all += m
            for k in KEYS:
                s = Q(sum(tot[k]), m * K)
                score[k].append(s)
                calls[k] += bool(called(tot[k], m, weeks, top[k]))
                low[k] += s <= seen[k]
        return calls, {k: float(W.mean(score[k])) for k in KEYS}, changed / cases_all, low

    print(f"\n{'+'.join(seasons)} with the bouts moved to other recordings. Called: the 'more change' of ways.py, read on A and on C")
    c, s, _, low = run(None, 0, W.NULLS)
    print(f"  nothing put in, 500 rotations: A called {c['A']}, C called {c['C']}. Mean A {s['A']:+.5f}, N {s['N']:+.5f}, C {s['C']:+.5f}")
    print(f"     at or below the score of the test: A {low['A']} of 500, C {low['C']} of 500")
    print("  100 rotations each. Cases: share whose number of active steps after the onset changed")
    for how, rates in (("extreme", (10, 20)), ("swap", RATES)):
        for rate in rates:
            c, s, share, _ = run(how, rate, 100)
            what = f"silent or fully active, {rate}% of listeners" if how == "extreme" else f"exchange at {rate}% of beginnings with a pair"
            print(f"  {what:46s} cases {share:6.2%}   A {s['A']:+.5f} called {c['A']:3d}   C {s['C']:+.5f} called {c['C']:3d}   N {s['N']:+.5f}")
    print("  500 rotations each: in how many is the score at or below the score of the test (A %+.5f, C %+.5f)" % (float(seen["A"]), float(seen["C"])))
    for rate in RATES:
        c, s, _, low = run("swap", rate, W.NULLS)
        print(f"  exchange at {rate:3d}% of beginnings with a pair:  A {low['A']:3d} of 500   C {low['C']:3d} of 500     called in 500: A {c['A']}, C {c['C']}")


if __name__ == "__main__":
    folder = sys.argv[1]
    describe(folder, ["2023"])
    stress(folder, ["2022", "2024"], describe(folder, ["2022", "2024"]))
