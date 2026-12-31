"""Synthetic peak polarity experiment. See pulse-sign-plan.md for the fixed design."""
import argparse
from contextlib import contextmanager
import hashlib
from multiprocessing import Pool
import os
from pathlib import Path
import sys
from unittest.mock import patch

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.fft import rfft
import echo_free
import phase_probe as pp
import steer

PANELS = ("N", "V")
ARMS = ("free", "double")
BLOCKS = {"cal": (8300000, 2000), "dev": (8310000, 1000), "check": (8320000, 2000)}
TOL = 1e-6


@contextmanager
def sampling(k):
    if k == 0:
        yield
        return
    factor = np.exp(2j*np.pi*np.arange(2113)*k/4224).astype("complex64")

    def shifted(a, **kwargs):
        assert kwargs["n"] == 4224 and a.shape[-1] == 4096
        return rfft(a, **kwargs)*factor

    with patch.object(steer, "rfft", shifted), patch.object(echo_free, "rfft", shifted):
        yield


def weights(z):
    z = z.astype(np.complex128)
    energy = (abs(z)**2).sum(2)
    d = .5*z.sum(2)
    scale = .5*np.sqrt(np.median(energy.reshape(len(z), 4, 64, 16).mean(3), axis=2))
    margin = abs(d) - .45*np.sqrt(np.maximum(0., energy - abs(d)**2))
    u = np.clip(margin / np.maximum(1e-6, scale[:, :, None]), 0., 4.5)
    q = d.real / np.maximum(abs(d), 1e-8)
    peaks, signs = (a[:, :, 32:944].reshape(len(z), 4, 228, 4) for a in (u, q))
    keys = peaks.argmax(axis=3, keepdims=True)
    top, phase = (np.take_along_axis(a, keys, axis=3)[..., 0] for a in (peaks, signs))
    return top, top*(1+.5*phase), top*(1-.5*phase)


def reference(a):
    """Enumerate predecessor slices without the recurrence's moving filter."""
    def best(values, lo, hi):
        result = np.full_like(values, -np.inf)
        for t in range(lo, values.shape[-1]):
            result[..., t] = values[..., max(t-hi, 0):t-lo+1].max(-1)
        return result

    # Place the optional long gap in each of the three positions, or nowhere.
    maxima = []
    for gap in range(4):
        acc = a
        for i in range(3):
            acc = a + (best(acc, 46, 102) if gap == i else best(acc, 23, 51))
        maxima.append(acc.max((1, 2)))
    return np.maximum.reduce(maxima)


def scores(x, tau, k, verify=False):
    with sampling(k):
        e = echo_free.extra(x, tau)[:, 11]
        w = weights(steer._waves(x, tau))
    other = [echo_free._paths(a, 23, 51)[:, 3] for a in w]
    if verify:
        for a, computed in zip(w, other, strict=True):
            np.testing.assert_allclose(computed, reference(a), atol=TOL, rtol=0)
    out = np.column_stack([e, *other])
    assert np.isfinite(out).all()
    return out


def identity():
    tested, changed, exact, witness = 0, 0, 0, 0
    peak = swap = 0.
    print("panel arm k views changed_entries equal_vectors witnesses max_abs_P_change")
    for tag in PANELS:
        for arm in ARMS:
            x, tau, _ = pp.vt.ff.data(tag, arm, 8290000)
            original = x.copy()
            for k in range(4):
                a, b = (scores(s, tau, k, True) for s in (x, -x))
                residual = abs(a-b[:, [0, 1, 3, 2]]).max()
                swap = max(swap, residual)
                assert residual <= TOL
                v, w = (pp.phase(s, tau, k) for s in (x, -x))
                assert v.shape == w.shape == (20, 172)
                assert np.isfinite(v).all() and np.isfinite(w).all()
                np.testing.assert_array_equal(a[:, 0], v[:, 30])
                np.testing.assert_array_equal(b[:, 0], w[:, 30])
                same = (v == w).all(1)
                delta = abs(a[:, 2]-b[:, 2])
                diff = np.count_nonzero(v != w)
                hit = np.count_nonzero(same & (delta > TOL))
                print(tag, arm, k, len(x), diff, same.sum(), hit, delta.max())
                peak = max(peak, abs(v-w).max())
                tested += len(x)
                exact += same.sum()
                witness += hit
                changed += diff
            np.testing.assert_array_equal(x, original)
    print("views", tested, "equal_vectors", exact, "witnesses", witness)
    print("changed_inputs", changed, "of", 172*tested, "max_abs", peak)
    print("max_unsigned_or_swap_error", swap, "direct_paths_checked", 6*tested)
    assert tested == 320 and witness > 0


def block(task):
    tag, arm, start, bg_only = task
    x, tau, alt = pp.vt.ff.data(tag, arm, start)
    assert x.shape == (20, 4, 4096) and np.array_equal(alt[::2], alt[1::2])
    if bg_only:
        x, tau = x[::2], tau[::2]
    values = np.stack([scores(x, tau, k) for k in range(4)], axis=1)
    return values, alt[::2].astype(bool)


def collect(pool, start, n, arms, bg_only):
    tasks = [(p, a, i, bg_only) for p in PANELS for a in arms
             for i in range(start, start+n, 10)]
    values, alt = zip(*pool.imap(block, tasks, chunksize=2))
    shape = (2, len(arms), n)
    suffix = (4, 4) if bg_only else (2, 4, 4)
    return np.stack(values).reshape(shape + suffix), np.stack(alt).reshape(shape)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["identity", *BLOCKS])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=6)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    args.directory.mkdir(exist_ok=True, parents=True)
    if args.stage == "identity":
        identity()
        return
    start, n = BLOCKS[args.stage]
    output = args.directory / (args.stage + ".npz")
    if output.exists():
        raise FileExistsError("Use a new private output directory")
    with Pool(args.workers) as pool:
        values, alt = collect(pool, start, n, ARMS, args.stage == "cal")
        arrays = dict(scores=values, alt=alt)
        if args.stage != "cal":
            silent, flag = collect(pool, start, 500, ("silent",), True)
            assert np.array_equal(flag[:, 0], alt[:, 0, :500])
            arrays.update(silent=silent[:, 0], exclude=flag[:, 0])
    for key, a in arrays.items():
        print(args.stage, key, a.shape, hashlib.sha256(a.tobytes()).hexdigest())
    with output.open("xb") as f:
        np.savez(f, **arrays)


if __name__ == "__main__":
    main()
