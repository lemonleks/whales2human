"""Compare entrants and common histories at matched current gaps. See near-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD, ar1, estimate, fmt
from common import FIXED, GATE, MAG
from direction import H
from turn import gain


FIRST, BLOCK, BLOCKS = 64456768, 1 << 20, 512
LIMIT = 1e-7
SHIFT = np.sqrt(3)*MAG[:, None]*np.array([1., 0., 0.])
NAMES = ("entrant", "common", "difference")


def check(a, b):
    if not np.allclose(a, b, atol=1e-12, rtol=0):
        raise ArithmeticError("conditional simulation check failed")


@cache
def projection():
    """Draw the two angle vectors first, then the remaining Gaussian variation."""
    length = 4*OLD
    l = np.zeros((2, length))
    l[0, :187], l[0, 375:437] = 1/187, -1/62
    l[1, 188:375], l[1, 438:] = 1/187, -1/62
    i = np.arange(length)
    r = H**abs(i[:, None]-i)
    k = l @ r @ l.T
    p = np.linalg.solve(k, l @ r).T
    q = np.eye(length) - p @ l
    check(l @ p, np.eye(2))
    check(q @ r @ q.T + p @ k @ p.T, r)
    return l, p, np.linalg.cholesky(k)


def angles(d):
    if d.shape != (len(d), 2, 3) or not np.isfinite(d).all():
        raise ValueError("invalid angle vectors")
    a, b = d[:, 0, None]+SHIFT, d[:, 1, None]+SHIFT
    norm = np.linalg.norm(a, axis=2)*np.linalg.norm(b, axis=2)
    if (norm <= 0).any() or not np.isfinite(norm).all():
        raise ValueError("invalid vector length")
    return np.clip((a*b).sum(axis=2)/norm, -1, 1)


def restore(d, u):
    l, p, _ = projection()
    if u.shape != (len(d), 4*OLD, 3) or d.shape != (len(d), 2, 3):
        raise ValueError("wrong history dimensions")
    x0 = ar1(u, H)
    x = x0 + p @ (d - l @ x0)
    check(l @ x, d)
    return x


def summarize(x):
    older, recent = x[:, :3*OLD], x[:, 3*OLD:]
    a, b = older.mean(axis=1), recent.mean(axis=1)
    # A constant shift cancels from each within-segment residual.
    energy = (((older-a[:, None])**2).sum(axis=(1, 2))
              + ((recent-b[:, None])**2).sum(axis=(1, 2)))
    scale = np.sqrt(energy/(12*OLD))
    if (scale <= 0).any() or not np.isfinite(scale).all():
        raise ValueError("invalid residual scale")
    delta = (a-b)[:, None]+SHIFT
    gap = np.sqrt((delta**2).mean(axis=2))/scale[:, None]
    state = np.stack((b, b+FIXED*delta[:, 1], x[:, -1]), axis=1)
    if not np.isfinite(gap).all() or not np.isfinite(state).all():
        raise ValueError("invalid gaps or continuation states")
    return gap, state


def combine(parts):
    return tuple(np.concatenate(column) for column in zip(*parts))


def block(first, size=BLOCK, batch=32768):
    _, _, chol = projection()
    screen = np.random.default_rng([5135, first, 25])
    residual = np.random.default_rng([5290, first, 25])
    counts = np.zeros(3, dtype=np.int64)
    parts = []
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        cosine = angles(d)
        passes = cosine < .5
        idx = np.flatnonzero(passes.all(axis=1))
        counts[:2] += passes.sum(axis=0)
        counts[2] += len(idx)
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)))
        gap, state = summarize(x)
        keep = gap[:, 1] >= GATE
        parts.append((first+i+idx[keep], gap[keep], cosine[idx[keep]], state[keep]))
    return counts, combine(parts)


def closest(probes, pool, g, ids):
    """For each distinct gap retain the lowest ID, including at the left edge."""
    order = pool[np.lexsort((ids[pool], g[pool]))]
    order = order[np.r_[True, np.diff(g[order]) != 0]]
    pos = np.searchsorted(g[order], g[probes])
    left = order[np.maximum(pos-1, 0)]
    right = order[np.minimum(pos, len(order)-1)]
    dl, dr = abs(g[probes]-g[left]), abs(g[probes]-g[right])
    return np.where((dl < dr) | ((dl == dr) & (ids[left] < ids[right])), left, right)


def match(ids, gap):
    if (gap.shape != (len(ids), 2) or not np.isfinite(gap).all()
            or (np.diff(ids) <= 0).any() or (gap[:, 1] < GATE).any()):
        raise ValueError("expected eligible histories in ID order")
    e, c = np.flatnonzero(gap[:, 0] < GATE), np.flatnonzero(gap[:, 0] >= GATE)
    if not len(e) or not len(c):
        raise ValueError("empty group")
    g = gap[:, 1]
    best = closest(e, c, g, ids)
    back = np.full(len(ids), -1)
    back[c] = closest(c, e, g, ids)
    mutual = back[best] == e
    keep = mutual & (abs(g[e]-g[best]) <= LIMIT)
    pairs = np.column_stack((e[keep], best[keep]))
    if len(pairs) < 2 or len(np.unique(pairs)) != 2*len(pairs):
        raise ValueError("too few pairs or reused history")
    return pairs, (len(e), len(c), mutual.sum())


def outcomes(state, first=FIRST, batch=4096):
    if state.shape != (len(state), 2, 3, 3):
        raise ValueError("expected two histories per pair")
    rng = np.random.default_rng([5143, first, 25])
    parts = []
    for i in range(0, len(state), batch):
        s = state[i:i+batch].reshape(-1, 3, 3)
        y = ar1(rng.standard_normal((len(s), NEW, 3)), H, s[:, 2])
        parts.append(np.stack([estimate(y-s[:, j, None]) for j in (0, 1)], axis=1))
    return np.concatenate(parts).reshape(-1, 2, 2)


def contrasts(mse):
    d = gain(mse)
    return np.stack((d[..., 0], d[..., 1], d[..., 0]-d[..., 1]), axis=-1)


def analyze(loss, draws=20000, first=FIRST):
    n = len(loss)
    if loss.shape != (n, 2, 2) or n < 2 or not np.isfinite(loss).all():
        raise ValueError("invalid matched losses")
    total = loss.sum(axis=0)
    omissions = contrasts((total-loss)/(n-1))
    rng = np.random.default_rng([5135, first, 90])
    rows = loss.reshape(n, 4)
    sums = np.empty((draws, 4))
    for i in range(draws):
        weights = np.bincount(rng.integers(n, size=n, dtype=np.int64), minlength=n)
        sums[i] = weights @ rows
    return contrasts(total/n), contrasts((sums/n).reshape(-1, 2, 2)), omissions

def records(path, ids, gap, cosine, estimates):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        print(*(f"{g}_{v}" for g in NAMES[:2]
                for v in ("id", "g45", "g50", "cos45", "cos50", "zero", "fixed")), file=f)
        for row, measurements in zip(ids, np.concatenate((gap, cosine, estimates), axis=2)):
            fields = []
            for key, values in zip(row, measurements):
                fields.append(str(key))
                fields.extend(f"{v:.15f}" for v in values)
            print(*fields, file=f)


def report(ids, g, loss):
    delta = g[:, 0]-g[:, 1]
    print("mean signed gap, median p95 max absolute",
          *(f"{v:.15f}" for v in (delta.mean(), *np.quantile(abs(delta), [.5, .95, 1]))))
    for j, name in enumerate(NAMES[:2]):
        save = loss[:, j, 1]-loss[:, j, 0]
        print(name, "gap quartiles", fmt(*np.quantile(g[:, j], [.25, .5, .75])))
        print(name, "RMSE zero fixed", fmt(*np.sqrt(loss[:, j].mean(axis=0))),
              "zero wins ties losses", (save > 0).sum(), (save == 0).sum(), (save < 0).sum())
        for kind, change in (("saving", save), ("cost", -save)):
            k = change.argmax()
            print(name, kind, (f"{ids[k, j]} {fmt(change[k])}" if change[k] > 0 else "none"))
    point, draws, omissions = analyze(loss)
    bounds = np.quantile(draws, [1/120, 119/120], axis=0)
    for j, name in enumerate(NAMES):
        out = omissions[:, j]
        k = abs(out-point[j]).argmax()
        print(name, "estimate limits", fmt(point[j], *bounds[:, j]),
              "omit range", fmt(out.min(), out.max()), "most influential pair", *ids[k])
    tight = abs(delta) <= LIMIT/2
    print("half limit pairs and difference", tight.sum(),
          fmt(contrasts(loss[tight].mean(axis=0))[2]) if tight.any() else "none")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path)
    path = parser.parse_args().records
    if path and path.exists():
        parser.error("choose a new records path")
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        counts, parts = zip(*pool.map(block, starts))
    ids, gap, cosine, state = combine(parts)
    del parts
    print("histories", BLOCK*BLOCKS, "angle .45 .50 both", *np.sum(counts, axis=0))
    pairs, (e, c, mutual) = match(ids, gap)
    n = len(pairs)
    print("eligible entrant common", e, c, "unmatched", e-n, c-n)
    print("reciprocal before limit", mutual, "retained", n)
    estimates = outcomes(state[pairs])
    report(ids[pairs], gap[pairs, 1], (estimates-H)**2)
    if path:
        records(path, ids[pairs], gap[pairs], cosine[pairs], estimates)


if __name__ == "__main__":
    main()
