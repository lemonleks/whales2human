"""Checks chosen after the score. python after.py CODAS.csv DIR... [tries]"""
import collections
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limit as L  # noqa: E402

JOIN = {"2015-04-01": "2015-03-31", "2015-04-10": "2015-04-07", "2016-05-13": "2016-05-12"}


def both(tags, act, calls=None):
    return [L.ratio(L.table(tags, act, L.WINDOW[act], calls, spell=s)) for s in (False, True)]


def around(tags, act, w, own=False, calls=None, plant=0, rng=None, text=True):
    """first call after 120 s without a listed call of anybody: acts in the w seconds after it and before it"""
    day, use = collections.defaultdict(lambda: np.zeros(2)), 0
    for t in tags:
        if act not in t["acts"]:
            continue
        risk, ev, _ = t["acts"][act]
        every = sorted([(a, a + b, o) for a, b, o, *_ in t["codas"]])
        if calls is not None:
            every = [(c, c, own) for c in calls[t["tag"]]]
            m = t["acts"][act][2].max() + 1
            kind = t["acts"][act][2]
            rate = (np.bincount(kind[risk & ev], minlength=m) / np.maximum(np.bincount(kind[risk], minlength=m), 1))[kind]
        for i, (a, b, o) in enumerate(every):
            if o != own or (i and a - max(x[1] for x in every[:i]) < 120):
                continue
            lo, hi = int(a), int(b) + 1
            if lo - w < t["start"] + 10 or hi + w >= t["n"]:
                continue
            use += 1
            new = 0 if calls is None else (risk[hi:hi + w] & (rng.random(w) < plant * rate[hi:hi + w])).sum()
            day[t["date"]] += (ev & risk)[hi:hi + w].sum() + new, (ev & risk)[lo - w:lo].sum()
    v = np.array(list(day.values()))
    a, b = v.sum(0)
    est = lambda x: np.log((x[:, 0].sum() + .5) / (x[:, 1].sum() + .5))
    jack, g = np.array([est(np.delete(v, i, 0)) for i in range(len(v))]), len(v)
    half = student.ppf(.975, g - 1) * np.sqrt((g - 1) / g * ((jack - jack.mean()) ** 2).sum())
    if not text:
        return np.exp(est(v) - half), np.exp(est(v) + half)
    return f"{use} calls, {g} dates: {a:.0f} acts after, {b:.0f} before, ratio {np.exp(est(v)):.2f} ({np.exp(est(v) - half):.2f} to {np.exp(est(v) + half):.2f})"


def short_mood(tags, act, tries, reach, seed=3):
    """nobody answers, but acts are 3 times as frequent for `reach` seconds before and after calls: how often is a rise 'shown'?"""
    rng, hit = np.random.default_rng(seed), 0
    for _ in range(tries):
        calls = [L.move(t, rng) for t in tags]
        extra = []
        for t, c in zip(tags, calls):
            risk, ev, kind = t["acts"][act]
            n = t["n"]
            m = kind.max() + 1
            rate = np.bincount(kind[risk & ev], minlength=m) / np.maximum(np.bincount(kind[risk], minlength=m), 1)
            near = L.after(c, n, reach) | L.after(n - 1 - c, n, reach)[::-1]
            extra.append((near & risk & (rng.random(n) < 2 * rate[kind]), np.zeros(n, bool)))
        r = [L.ratio(L.table(tags, act, L.WINDOW[act], calls, spell=s, extra=extra)) for s in (False, True)]
        hit += min(x["low"] for x in r) > 1
    return hit / tries


def main():
    rest = sys.argv[2:]
    tries = int(rest.pop()) if rest[-1].isdigit() else 100
    tags = L.load(sys.argv[1], rest)
    print("1. In plain numbers: acts begun after calls, per 100 windows, and in like moments of the day without a call")
    for act in L.ACTS:
        w = L.WINDOW[act]
        rows = L.table(tags, act, w)
        e, seen = sum(r[1] for r in rows), sum(r[3] for r in rows)
        other = sum(r[1] * r[4] / r[2] for r in rows)
        top = chi2.ppf(.975, 2 * (seen + 1)) / 2
        print(f"  {act}: {seen} in {e / 60:.0f} min at risk = {100 * seen * w / e:.1f} per 100 windows of {w} s (at most {100 * top * w / e:.1f} by chance alone, acts independent); like moments {100 * other * w / e:.1f}")
    print("2. The first call after 120 s without any listed call: the same act just after and just before it")
    for act in ("turns sharply", "swims harder"):
        for w in (10, 30, 60):
            print(f"  {act}, {w} s, another whale's call: {around(tags, act, w)}")
        print(f"  {act}, 30 s, the whale's own call: {around(tags, act, 30, True)}")
    print("3. Calls of a companion that only its own tag lists are added")
    more = [np.sort(np.r_[t["calls"], t["unlisted"]]) for t in tags]
    for act in L.ACTS:
        a, b = both(tags, act, more)
        print(f"  {act}: day {L.show(a)}; spell {L.show(b)}")
    print("4. Dates up to three days apart are one unit")
    joined = [dict(t, date=JOIN.get(t["date"], t["date"])) for t in tags]
    for act in L.ACTS:
        a, b = both(joined, act)
        print(f"  {act}: day {L.show(a)}; spell {L.show(b)}")
    print("5. Moments in which the listener itself had called in the last window or would in the next are left out")
    for act in L.ACTS:
        quiet, w = [], L.WINDOW[act]
        for t in tags:
            mine = np.array([a + b for a, b, o, *_ in t["codas"] if o] or [-10 ** 6], float)
            loud = L.after(mine, t["n"], w) | L.after(t["n"] - 1 - mine, t["n"], w)[::-1]
            quiet.append(dict(t, acts={k: (v[0] & ~loud, v[1], v[2]) for k, v in t["acts"].items()}))
        a, b = both(quiet, act)
        print(f"  {act}: day {L.show(a)}; spell {L.show(b)}")
    print("   goes down, own calls in the last 120 s only left out; and the same act after the whale's own call with no other whale's call")
    past, alone = [], []
    for t in tags:
        mine = np.array([a + b for a, b, o, *_ in t["codas"] if o], float)
        loud, heard, v = L.after(mine, t["n"], 120), L.after(np.r_[t["calls"], t["unlisted"]], t["n"], 120), t["acts"]["goes down"]
        past.append(dict(t, acts={"goes down": (v[0] & ~loud, v[1], v[2])}))
        alone.append(dict(t, acts={"goes down": (v[0] & ~heard, v[1], v[2])}, unlisted=[]))
    r = L.table(past, "goes down", 120)
    print(f"  listener silent for 120 s: {L.show(L.ratio(r))}, {sum(x[1] for x in r) / 60:.0f} min after calls")
    own = [np.array([a + b for a, b, o, *_ in t["codas"] if o], float) for t in tags]
    r = L.table(alone, "goes down", 120, own)
    print(f"  after its own call alone:  {L.show(L.ratio(r))}, {sum(x[1] for x in r) / 60:.0f} min after calls")
    print("6. Going down, by the depth of the listener")
    for name, k in (("0 to 2 m", 0), ("2 to 10 m", 1)):
        part = [dict(t, acts={"goes down": (t["acts"]["goes down"][0] & (t["acts"]["goes down"][2] % 2 == k),) + t["acts"]["goes down"][1:]}) for t in tags]
        print(f"  {name}: {L.show(L.ratio(L.table(part, 'goes down', 120)))}, {sum(r[1] for r in L.table(part, 'goes down', 120)) / 60:.0f} min after calls")
    print("7. The time before a call, against like moments of the spell")
    for act in L.ACTS:
        print(f"  {act}: {L.show(L.ratio(L.table(tags, act, L.WINDOW[act], mirror=True, spell=True)))}")
    print("8. Nobody answers, but acts are 3 times as frequent just before and after calls: how often is a rise 'shown'?")
    for act in ("turns sharply", "swims harder"):
        for reach in (30, 60, 120):
            print(f"  {act}, within {reach} s of a call: {short_mood(tags, act, tries, reach):.0%} of {tries}")
    print("9. Is check 2 to be trusted? Calls at false times, 30 s, 'after' made this many times as frequent: interval holds it, lies below it, lies above 1")
    for act in ("turns sharply", "swims harder"):
        for size in (1, 2):
            rng, g = np.random.default_rng(5), []
            for _ in range(tries * 2):
                calls = {t["tag"]: L.move(t, rng) for t in tags}
                g.append(around(tags, act, 30, False, calls, size - 1, rng, False))
            g = np.array(g)
            print(f"  {act}, {size}: holds {np.mean((g[:, 0] <= size) & (g[:, 1] >= size)):.0%}, below {np.mean(g[:, 1] < size):.0%}, above 1 {np.mean(g[:, 0] > 1):.0%}, middle upper limit {np.median(g[:, 1]):.2f}")


if __name__ == "__main__":
    main()
