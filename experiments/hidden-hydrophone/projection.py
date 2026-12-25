"""Choose the predicted path without the late mast arrival."""

from pathlib import Path
from hashlib import sha256
import csv
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predict as p  # noqa: E402


def classify(f, h, t, base, x, y, mast):
    a, b = t.T
    z, good, _ = p.lead(base, mast, a)
    good &= abs(z) <= 1.05 * p.K
    u = np.clip(z / p.K, -1, 1)
    g = (b - a) / p.FS
    d = p.C * g / (2 * h)
    valid = good & (d + u > 0)
    k = (1 - d**2) / (1 + d**2 + 2 * d * u)
    predicted = p.K * 2 * d * (1 - u**2) / (1 + d**2 + 2 * d * u)
    early, late = (
        np.column_stack([p.lead(base, axis, ix)[0] for axis in (x, y)]) for ix in (a, b)
    )
    mirror = early * k[:, None]

    def norm(z):
        return np.linalg.norm(z, axis=1)

    apart = valid & (norm(mirror - early) >= 0.5) & (predicted >= 0.5)
    cost = norm(late - mirror)
    same = norm(late - early)
    echo = apart & (cost <= 0.5) & (same - cost >= 0.25)
    repeat = apart & (same <= 0.5) & (cost - same >= 0.25)
    print(
        f.name,
        "total early-fail range-fail near undecided mirror stable",
        len(t),
        sum(~good),
        sum(good & ~valid),
        sum(valid & ~apart),
        sum(apart & ~echo & ~repeat),
        sum(echo),
        sum(repeat),
    )
    kept = echo | repeat
    root = p.K * np.sqrt(np.maximum(0, 1 - (norm(late) / p.K) ** 2)) - z
    return np.rec.fromarrays(
        [x[kept] for x in [a, b, g, u, z, echo, predicted, root]],
        names="a,b,g,u,z,echo,D,root",
    )


def select(f, h, t):
    waves = p.filtered(f, [2, 1, 3, 0])
    chosen = classify(f, h, t, *waves)
    zlate, quality, _ = p.lead(waves[0], waves[3], chosen.b)
    return np.rec.fromarrays(
        [
            chosen.a,
            chosen.g,
            chosen.u,
            chosen.echo,
            chosen.D,
            zlate - chosen.z,
            quality,
        ],
        names="a,g,u,echo,D,Z,quality",
    )


def summarize(group, scope):
    y = np.concatenate(group).view(np.recarray)
    mirror = abs(y.Z - y.D)
    stable = abs(y.Z)
    preferred = np.where(y.echo, stable - mirror, mirror - stable)
    hits = sum(preferred > 1e-12)
    best = max(sum(stable - mirror > 1e-12), sum(mirror - stable > 1e-12))
    print(scope, "selected wins best-single", len(y), hits, best)
    for name, m in [("mirror", y.echo), ("stable", ~y.echo)]:
        if m.any():
            print(
                name,
                sum(m),
                "wins",
                sum(preferred[m] > 1e-12),
                "Z D errors mirror stable",
                *(f"{np.median(q[m]):.4f}" for q in (y.Z, y.D, mirror, stable)),
            )
    return hits


def rotates(r):
    n = len(r)
    if n == 0:
        return np.zeros(999, int)
    diff = abs(r.Z) - abs(r.Z - r.D)
    delta = 1 + np.arange(999)[:, None] % max(1, n - 1)
    choose = r.echo[(np.arange(n) - delta) % n]
    return (np.where(choose, diff, -diff) > 1e-12).sum(1)


def match(r):
    used = set()
    for i in np.flatnonzero(r.echo):
        ok = (
            (~r.echo)
            & (abs(r.a - r.a[i]) <= 60 * p.FS)
            & (abs(r.g - r.g[i]) <= 0.05)
            & (abs(r.u - r.u[i]) <= 0.15)
        )
        rivals = [j for j in np.flatnonzero(ok) if j not in used]
        if rivals:
            j = min(rivals, key=lambda j: abs(r.a[j] - r.a[i]))
            used.add(j)
            yield r.Z[i] - r.Z[j]


def main(folder, pairs):
    pin = (
        Path(__file__)
        .with_name("selection.txt")
        .read_text()
        .splitlines()[-1]
        .split()[0]
    )
    assert sha256(pairs.read_bytes()).hexdigest() == pin
    with pairs.open() as f:
        table = list(csv.DictReader(f))
    days = {}
    local = []
    for f, h, _ in p.recordings(folder):
        t = np.array([[int(r["a"]), int(r["b"])] for r in table if r["file"] == f.name])
        rec = select(f, h, t)
        summarize([rec[rec.quality]], "file")
        days.setdefault(f.name[8:16], []).append(rec)
    for day, group in sorted(days.items()):
        good = [r[r.quality] for r in group]
        hits = summarize(good, day)
        controls = sum(rotates(r) for r in good)
        print(
            "rotation median max >=selected /999 mixed files",
            np.median(controls),
            max(controls),
            sum(controls >= hits),
            sum(len(np.unique(r.echo)) == 2 for r in good),
        )
        summarize(group, "incl-poor")
        diffs = [v for r in good for v in match(r)]
        local.extend(diffs)
        print("matched wins and count", sum(x > 0 for x in diffs), len(diffs))
    print(
        "matched pooled",
        sum(x > 0 for x in local),
        len(local),
        round(np.median(local), 5) if local else "-",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
