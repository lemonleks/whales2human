"""Synthetic peak support experiment. See peak-support-plan.md."""
# SPDX-License-Identifier: MIT
import argparse
from hashlib import sha256
from multiprocessing import Pool
import os
from pathlib import Path
import sys
from unittest.mock import patch

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.fft import rfft
from scipy.ndimage import maximum_filter1d
import freefield
import steer

SPLITS = {"cal": (8500000, 2000), "dev": (8510000, 1000), "check": (8520000, 2000)}
RULES = [(30, 34, False), (23, 51, False), (23, 51, True), (12, 16, True)]
FACTORS = [np.exp(2j*np.pi*np.arange(2113)*k/4224).astype("complex64") for k in range(4)]


def peaks(z, audit):
    z = z.astype(np.complex128)
    a = (abs(z)**2).sum(2)
    d = .5*z.sum(2)
    cs = np.zeros((*a.shape[:-1], a.shape[-1]+1))
    np.cumsum(a, axis=-1, out=cs[..., 1:])
    local = (cs[..., 25:937]-cs[..., 1:913]+cs[..., 64:976]-cs[..., 40:952])/48
    if audit:
        for t in (32, 185, 943):
            direct = (a[..., t-31:t-7].sum(-1)+a[..., t+8:t+32].sum(-1))/48
            np.testing.assert_allclose(local[..., t-32], direct, rtol=1e-10, atol=1e-10)
    margin = abs(d)-.45*np.sqrt(np.maximum(0., a-abs(d)**2))
    evidence = margin[..., 32:944]/np.maximum(1e-6, .5*np.sqrt(np.maximum(local, 0.)))
    return evidence.reshape(len(a), 4, 228, 4).max(3)


def path(w, lo, hi, weakest, direct=False):
    def prev(x, l, h):
        result = np.full_like(x, -np.inf)
        if direct:
            for t in range(l, x.shape[-1]):
                result[..., t] = x[..., max(0, t-h):t-l+1].max(-1)
        else:
            best = maximum_filter1d(x, size=h-l+1, origin=(h-l)//2, axis=-1,
                                    mode="constant", cval=-np.inf)
            result[..., l:] = best[..., :-l]
        return result

    combine = np.minimum if weakest else np.add
    if direct:
        # Independently place the optional long gap at each step or nowhere.
        choices = []
        for long in range(4):
            acc = w
            for step in range(3):
                scale = 2 if step == long else 1
                acc = combine(w, prev(acc, scale*lo, scale*hi))
            choices.append(acc.max((1, 2)))
        return np.maximum.reduce(choices)
    plain = w
    skipped = np.full_like(w, -np.inf)
    for _ in range(3):
        skipped = combine(w, np.maximum(prev(plain, 2*lo, 2*hi), prev(skipped, lo, hi)))
        plain = combine(w, prev(plain, lo, hi))
    return np.maximum(plain, skipped).max((1, 2))


def scores(x, tau, audit=False):
    phases = []
    f = rfft(x.astype("f", copy=False), n=4224, axis=-1, workers=1)
    for k in range(4):
        def shifted(a, **kwargs):
            assert kwargs["n"] == 4224 and a.shape == x.shape
            return f*FACTORS[k] if k else f.copy()

        with patch.object(steer, "rfft", shifted):
            w = peaks(steer._waves(x, tau), audit)
        row = np.column_stack([path(w, *rule) for rule in RULES])
        if audit:
            for j, rule in enumerate(RULES):
                np.testing.assert_allclose(row[:, j], path(w, *rule, direct=True), rtol=0, atol=1e-9)
        phases.append(row)
    out = np.stack(phases, axis=1)
    assert np.isfinite(out).all()
    return out


def inputs(tag, arm, start):
    pairs = [freefield.draw(tag, start+i, arm) for i in range(10)]
    x, tau, flags = zip(*pairs)
    return np.concatenate(x), np.repeat(tau, 2, axis=0), np.array(flags, dtype=bool)


def identity():
    for l, h, weakest in RULES:
        for g in (l, h):
            w = np.full((3, 1, 228), -5.)
            w[:, 0, [0, g, 3*g, 4*g]] = [[9., 1., 1., 1.], [3.]*4, [7.]*4]
            expected = [1., 3., 7.] if weakest else [12., 12., 28.]
            np.testing.assert_array_equal(path(w, l, h, weakest), expected)
    x, tau, _ = inputs("N", "free", 8490000)
    original, inverse = scores(x, tau, True), scores(-x, tau)
    np.testing.assert_allclose(original, inverse, atol=1e-9, rtol=0)
    print("Endpoints OK. Sums 12 12 28. Minima 1 3 7.")
    print("Direct path checks", original.size, "max inversion error", abs(original-inverse).max())


def block(task):
    tag, arm, start, bg = task
    x, tau, flags = inputs(tag, arm, start)
    if bg:
        x, tau = x[::2], tau[::2]
    return scores(x, tau), flags


def collect(pool, start, n, arms, bg):
    jobs = [(p, a, i, bg) for p in "NV" for a in arms for i in range(start, start+n, 10)]
    answers = []
    for i, result in enumerate(pool.imap(block, jobs, chunksize=2), 1):
        answers.append(result)
        if i % 100 == 0:
            print(arms, i, "of", len(jobs), flush=True)
    values, flags = zip(*answers)
    shape = (2, len(arms), n)
    return np.stack(values).reshape(*shape, 1 if bg else 2, 4, 4), np.stack(flags).reshape(shape)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("stage", choices=["identity", *SPLITS])
    p.add_argument("--workers", type=int, choices=range(1, 7), default=6)
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    if args.stage == "identity":
        identity()
        return
    args.directory.mkdir(exist_ok=True, parents=True)
    target = args.directory / (args.stage+".npz")
    if target.exists():
        raise FileExistsError("Use a fresh directory")
    start, n = SPLITS[args.stage]
    with Pool(args.workers) as pool:
        s, flag = collect(pool, start, n, ("free", "double"), args.stage == "cal")
        assert np.array_equal(flag[:, 0], flag[:, 1])
        arrays = dict(scores=s, replacement=flag[:, 0])
        if args.stage != "cal":
            quiet, omit = collect(pool, start, 500, ("silent",), True)
            assert np.array_equal(omit[:, 0], flag[:, 0, :500])
            arrays["silent"] = quiet[:, 0, :, 0]
    for name, x in arrays.items():
        print(args.stage, name, x.shape, sha256(x.tobytes()).hexdigest())
    with target.open("xb") as f:
        np.savez(f, **arrays)


if __name__ == "__main__":
    main()
