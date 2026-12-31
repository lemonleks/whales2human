"""T-5051. Exact fixed-ray conflict counts from two integer calculations."""
from fractions import Fraction as F
from itertools import combinations
from math import lcm
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get
from ray_direct import masks


def independent(rows, v, acc):
    # Scale a+b (twice midpoint) and b-a by the SAME ticks per ms.
    d = lcm(*(x.denominator for _, a, b in rows for x in (a, b)))
    x = [int(d*(a+b)) for _, a, b in rows]
    y = [int(d*(b-a)) for _, a, b in rows]
    order = sorted(range(len(x)), key=x.__getitem__)
    rate = F(v, 750)
    acc_lag = F(1000*acc+v*v, 1000) / (750-F(v, 2))
    pair = {2: set(), 4: set()}
    triple = {2: set(), 4: set()}
    caps = {}
    for i, k in combinations(order, 2):
        span = x[k] - x[i]
        margin = 2*abs(y[k]-y[i]) - span*rate
        for r in pair:
            if margin > 2*r*d:
                pair[r].add(tuple(sorted((i, k))))
        if not span:
            continue
        # Integrate min(K*T*s, 2L) in normalized time s from 0 to 1.
        slope = acc_lag * F(span, 2000*d)
        turn = min(1, 2*rate/slope)
        half = (slope*turn*turn/2 + 2*rate*(1-turn))/2
        caps[i, k] = half.numerator, half.denominator
    for i, j, k in combinations(order, 3):
        h, g = x[j]-x[i], x[k]-x[j]
        if not h or not g:
            continue
        gap = abs(y[j]*(h+g)-y[i]*g-y[k]*h)
        u, w = caps[i, k]
        val = gap*w - u*h*g
        step = d*w*(h+g)
        if val > 2*step:
            e = tuple(sorted((i, j, k)))
            triple[2].add(e)
            if val > 4*step:
                triple[4].add(e)
    return pair, triple


def score(api, edges, test):
    minimal = api['prune'](edges)
    # Try taking the predeclared vertex. Refusing it would force every
    # distinct pair neighbor. This avoids branching on a large star.
    if test is not None:
        neighbors = sum(len(e) == 2 and test in e for e in minimal)
        rest = {e for e in minimal if test not in e}
        best = api['solve'](rest)[0]
        if neighbors > 1+len(best) or (test,) in minimal:
            assert all(test in e or not set(e).isdisjoint(best) for e in edges)
            return str(1+len(best))+"*"
    best, required, _ = api['solve'](minimal)
    assert all(not set(e).isdisjoint(best) for e in edges)
    return str(len(best)) + ("*" if test in required else "")


def run(root):
    check = runpy.run_path(str(root/'experiments/ray-curvature/check.py'))
    check['tests']()
    api = check['ex']
    print("panel pairs series | V5 mu0.5,1 V10 mu0.5,1 | speed/both pair then series | * forced")
    for name, rows, _, _ in get(root):
        series = [key[::2] for key, _, _ in rows]
        out = {}
        for v, a in ((5, 2), (10, 10)):
            pairs, triples = api['enumerate_conflicts'](rows, v, a)
            p, t = independent(rows, v, a)
            for r in (2, 4):
                assert p[r] == set(pairs[r]) and t[r] == set(triples[r])
            print(name, v, "raw pairs/triples", *(f"{len(p[r])}/{len(t[r])}" for r in (2, 4)), flush=True)
            for label, keep in masks(name, rows):
                present = set(keep)
                goods = out.setdefault(label, [len(keep), len({series[i] for i in keep})])
                test = 13 if len(rows) == 237 and 13 in present else None
                for r in (2, 4):
                    speed = {e for e in p[r] if present.issuperset(e)}
                    both = speed | {e for e in t[r] if present.issuperset(e)}
                    numbers = [score(api, family, test) for family in (speed, both)]
                    if name in ("first", "original") and v == 5 and r == 2:
                        assert numbers[1] == ("3" if name == "first" else "10")
                    unit = series[test] if test is not None else None
                    numbers += [score(api, api['collapse'](family, series), unit)
                                for family in (speed, both)]
                    goods.append("/".join(numbers))
        for label, vals in out.items():
            print(label, *vals, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
