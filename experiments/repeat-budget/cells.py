"""Integer outer bounds. The rates and edges of each fitted grid are inputs."""
from bisect import bisect_left, bisect_right
from decimal import Decimal, localcontext
from functools import lru_cache

import numpy as np

U = 1 << 192
H = U*U
S = 10**14
B = 10**9


def up(x, y):
    return -(-x//y)


def exact(x):
    a, b = float(x).as_integer_ratio()
    assert a >= 0 and U % b == 0
    return a*(U//b)


def tick(x, upper):
    a, b = x.as_integer_ratio()
    return up(a*U, b) if upper else a*U//b


@lru_cache(32768)
def cdf(h):
    """Scale by 2^-16, evaluate an alternating series and square back."""
    assert 0 <= h <= 10000*H
    if not h:
        return 0, 0
    s = 10**32
    x = h*s//(H << 16)
    a = y = s
    for i in range(1, 19):
        a = -(a*x//(i*s))
        y += a
    assert 0 <= y <= s
    for _ in range(16):
        y = y*y//s
    v = (s-y)*S//s
    return max(0, v-1), min(S, v+2)


@lru_cache(65536)
def threshold(p, n, upper):
    assert 0 < p < S*n
    with localcontext() as ctx:
        ctx.prec = 60
        a = -(Decimal(n*S-p)/(n*S)).ln()
        return int(a*10**30 + (2 if upper else -1))*H//10**30


class Clocks:
    def __init__(self, grid):
        self.t = t = list(map(exact, grid[0]))
        assert t[0] == 0 and t[-1] == 15*U and all(a < b for a, b in zip(t, t[1:]))
        self.r, self.h = [], []
        for rates in grid[1]:
            r = list(map(exact, rates))
            h = [0]
            for a, b, q in zip(t[:-1], t[1:], r, strict=True):
                h.append(h[-1]+(b-a)*q)
            self.r.append(r)
            self.h.append(h)

    def g(self, x):
        i = max(0, bisect_left(self.t, x)-1)
        assert 0 <= x <= self.t[-1]
        return cdf(self.h[1][i]+(x-self.t[i])*self.r[1][i])

    def edge(self, p, n, high):
        x = threshold(p, n, high)
        h = self.h[0]
        if x >= h[-1]:
            return self.t[-1]
        i = (bisect_right if high else bisect_left)(h, x)-1
        assert 0 <= i and self.r[0][i] > 0
        return self.t[i] + (up if high else int.__floordiv__)(x-h[i], self.r[0][i])


class Outer:
    """A · M <= n b. Static objective V · M/n. Repeat objective Q · D/n."""
    def __init__(self, n):
        self.n = n
        self.A = np.zeros((4, n, n+1), dtype=np.int64)
        self.V, self.Q = np.zeros((2, n, n+1), dtype=np.int64)

    def add(self, grid, window, cue, winner):
        z, n = Clocks(grid), self.n
        w, W = cdf(z.h[0][-1])
        c, C = cdf(z.h[1][-1])
        assert min(w, c) > 0 and max(W, C) < S
        d, D = S*(w+c)-w*c, S*(W+C)-W*C
        # Prefix differences for cells j < j_max.
        a, b = tick(window[0], False), tick(window[1], True)
        if winner is not None:
            solo, both = c*(S-W)*B//D, w*c*B//D
            solo_hi, both_hi = up(C*(S-w)*B, d), up(W*C*B, d)
            low, high = self.A[1-cue], self.A[3-cue]
            low[:, 0] += solo + both
            high[:, 0] -= solo_hi + both_hi
        left = 0
        for i in range(n):
            right = z.edge((i+1)*W, n, True) if i+1 < n else 15*U
            assert left <= right
            if winner is not None:
                # A tie may go either way. Even the touching cells are free.
                sure = max(0, (z.g(left)[0]*n-1)//C)
                maybe = min(n, z.g(right)[1]*n//c + 1)
                assert sure <= maybe
                low[i, sure] -= both
                high[i, maybe] += both_hi
            x, y = max(a, left), min(b, right)
            if x <= y:
                g, G = z.g(x+U)[0], z.g(y+U)[1]
                assert 0 <= g <= G <= C
                # Earliest full column above the latest possible cutoff.
                j = min(n, up(G*n, c))
                self.Q[i, j] += up(W*(S-g)*B, S*S)
                # Allow C to be absent, or start later in any intersecting cell.
                self.V[i, 0] += up(W*(S-c)*B, S*S)
                k = max(0, (g*n-1)//C)
                self.V[i, k] += up(W*C*B, S*S)
            if i+1 < n:
                left = z.edge((i+1)*w, n, False)

    def finish(self, tally):
        self.A = self.A[:, :, :-1].cumsum(axis=-1)
        self.V = self.V[:, :-1].cumsum(axis=-1)
        target = B*np.array([tally[k] for k in ("joinedC", "plainC")], dtype=np.int64)
        err = (B//10**6)*np.array([tally[k] for k in ("joined", "plain")], dtype=np.int64)
        self.b = np.r_[target+err, -target+err]
        assert np.all(self.A[:2] <= -self.A[2:])
        return self
