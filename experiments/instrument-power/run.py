"""Paired power rehearsal for four simulated questions. No data files."""

from math import comb, sqrt
from statistics import NormalDist

import numpy as np
from scipy.stats import binom

TASKS = {
    143: (0.40, 0.60, 0.001),
    144: (0.40, 0.60, 2.5),
    145: (0.10, 0.20, 0.001),
    146: (0.25, 0.40, 0.001),
}
N = 2000
GRID = (0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50)
CUT = next(i for i in range(65) if binom.sf(i - 1, 64, 0.5) <= 0.05 / 4)
assert [
    i for i in range(65) if 80 * sum(comb(64, j) for j in range(i, 65)) <= 2**64
] == list(range(CUT, 65))


def settings(question):
    clean = (0.0,) * 4
    ref = (
        29 / 101,
        131 / 290,
        60 / 290,
        {145: 0.42, 146: 1 - 14 / 512}.get(question, 0),
    )
    aids = (
        14 / 101,
        (131 / 290) ** 2,
        0,
        {145: 0.21, 146: 1 - 496 / 512}.get(question, 0),
    )
    yield "clean", clean
    yield "reference", ref
    for i, name in enumerate(("clock", "loss", "swap", "onset")):
        yield "remove_" + name, ref[:i] + (0.0,) + ref[i + 1 :]
        yield "aid_" + name, ref[:i] + (aids[i],) + ref[i + 1 :]
        for x in GRID:
            yield f"{name}_{x:.2f}", clean[:i] + (x,) + clean[i + 1 :]
    for name in ["aids", "omit", "edge", "group"]:
        yield name, aids


def losses(p, q):
    # Cost for a negative or positive event, omitting the common log(3) in 146.
    if q in (143, 146):
        return -np.log1p(-p), -np.log(p)
    scale = 2500 if q == 144 else 1
    return scale * p * p, scale * (1 - p) ** 2


def assess(n, counts, q):
    train = n[:, :20].sum(1)
    sizes = n[:, 20:]
    p = [(x[:, :20].sum(1) + 0.5) / (train + 1) for x in counts]
    base = (counts[0][:, :20].sum(1) + counts[1][:, :20].sum(1) + 0.5) / (2 * train + 1)
    valid = (train > 0) & (p[1] > p[0])
    d = np.zeros_like(sizes, dtype=float)
    a, b = losses(base[:, None], q)
    for x, r in zip(counts, p):
        c, e = losses(r[:, None], q)
        d += (a - c) * (sizes - x[:, 20:]) + (b - e) * x[:, 20:]
    gain = d / (2 * np.maximum(1, sizes))
    wins = (gain > TASKS[q][2]).sum(1)
    covered = (sizes > 0).sum(1)
    return valid & (wins >= CUT) & (covered >= 52), covered, valid, gain


def check_direct(q, lo, hi, keep, n, gain):
    # Take the first represented group in up to three panels, even for refusals.
    for r in range(3):
        if not n[r, 20:].any():
            continue
        j = np.flatnonzero(n[r, 20:])[0] + 20
        mask = keep[r, :20] & (n[r, :20, None] >= 4)
        truths = [x[r, :20][mask].astype(float) for x in [lo, hi]]

        def prob(a):
            return (sum(a) + 0.5) / (len(a) + 1)

        p0 = prob(np.concatenate(truths))

        def cost(p, y):
            if q == 144:
                return (50 * y - 50 * p) ** 2
            if q == 145:
                return (y - p) ** 2
            return -np.log(p if y else (1 - p) / (3 if q == 146 else 1))

        d = []
        for x, y in zip([lo, hi], truths):
            p1 = prob(y)
            for label in x[r, j][keep[r, j]]:
                d.append(cost(p0, int(label)) - cost(p1, int(label)))
        assert np.isclose(np.mean(d), gain[r, j - 20], rtol=0, atol=1e-10)


def run(q):
    rng = np.random.Generator(np.random.PCG64(195000 + q))
    ul, uh, t, lost, swap, onset, extra = rng.random((7, N, 84, 24))
    groups = rng.random((N, 84)) < 0.1
    # Reuse truth and complement assignments under every intervention.
    lprob, hprob, _ = TASKS[q]
    mid = (lprob + hprob) / 2
    worlds = []
    for a, b in [(mid, mid), (lprob, hprob)]:

        def make(u, p):
            if q == 146:
                category = np.where(u < p, 0, 1 + np.floor(3 * (u - p) / (1 - p)))
                assert category.max() <= 3
                return category == 0
            return u < p

        worlds.append((make(ul, a), make(uh, b)))
    output = {}
    for name, (u, v, w, x) in settings(q):
        keep = (t >= u) & (lost >= v) & (onset >= x)
        if name == "edge":
            keep &= extra >= 4 / 90
        if name == "group":
            keep &= ~groups[:, :, None]
        n = keep.sum(2, dtype=np.int16)
        n[n < 4] = 0
        if name == "omit":
            n[np.arange(N), 20 + n[:, 20:].argmax(1)] = 0
        keep &= n[:, :, None] > 0
        swapped = swap < w
        trial = []
        for low, high in worlds:
            lo = np.where(swapped, high, low)
            hi = np.where(swapped, low, high)
            s = [(a & keep).sum(2, dtype=np.int16) for a in [lo, hi]]
            result, coverage, valid, diff = assess(n, s, q)
            check_direct(q, lo, hi, keep, n, diff)
            trial.append((result, coverage, valid))
        output[name] = trial
    return output


def wilson(p):
    z = NormalDist().inv_cdf(0.975)
    margin = z * sqrt(p * (1 - p) / N + z * z / (4 * N * N))
    mid = p + z * z / (2 * N)
    denom = 1 + z * z / N
    return max(0, (mid - margin) / denom), min(1, (mid + margin) / denom)


def main():
    out = {q: run(q) for q in TASKS}
    print("strict sign cutoff in 64 groups", CUT, "minimum covered 52", "panels", N)
    print(
        "scenario question mean_covered covered_52 refused_train null_hits family_hits family_upper power_hits power_lower power_upper vs change paired_se pass"
    )
    passed = {}
    for name in out[143]:
        null = np.logical_or.reduce([out[q][name][0][0] for q in TASKS])
        upper = wilson(null.mean())[1]
        comparison = (
            "aids"
            if name in ("group", "edge", "omit")
            else "clean"
            if name.endswith(tuple(f"{x:.2f}" for x in GRID))
            else "reference"
        )
        for q in TASKS:
            hit, cov, valid = out[q][name][1]
            diff = hit.astype(float) - out[q][comparison][1][0]
            a, b = wilson(hit.mean())
            passed[q, name] = ok = a >= 0.8 and upper <= 0.05
            print(
                name,
                q,
                f"{cov.mean():.4f}",
                sum(cov >= 52),
                sum(~valid),
                out[q][name][0][0].sum(),
                null.sum(),
                f"{upper:.6f}",
                sum(hit),
                f"{a:.6f}",
                f"{b:.6f}",
                comparison,
                f"{diff.mean():+.5f}",
                f"{diff.std(ddof=1) / sqrt(N):.6f}",
                int(ok),
            )
    for q in TASKS:
        for error in ("clock", "loss", "swap", "onset"):
            top = "none"
            for rate in GRID:
                if not passed[q, f"{error}_{rate:.2f}"]:
                    break
                top = f"{rate:.2f}"
            print("last_consecutive", q, error, top)


if __name__ == "__main__":
    main()
