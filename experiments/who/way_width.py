"""Do the two planned scores of way.py stay clear of 0 when few weeks carry the weight? After the score, no vote.    python3 way_width.py

Intervals made by drawing whole weeks miss the truth too often if a few weeks weigh most, as @cheack showed in #2716. The rule is from there, own code.
A made-up world keeps the real weeks and weights and gives every week a value with truth 0. Six kinds of worlds: heavy weeks as wild as light ones, half
as in between, or more exact, each with a bell or a skewed shape. The arms of the drawn interval are multiplied by the smallest number that holds the truth
in 95% of the worst kind, the middle one of nine sets of worlds. A second way without an interval: the sum of every week gets a random sign, and p is
how often the score is then as far from 0. Worth: the number of equal weeks that weigh as much."""
import numpy as np

import way

INSIDE, ENTRANCE = ["georges2022", "georges2023", "georges2024", "jordan2023", "wilkinson2024", "basin2023"], ["2023", "2024"]
WORLDS, DRAWS, SEEDS = 4000, 2000, 9


def worlds(w, rng):
    light = np.minimum(w.mean() / w, 100)
    for skewed in (False, True):
        for own in (1, .5, 0):
            e = rng.normal(size=(WORLDS, len(w)))
            if skewed:
                e = (e * (.4 * e + np.sqrt(.84) * rng.normal(size=e.shape)) - .4) / np.sqrt(1.16)
            yield e * np.sqrt(own + (1 - own) * light / light.mean())


def reach(v, w):
    """1 if the truth lies at the end of the drawn interval, 2 if twice as far from the mean"""
    k = np.random.default_rng(6).multinomial(len(w), np.full(len(w), 1 / len(w)), size=DRAWS) * w
    m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ (k / k.sum(1, keepdims=True)).T, [2.5, 97.5], axis=1)
    return np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12))


def flip(n, reps=400000):
    rng, c, s = np.random.default_rng(0), 0, abs(n.sum()) - 1e-12
    for _ in range(reps // 10000):
        c += (abs(rng.choice([-1., 1.], (10000, len(n))) @ n) >= s).sum()
    return c / reps


if __name__ == "__main__":
    for lab, names in (("inside the Gulf", INSIDE), ("entrance", ENTRANCE), ("both places, put together after the scores", ENTRANCE + INSIDE)):
        D = [way.load(n) for n in names]
        R = [way.W.relate(d) for d in D]
        print(lab)
        for apart in (0, 12):
            T, week = way.rows(D, way.strict(D, R, apart=apart))
            for who, c in (("its own earlier course", 1), ("another whale's", 2)):
                m = np.isfinite(T[:, c])
                if apart and c == 1:
                    continue
                v, (lo, hi), k = way.alike(T[m, 0], T[m, c], week[m])
                g = np.unique(week[m], return_inverse=True)[1]
                n, w = np.bincount(g, T[m, 0] * T[m, c]), np.bincount(g, abs(T[m, 0] * T[m, c]))
                n, w = n[w > 0], w[w > 0]
                f = sorted(max(np.quantile(reach(x, w), .95) for x in worlds(w, np.random.default_rng(s))) for s in range(SEEDS))
                a, b = v - f[SEEDS // 2] * (v - lo), v + f[SEEDS // 2] * (hi - v)
                edge = [v - x * (v - lo) > 0 for x in f]
                print(f"  {who + (', 12 degrees away or more' if apart else ''):42s} {v:+.3f}  drawn ({lo:+.3f} to {hi:+.3f})  {k} weeks worth {w.sum() ** 2 / (w ** 2).sum():.1f}  arms x{f[SEEDS // 2]:.2f} ({f[0]:.2f} to {f[-1]:.2f}): "
                      f"({a:+.3f} to {b:+.3f}) {'CLEAR' if all(edge) else 'AT THE EDGE' if any(edge) else 'reaches 0'}  random signs p {flip(n):.4f}", flush=True)
