"""Same-slope order control. One vector is one intact sequence, never a pooled encounter."""
from functools import lru_cache
from itertools import chain, permutations
from math import ceil, factorial

import numpy as np
from scipy.stats import beta, rankdata


def ranks(x):
    x = np.asarray(x)
    if x.ndim != 1 or not np.isfinite(x).all() or len(x) < 4:
        raise ValueError("need >=4 finite ordered values")
    return (2*rankdata(x) - len(x) - 1).astype(np.int64)


@lru_cache(None)
def indices(n):
    if not 1 <= n <= 10:
        raise ValueError("enumerate only pieces of length 1 to 10")
    it = chain.from_iterable(permutations(range(n)))
    return np.fromiter(it, np.int8, count=n*factorial(n)).reshape(-1, n)


@lru_cache(2)
def table(values):
    """Sort position permutations by integer slope. Tied order multiplicity is constant."""
    n = len(values)
    p = indices(n)
    dots = np.array(values, dtype=np.int16)[p] @ np.arange(n, dtype=np.int32)
    order = dots.argsort()
    return dots[order], p[order]


def choices(r, ends=False, paired=None):
    """Enumerate index arrays separately for each piece. Never rerank inside a piece."""
    n = len(r)
    if n > 1000:
        raise ValueError("short rank sequences only")
    pieces = 1 if n <= 10 else ceil(n/8)
    for j in np.array_split(np.arange(n), pieces):
        k = np.arange(len(j))
        order = j[r[j].argsort()]
        s, p = table(tuple(r[order]))
        lo, hi = s.searchsorted([r[j] @ k, r[j] @ k + 1])
        pool = order[p[lo:hi]]
        if ends:
            if j[0] == 0:
                pool = pool[r[pool[:, 0]] == r[0]]
            if j[-1] == n-1:
                pool = pool[r[pool[:, -1]] == r[-1]]
        if paired is not None:
            pool = pool[paired[pool] @ k == paired[j] @ k]
        yield pool


def neighbor(r):
    return (r[..., 1:] * r[..., :-1]).mean(-1)


def adjacency(r):
    return neighbor(r) / np.maximum((r*r).mean(-1), 1e-30)


def residual(x, scale=True):
    i = np.arange(x.shape[-1]) - (x.shape[-1]-1)/2
    q = x - (x*i).sum(-1, keepdims=True) / (i @ i) * i
    tiny = np.linalg.norm(q, axis=-1) <= 4*np.finfo(float).eps*np.linalg.norm(x, axis=-1)
    return np.where(tiny, 0., adjacency(q) if scale else neighbor(q))


def conditional(r, rng, draws, ends=False, paired=None):
    """Observed plus uniform draws, exact mean and the sampled rank vectors."""
    # Internal edge means and products of endpoint means across independent pieces.
    pools = list(choices(r, ends, paired))
    orders = np.vstack([np.arange(len(r)), np.hstack(
        [p[rng.integers(len(p), size=draws)] for p in pools])])
    variables = [r] if paired is None else [r, paired]
    scores = [adjacency(z[orders]) for z in variables]
    diff = scores[0] if paired is None else scores[0]-scores[1]
    expected = 0.
    for sign, z in zip((1, -1), variables):
        parts = [z[p] for p in pools]
        total = sum((a[:, 1:] * a[:, :-1]).sum(1).mean() for a in parts)
        total += sum(a[:, -1].mean()*b[:, 0].mean() for a, b in zip(parts, parts[1:]))
        expected += sign*total / ((len(r)-1)*max((z*z).mean(), 1e-30))
    return diff, expected, r[orders]


def tail(s):
    """Observation at index zero. Upper add-one p, one-sided 99% MC limit."""
    b = len(s)-1
    k = int((s[1:] >= s[0]-1e-12).sum())
    return (k+1)/(b+1), 1. if k == b else beta.ppf(.99, k+1, b-k)


def sphere(x, rng, draws):
    i = np.arange(len(x)) - (len(x)-1)/2
    line = x.mean() + (x @ i)/(i @ i)*i
    z = rng.normal(size=(draws, len(x)))
    z -= z.mean(1, keepdims=True)
    z -= (z*i).sum(1, keepdims=True)/(i @ i)*i
    return line + np.linalg.norm(x-line)*z/np.linalg.norm(z, axis=1, keepdims=True)
