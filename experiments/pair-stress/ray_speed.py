"""T-5051. Exact infima over all one-per-list omissions, with one free clock rate."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from random import Random
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get
from ray_direct import masks


def refine(boxes, A, B, w, r, s):
    # Each rectangular cell contains omission choices [i,k) x [j,l).
    # A post-deletion rank t reads the original rank t + (omission <= t).
    def ranges(x, i, k):
        cuts = [i] + [v for v in (r+1, s+1) if i < v < k] + [k]
        for u, v in zip(cuts, cuts[1:]):
            yield u, v, x[s + (u <= s)] - x[r + (u <= r)]
    for i, k, j, l, p, q in boxes:
        for (a, b, x), (c, d, y) in product(ranges(A, i, k), ranges(B, j, l)):
            yield a, b, c, d, max(p, F(x-w, y+w)), max(q, F(y-w, x+w))


def optimize(api, A, B, w):
    assert len(A) == len(B) and len(A) >= 3
    assert all(y-x > w for seq in (A, B) for x, y in zip(seq, seq[1:]))
    score = api["score"]
    n = len(A)
    profile = api["profile"]
    p, q, u, v = profile(A, B, w)
    plain = [(score(p, q, free), -1, -1, u, v) for free in (True, False)]
    best = plain.copy()
    boxes = [(0, n, 0, n, F(0), F(0))]
    active = set()
    while boxes:
        # A cell may beat either incumbent, using the first cell rank for ties.
        choices, todo = [], []
        for cell in boxes:
            i, k, j, l, p, q = cell
            for idx in (0, 1):
                lower = score(p, q, idx == 0), i, j
                if lower < best[idx][:3]:
                    choices.append(lower)
                    todo.append(cell)
                    break
        if not todo:
            break
        _, a, b = min(choices)
        p, q, u, v = profile(A[:a]+A[a+1:], B[:b]+B[b+1:], w)
        for idx in (0, 1):
            candidate = score(p, q, idx == 0), a, b, u, v
            if candidate[:3] < best[idx][:3]:
                best[idx] = candidate
        # A new extremal constraint is necessary unless the selected cell
        # has already attained its exact score for both objectives.
        for edge in (u, v):
            if edge not in active:
                active.add(edge)
                todo = list(refine(todo, A, B, w, *edge))
        boxes = todo
    return plain, best


def verify(A, B, w, entry, free):
    # Recompute extrema on all increments without the profile routine.
    k2, a, b, u, v = entry
    left = [x for i, x in enumerate(A) if i != a]
    right = [x for j, x in enumerate(B) if j != b]
    def ratio(X, Y, i, j):
        return F(X[j]-X[i]-w, Y[j]-Y[i]+w)
    p, q = ratio(left, right, *u), ratio(right, left, *v)
    for i, j in combinations(range(len(left)), 2):
        x, y = left[j]-left[i], right[j]-right[i]
        assert (x-w)*p.denominator <= (y+w)*p.numerator
        assert (y-w)*q.denominator <= (x+w)*q.numerator
    assert k2 == (max(1, p*q) if free else max(1, p*p, q*q))


def tiny(api):
    rng = Random(5051)
    for _ in range(80):
        n = rng.randint(4, 9)
        A, B = [[11*i+rng.randrange(6) for i in range(n)] for _ in range(2)]
        w = rng.choice((1, 2))
        plain, best = optimize(api, A, B, w)
        for idx, (free, uncut, minimum) in enumerate(api["result"](A, B, w)):
            assert uncut == plain[idx][:3] and minimum == best[idx][:3]
    print("80 exact omission grids checked for free and fixed rate")


def run(root):
    api = runpy.run_path(str(root/'experiments/clock-free-ray/speed.py'))
    tiny(api)
    print("panel | mu0.5 free,fixed, mu1 free,fixed | uncut/one-loss(missing A,B ranks)")
    for name, rows, _, _ in get(root):
        for label, keep in masks(name, rows):
            A, B, d, _, _ = api['lists']([rows[i] for i in keep])
            fields = []
            for w in (d, 2*d):
                plain, best = optimize(api, A, B, w)
                if "--grid" in sys.argv and len(A) == 237 and w == d:
                    for k, (_, raw, optimum) in enumerate(api["result"](A, B, w)):
                        assert (plain[k][:3], best[k][:3]) == (raw, optimum)
                for k in (0, 1):
                    for trial in (plain[k], best[k]):
                        verify(A, B, w, trial, k == 0)
                        if "--details" in sys.argv:
                            print(label, w//d, "free" if k == 0 else "fixed", *trial)
                    val, i, j, _, _ = best[k]
                    v = api['speed'](val)
                    assert (val > F(151, 149)**4) == (float(v) > 10)
                    if name == "original" and w == d and k == 0:
                        assert v == "20.591"
                    fields.append(f"{api['speed'](plain[k][0])}/{v}({i},{j})")
            print(label, *fields, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
