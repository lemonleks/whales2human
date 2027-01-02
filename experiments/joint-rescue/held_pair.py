"""Locked two-channel times for T-4992. See held-plan.md."""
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

from scipy.ndimage import maximum_filter1d

SPLITS = {"cal": (8700000, 2000), "dev": (8710000, 1000), "check": (8720000, 2000)}
report.SPLITS = audit.SPLITS = SPLITS


def evidence(z):
    """Normalize each pair on its own. Output index zero is position 32."""
    assert z.shape[2:] == (2, 1024)
    z = z.astype(np.complex128)
    a = (abs(z)**2).sum(2)
    d = abs(z.sum(2))/np.sqrt(2.)
    cs = np.zeros((*a.shape[:-1], 1025))
    np.cumsum(a, axis=-1, out=cs[..., 1:])
    local = (cs[..., 25:937]-cs[..., 1:913]+cs[..., 64:976]-cs[..., 40:952])/48
    margin = d-.45*np.sqrt(np.maximum(0., a-d**2))
    return margin[..., 32:944]/np.maximum(1e-6, np.sqrt(np.maximum(local, 0.)/2))


def select(first, verify=False):
    """Select one path using only the two search channels."""
    n = len(first)
    bins = first.reshape(n, 4, 228, 4)
    w = bins.max(-1)
    row = np.arange(n)

    def prior(x, lo, hi):
        best = maximum_filter1d(x, size=hi-lo+1, origin=(hi-lo)//2, axis=-1,
                                mode="constant", cval=-np.inf)
        best[..., lo:] = best[..., :-lo].copy()
        best[..., :lo] = -np.inf
        return best

    normal = w
    used = np.full_like(w, -np.inf)
    layers = []
    for _ in range(3):
        layers.append((normal, used))
        used = w + np.maximum(prior(used, 23, 51), prior(normal, 46, 102))
        normal = w + prior(normal, 23, 51)
    both = np.maximum(normal, used)
    band, end = divmod(both.reshape(n, -1).argmax(1), 228)
    total = both[row, band, end]
    skip = used[row, band, end] > normal[row, band, end]
    path = [end]
    # Trace the best predecessors, preferring a normal step on ties.
    indices = np.arange(228)
    for plain, long in reversed(layers):
        gap = end[:, None]-indices
        within = (gap >= 23) & (gap <= 51)
        twice = (gap >= 46) & (gap <= 102)
        a = plain[row, band]
        same = np.where(within, np.where(skip[:, None], long[row, band], a), -np.inf)
        jump = np.where(twice & skip[:, None], a, -np.inf)
        take = jump.max(1) > same.max(1)
        end = np.where(take, jump.argmax(1), same.argmax(1))
        skip = skip & ~take
        path.append(end)
    assert not skip.any()
    path = np.stack(path[::-1], axis=1)
    peaks = bins[row[:, None], band[:, None], path]
    positions = path*4 + peaks.argmax(2)
    if verify:
        gap = np.diff(path, axis=1)
        assert np.all((23 <= gap) & (gap <= 102)) and np.all((gap > 51).sum(1) <= 1)
        from held_crosscheck import verify as crosscheck
        crosscheck(first, band, positions, total)
        ref = base.path(w, 23, 51, False, direct=True)
        for actual in [ref, locked(first, band, positions)]:
            np.testing.assert_allclose(actual, total, atol=1e-9, rtol=0)
    return total, band, positions


def locked(w, band, positions):
    return w[np.arange(len(w))[:, None], band[:, None], positions].sum(1)


def direct(z, band, positions):
    """Check selected times against explicit local slices, without binning."""
    out = []
    for wave, b, times in zip(z, band, positions, strict=True):
        pair = wave[b].astype(np.complex128)
        power = (abs(pair)**2).sum(0)
        value = 0.
        for t in times+32:
            amp = abs(pair[:, t].sum())/np.sqrt(2.)
            mean = np.r_[power[t-31:t-7], power[t+8:t+32]].mean()
            value += (amp-.45*np.sqrt(max(0., power[t]-amp**2)))/max(1.e-6, np.sqrt(mean/2))
        out.append(value)
    return out


def scores(x, tau, verify=False, trace=None):
    f = rfft(x.astype("f", copy=False), n=4224, axis=-1, workers=1)
    result = []
    for k in range(4):
        def shifted(a, **kwargs):
            assert kwargs["n"] == 4224 and a.shape[1] in (2, 4)
            freq = f[:, -a.shape[1]:]
            return freq*base.FACTORS[k] if k else freq.copy()

        with patch.object(base.steer, "rfft", shifted):
            z = base.steer._waves(x, tau)
            reverse = base.steer._waves(x[:, 2:], -tau[:, 2:])
        u, b, pos = select(evidence(z[:, :, :2]), verify)
        if trace is not None:
            trace.append(np.column_stack((b, pos)))
        cols = [base.path(base.peaks(z, verify), 30, 34, False), u]
        for pair in (z[:, :, 2:], reverse):
            v = locked(evidence(pair), b, pos)
            if verify:
                np.testing.assert_allclose(v, direct(pair, b, pos), atol=1e-9, rtol=0)
            cols.append(v)
        result.append(np.column_stack(cols))
    out = np.stack(result, axis=1)
    assert np.isfinite(out).all()
    return out


def identity():
    flat = np.zeros((1, 4, 912))
    total, b, pos = select(flat, True)
    np.testing.assert_array_equal(b, [0])
    np.testing.assert_array_equal(pos, [[0, 92, 184, 276]])
    for gaps in [(23, 51, 102), (51, 46, 23), (23, 76, 51)]:
        w = flat.copy()
        slots = np.cumsum([0, *gaps])*4+3
        w[0, 2, slots] = 9.
        u, b, pos = select(w, True)
        np.testing.assert_array_equal(b, [2])
        np.testing.assert_array_equal(pos[0], slots)
        np.testing.assert_array_equal(u, [36.])
    x, tau, _ = base.inputs("N", "free", 8690000)
    original, muted = [], []
    a = scores(x, tau, True, original)
    x0 = x.copy()
    x0[:, 2:] = 0
    z = scores(x0, tau, trace=muted)
    np.testing.assert_array_equal(original, muted)
    np.testing.assert_array_equal(a[..., 1], z[..., 1])
    np.testing.assert_array_equal(z[..., 2:], 0.)
    zero = scores(x, np.zeros_like(tau))
    print("Ties, endpoints and skipped mark OK")
    print("Selected paths unchanged after muting confirmation pair", a[..., 1].size)
    print("Direct U checks", a[..., 1].size, "direct K and J checks", a[..., 2:].size)
    for name, actual, expected in [
        ("reference E", a[..., 0], base.scores(x, tau)[..., 0]),
        ("inversion", scores(-x, tau), a),
        ("zero delays", zero[..., 2], zero[..., 3]),
    ]:
        np.testing.assert_allclose(actual, expected, atol=1e-9, rtol=0)
        print(name, actual.size, "max error", abs(actual-expected).max())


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


def alone(scores, cuts):
    """Match cost without the common E vote. Never split a boundary tie."""
    grids = []
    for j in (1, 2, 3):
        bg = scores[:, :, :, 0, :, j]
        vals = bg[bg > cuts[j]]
        x, freq = np.unique(vals, return_counts=True)
        grids.append(dict(zip(np.r_[len(vals), len(vals)-freq.cumsum()].tolist(),
                              np.r_[cuts[j], x].tolist(), strict=True)))
    cost = max(set.intersection(*(set(g) for g in grids)))
    out = {}
    hits = {}
    for j, name in enumerate("UKJ", 1):
        cut = grids[j-1][cost]
        decision = scores[..., j] > cut
        assert int(decision[:, :, :, 0].sum()) == cost
        hits[name] = decision[:, :, ::2, 1]
        out[name] = [cut, int(hits[name].sum()), int(decision[:, :, 1::2, 1].sum())]
    print("standalone cost", cost, json.dumps(out))
    for name in "UJ":
        print("K vs", name, "weak changes", *report.delta(hits["K"], hits[name]))
    return out["K"][1] > max(out["U"][1], out["J"][1])


def recount(root):
    audit.examples()
    cuts, tables = audit.read_tails(root/"held-tails.txt")
    audit.check_calibration(cuts, tables["cal"][0])
    for key in ("dev", "check"):
        got = audit.recount(key, cuts, *tables[key])
        saved = (root/("held-"+key+".txt")).read_text(encoding="utf-8")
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
        assert (root/"held-dev.txt").is_file()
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
            single_ok = alone(report.read(root, key)[0], cuts)
            report.report(root, key, cuts)
        if key == "check":
            report.tails(root, cuts)
            (root/"support-tails.txt").rename(root/"held-tails.txt")
    text = output.getvalue().replace("short", "reverse")
    if key != "cal":
        joint_ok = "\npass True\n" in text
        text = text.replace("\npass ", "\njoint criteria pass ")
        verdict = f"standalone pass {single_ok} overall pass {joint_ok and single_ok}\n"
        text = text.replace("\nresults ", "\n"+verdict+"results ")
    (root/("held-"+key+".txt")).write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
