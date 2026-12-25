"""Test a submerged emitter against the selected image arrival at finite spacing."""

import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa:E402
from predict import FS, C  # noqa:E402
from transfer import grouped  # noqa:E402

ARMS = np.array([[0.0, 0.0, 0.0], [0.5, 0.0, 0.0], [0.0, 0.5, 0.0], [0.0, 0.0, -0.5]])


def length(x):
    return np.linalg.norm(x, axis=-1)


def leads(point, arms, c):
    radius = length(point)
    return (radius[:, None] - length(point[:, None, :] - arms)) * (
        FS / np.asarray(c).reshape(-1, 1)
    )


def compare(image, arms, c):
    far = leads(image, arms, c)
    near = leads(image / 3, arms, c)
    return far, near, np.ptp(far - near, axis=1)


def sample():
    n = 100_000
    b = 0.65
    limit = FS * b * b / (2 * (740 / 3 - b) * 1450)
    assert limit < 0.01
    rng = np.random.default_rng(2795)
    H = rng.uniform(740, 950, n)
    z = H * rng.uniform(0.001, 1, n)
    x = np.exp(rng.uniform(0, np.log(10000), n))
    c = rng.uniform(1450, 1550, n)
    vec = rng.normal(size=(n, 3, 3))
    offsets = b * vec / length(vec)[:, :, None]
    arms = np.concatenate([np.zeros((n, 1, 3)), offsets], axis=1)
    origin = np.column_stack([x, np.zeros(n), z - H])
    image = np.column_stack([x, np.zeros(n), -z - H])
    far, near, delta = compare(image, arms, c)
    assert np.all(far - near >= -1e-8)
    assert np.all(delta <= limit + 1e-8)
    depth = H + image[:, 2] / 3
    assert ((depth >= H / 3) & (depth <= 2 * H / 3)).all()
    assert np.all(2 * length(image) / 3 > length(origin - image / 3))
    print(
        "uniform bound and simulated max in samples",
        f"{limit:.8f}",
        f"{delta.max():.8f}",
        n,
    )


def circle():
    t = np.arange(180.0)
    h = 868
    z = 320
    w = 3 / 1600
    R = np.hypot(1600, h + z)
    offset = 2 * R / (3 * C)

    def position(source_time):
        return np.column_stack(
            [
                1600 * np.cos(w * source_time),
                1600 * np.sin(w * source_time),
                np.full_like(source_time, z - h),
            ]
        )

    def virtual(source_time):
        x = position(source_time)
        x[:, 2] = -z - h
        return x

    def receiver(clock):
        return virtual(clock - offset) / 3

    a = position(t)
    t_late = t + offset
    lo = t.copy()
    hi = t_late.copy()
    for _ in range(60):
        mid = (lo + hi) / 2
        before = C * (mid - t) < length(a - receiver(mid))
        lo = np.where(before, mid, lo)
        hi = np.where(before, hi, mid)
    slack = t_late - hi
    assert abs(length(a - receiver(hi)) - C * (hi - t)).max() < 1e-8
    assert slack.min() > 0.05 and np.ptp(slack) < 1e-8
    image = virtual(t)
    gap = (length(image) - length(a)) / C
    assert ((gap >= 0.03) & (gap <= 0.45)).all()
    far, near, _ = compare(image, np.vstack((ARMS, [0, 100, 0])), C)
    compact = np.ptp(far[:, :4] - near[:, :4], axis=1)
    fifth = abs(far[:, -1] - near[:, -1])
    assert compact.max() < 0.01 and fifth.min() > 1
    print(
        "circle clicks gap_s emission_offset_s hearing_to_emission_s spread_s",
        len(t),
        *(f"{x:.10f}" for x in (gap[0], offset, slack.min(), np.ptp(slack))),
    )
    print(
        "largest compact and smallest extra-channel difference in samples",
        f"{compact.max():.8f}",
        f"{fifth.min():.8f}",
    )


def fitted(features, held, out):
    chosen = grouped(held)
    loc = {}
    with features.open() as f:
        for item in csv.DictReader(f):
            loc[item["recording"], int(item["a"]), int(item["b"])] = item
    assert len(loc) == 47911
    totals = []
    with out.open("x", newline="") as dest:
        w = csv.writer(dest, lineterminator="\n")
        w.writerow(
            "file measured fitted separated far_wins near_wins changed max_difference".split()
        )
        for meta in panel.inventory():
            name = meta["file"]
            h = int(meta["depth"])
            measured = 0
            fits = []
            for a, b, g, u, z, echo, _, _ in chosen[name]:
                row = loc[name, a, b]
                if not echo or int(row["zqb"]) == 0:
                    continue
                measured += 1
                assert float(row["za"]) == z
                if 0 <= u <= 1:
                    fits.append(
                        (
                            u,
                            C * g / (2 * h),
                            float(row["xa"]),
                            float(row["ya"]),
                            float(row["zb"]) - z,
                        )
                    )
            u, d, x, y, obs = np.array(fits).reshape(-1, 5).T
            r = h * (1 - d * d) / (d + u)
            source_depth = h - r * u
            assert np.all((source_depth > 0) & (source_depth <= h))
            scale = r * np.sqrt(1 - u**2) / np.hypot(x, y)
            src = np.column_stack([x * scale, y * scale, -r * u])
            image = src.copy()
            image[:, 2] = -h - source_depth
            assert np.all(abs(length(image) - r - 2 * h * d) < 1e-7)
            nfar, nnear, delta = compare(image, ARMS, C)
            first = leads(src, ARMS, C)[:, 3]

            def beats_zero(v):
                return abs(obs) - abs(obs - (v[:, 3] - first)) > 1e-12

            far = beats_zero(nfar)
            near = beats_zero(nnear)
            sep = length(src - image / 3)
            stats = [
                measured,
                len(fits),
                sum(sep >= 50),
                sum(far),
                sum(near),
                sum(far != near),
                delta.max(initial=0),
            ]
            totals.append(stats)
            w.writerow([name, *stats[:-1], f"{stats[-1]:.9f}"])
    stats = np.array(totals)
    print(
        "measured fitted separated image_wins alternative_wins changed max_difference",
        *stats[:, :-1].sum(0).astype(int),
        f"{stats[:, -1].max():.9f}",
    )
    assert stats[:, 0].sum() == 5126


if __name__ == "__main__":
    sample()
    circle()
    if len(sys.argv) > 1:
        fitted(*map(Path, sys.argv[1:]))
