"""Synthetic bearing comparison for T-4992. See bearing-plan.md."""
# SPDX-License-Identifier: MIT
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from multiprocessing import Pool
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peak_support as base
import support_report as report
import support_audit as audit
import numpy as np
from scipy.fft import rfft

SPLITS = {"cal": (8600000, 2000), "dev": (8610000, 1000), "check": (8620000, 2000)}
# Reuse the paired reader and table layout from #5264. K and J are now
# sums for the two opposite orientations. No short-gap search in this test.
report.SPLITS = audit.SPLITS = SPLITS


def response(z):
    """Return the coherent amplitude, unscaled score and local denominator."""
    z = z.astype(np.complex128)
    energy = (abs(z)**2).sum(2)
    amp = abs(.5*z.sum(2))[..., 32:944]
    margin = amp-.45*np.sqrt(np.maximum(0., energy[..., 32:944]-amp**2))
    cs = np.zeros((*energy.shape[:-1], 1025))
    np.cumsum(energy, axis=-1, out=cs[..., 1:])
    local = (cs[..., 25:937]-cs[..., 1:913]+cs[..., 64:976]-cs[..., 40:952])/48
    return amp, margin, np.maximum(1e-6, .5*np.sqrt(np.maximum(local, 0.)))


def scores(x, tau, verify=False):
    """Predict each view independently of other labels and scene metadata."""
    f = rfft(x.astype("f", copy=False), n=4224, axis=-1, workers=1)
    phases = []
    for k in range(4):
        def shifted(a, **kwargs):
            assert kwargs["n"] == 4224 and a.shape == x.shape
            return f*base.FACTORS[k] if k else f.copy()

        with patch.object(base.steer, "rfft", shifted):
            d, m, scale = response(base.steer._waves(x, tau))
            other, reverse, rscale = response(base.steer._waves(x, -tau))

        def peaks(arr):
            return arr.reshape(len(x), 4, 228, 4).max(3)

        def search(w, lo=23, hi=51):
            result = base.path(w, lo, hi, False)
            if verify:
                direct = base.path(w, lo, hi, False, direct=True)
                np.testing.assert_allclose(result, direct, atol=1e-9, rtol=0)
            return result

        shared = peaks(m/scale)
        forward = peaks((m-.5*other)/scale)
        backward = peaks((reverse-.5*d)/rscale)
        phases.append(np.column_stack([search(shared, 30, 34), search(shared),
                                       search(forward), search(backward)]))
    out = np.stack(phases, axis=1)
    assert np.isfinite(out).all()
    return out


def identity():
    x, tau, _ = base.inputs("N", "free", 8590000)
    a = scores(x, tau, True)
    ref = base.scores(x, tau)
    zero = scores(x, np.zeros_like(tau))
    for name, actual, expected in [
        ("original E U", a[..., :2], ref[..., :2]),
        ("reversed K J", scores(x, -tau)[..., 2:], a[..., [3, 2]]),
        ("inversion", scores(-x, tau), a),
        ("zero delays", zero[..., 2], zero[..., 3]),
    ]:
        np.testing.assert_allclose(actual, expected, atol=1e-9, rtol=0)
        print(name, actual.size, "max error", abs(actual-expected).max())
    print("direct path comparisons", a.size)


def block(task):
    tag, arm, start, bg = task
    x, tau, flags = base.inputs(tag, arm, start)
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


def generate(root, split, workers):
    start, n = SPLITS[split]
    with Pool(workers) as pool:
        s, flag = collect(pool, start, n, ("free", "double"), split == "cal")
        assert np.array_equal(flag[:, 0], flag[:, 1])
        arrays = dict(scores=s, replacement=flag[:, 0])
        if split != "cal":
            quiet, omit = collect(pool, start, 500, ("silent",), True)
            assert np.array_equal(omit[:, 0], flag[:, 0, :500])
            arrays["silent"] = quiet[:, 0, :, 0]
    with (root/(split+".npz")).open("xb") as stream:
        np.savez(stream, **arrays)


def recount(root):
    audit.examples()
    cuts, tables = audit.read_tails(root/"bearing-tails.txt")
    audit.check_calibration(cuts, tables["cal"][0])
    for key in ("dev", "check"):
        got = audit.recount(key, cuts, *tables[key])
        saved = (root/("bearing-"+key+".txt")).read_text(encoding="utf-8")
        assert got == json.loads(saved.split("results ")[1])
        print(key, json.dumps(got, allow_nan=False))


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("stage", choices=["identity", *SPLITS, "audit"])
    parser.add_argument("--workers", type=int, choices=range(1, 7), default=6)
    args = parser.parse_args()
    root, key = args.directory, args.stage
    if key == "identity":
        identity()
        return
    if key == "audit":
        recount(root)
        return
    root.mkdir(exist_ok=True, parents=True)
    if key != "cal":
        assert (root/"cuts.npy").is_file()
    if key == "check":
        assert (root/"bearing-dev.txt").is_file()
    if (root/(key+".npz")).exists():
        raise FileExistsError("Use a fresh directory")
    generate(root, key, args.workers)
    output = StringIO()
    with redirect_stdout(output):
        cuts = report.calibration(root)
        if key == "cal":
            cal = report.read(root, key)[0]
            print("cal scores", sha256(cal.tobytes()).hexdigest())
        else:
            report.report(root, key, cuts)
        if key == "check":
            report.tails(root, cuts)
            (root/"support-tails.txt").rename(root/"bearing-tails.txt")
    text = output.getvalue().replace("short", "reverse")
    (root/("bearing-"+key+".txt")).write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
