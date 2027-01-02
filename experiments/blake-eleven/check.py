"""Independently integrate the published trajectory examples, with no fitting."""

import argparse
import csv
import hashlib
import tarfile
from io import BytesIO
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SITES = {"B": np.zeros(2), "A": np.array([273.765878511, -30.458805562])}
CLOCK = -156.432794771
SPEED_SHA = "0e93e55b93f774d22e02b8f3122ad3461f10a4da17ed88fd1dc78b7d3a43ba28"


def from_cast(archive):
    """Reconstruct BLE sensor 1 speeds from the downcast. No files extracted."""
    with (
        tarfile.open(archive, "r:gz") as bag,
        bag.extractfile("AR40/609583/data/ar40005_1db.cnv") as f,
    ):
        raw = f.read()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "df40adedf69b302c6f5dc541d5c6a1692ad0edf5d8b399ae99bed88aebae8acd"
    )
    table = np.loadtxt(BytesIO(raw.split(b"*END*")[1]))
    z, t, s, n, flag = table[: np.argmax(table[:, 6]) + 1, [6, 2, 4, 20, 21]].T
    good = (
        np.isfinite(z)
        & (z >= 0)
        & (flag == 0)
        & (n > 0)
        & (2 <= t)
        & (t <= 30)
        & (25 <= s)
        & (s <= 40)
    )
    depth, index = np.unique(z[good], return_index=True)
    assert depth[0] <= 10 and np.diff(depth).max() <= 20 and depth[-1] >= 868 * 0.94
    print("CTD", len(depth), "depths from", depth[0], "to", depth[-1], "m")
    z = np.arange(869, dtype=float)
    t, s = (np.interp(z, depth, col[good][index]) for col in (t, s))
    return (
        1448.96
        + 4.591 * t
        - 0.05304 * t**2
        + 0.0002374 * t**3
        + 1.340 * (s - 35)
        + 0.01630 * z
        + 1.675e-7 * z**2
        - 0.01025 * t * (s - 35)
        - 7.139e-13 * t * z**3
    )


def leg(c, start, end, w):
    """Horizontal distance (m), time (ms) along one monotone-depth leg.

    w is reciprocal horizontal slowness. For speeds x,y across a
    linear layer, u=sqrt(w²-x²) and v=sqrt(w²-y²). Rationalize u-v
    and use the atanh difference identity to include flat layers.
    """
    assert 0 <= start < end <= 868
    cuts = np.r_[start, np.arange(int(start) + 1, np.ceil(end)), end]
    speed = np.interp(cuts, np.arange(len(c)), c)
    assert np.max(speed) <= w + 1e-9
    roots = np.sqrt(np.maximum(0, (w - speed) * (w + speed)))
    u, v = roots[:-1], roots[1:]
    assert np.all(u + v > 0)
    slope = (speed[:-1] + speed[1:]) / (u + v)
    distance = np.diff(cuts) * slope
    k = w / (w * w - u * v)
    z = k * slope * np.diff(speed)
    ratio = np.divide(np.arctanh(z), z, out=np.ones_like(z), where=z != 0)
    return np.array([distance.sum(), 1000 * (distance * k * ratio).sum()])


def travel(c, point, site, w, branch):
    depth = point[2]
    segment = leg(c, depth, 868, w)
    if branch == -1:
        segment += 2 * leg(c, 0, depth, w)
    elif branch >= 0:
        j = branch
        assert j + 1 < depth and c[j] > w > c[j + 1]
        turn = j + (c[j] - w) / (c[j] - c[j + 1])
        segment += 2 * leg(c, turn, depth, w)
    else:
        assert branch == -2
    distance, time = segment
    mismatch = abs(distance - np.linalg.norm(point[:2] - SITES[site]))
    assert mismatch < 0.002, (branch, mismatch)
    return time, mismatch


def rows(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def position(track, launch):
    p = np.array([float(track[k]) for k in ("x", "y", "depth")])
    v = np.array([float(track["v" + k]) for k in "xyz"])
    assert np.linalg.norm(v) <= 3
    return p + v * (launch - float(track["origin_s"]))


def evaluate(c, events, fit):
    sync = fit.startswith("sync")
    tracks = {r["role"]: r for r in rows("tracks.tsv") if r["fit"] == fit}
    paths = [r for r in rows("paths.tsv") if r["fit"] == fit]
    assert [int(r["B_frame"]) for r in paths] == list(events[:, 0])
    predictions, residuals, separation = [], [], []
    for path in paths:
        t = float(path["launch_s"])
        p = position(tracks["early"], t)
        q = position(tracks["late"], t) if sync else p
        separation.append(np.linalg.norm(q - p))
        times = {}
        for site in SITES:
            early = int(path["B_early_branch"]) if site == "B" else -2
            assert early == -2 or (fit == "surface5" and early == 190)
            for role, point, branch in [
                ("early", p, early),
                ("late", q, -2 if sync else -1),
            ]:
                w = float(path[site + "_" + role])
                dt, miss = travel(c, point, site, w, branch)
                residuals.append(miss)
                times[site, role] = dt
        anchor = 1000 * (int(path["B_frame"]) / 16000 - 509 - t)
        assert abs(anchor - times["B", "early"]) < 0.002
        gaps = [times[s, "late"] - times[s, "early"] for s in "BA"]
        predictions.append([*gaps, times["A", "early"] - times["B", "early"] + CLOCK])
    print(f"{fit} max range residual {max(residuals):.7f} m")
    if sync:
        assert min(separation) > 0
        if fit == "sync13":
            assert abs(np.median(separation) - 136.208) < 0.001
        print(f"all 13 median simultaneous separation {np.median(separation):.3f} m")
    return np.array(predictions)


# Counts given the frozen examples, plus median absolute errors in ms.
EXPECTED = {
    "surface13": ([2, 13, 13, 13], [0.013866, 0.295952, 0.455618]),
    "surface5": ([0, 5, 2, 0], [0.099805, 0.461849, 2.446441]),
    "sync13": ([13, 13, 13, 13], [0.019737, 0.034497, 0.080234]),
    "sync5": ([1, 1, 8, 1], [2.501774, 2.314682, 0.738310]),
}


def main(archive, details):
    water = ROOT / "speed.txt"
    assert hashlib.sha256(water.read_bytes()).hexdigest() == SPEED_SHA
    c = np.loadtxt(water)
    assert c.shape == (869,)
    if archive:
        np.testing.assert_allclose(from_cast(archive), c, atol=1e-9, rtol=0)
    events = np.loadtxt(ROOT / "events.tsv", skiprows=1)
    assert events.shape == (13, 12) and (np.diff(events[:, 0]) > 0).all()
    assert events[:, 1].sum() == 13 and events[:, 7].sum() == 1
    measured = np.column_stack(
        [events[:, 4], events[:, 10], (events[:, 6] - events[:, 0] + 329 * 16000) / 16]
    )
    delta = measured[:, 1] - measured[:, 0]
    print(f"A minus B gap range {delta.min():.7f} to {delta.max():.7f} ms")
    assert np.allclose(
        [delta.min(), delta.max()], [0.828125, 1.0234375], rtol=0, atol=1.0e-9
    )
    for fit, (expected, medians) in EXPECTED.items():
        pred = evaluate(c, events, fit)
        idx = slice(5, None) if fit.endswith("5") else slice(None)
        errors = np.abs(pred - measured)[idx]
        b, a, ab = errors.T
        hits = np.array(
            [
                (a <= 0.25).sum(),
                (a <= 0.50).sum(),
                (ab <= 2).sum(),
                ((a <= 0.50) & (b <= 0.50) & (ab <= 2)).sum(),
            ]
        )
        print(
            f"n={len(a)} median errors B / A / A-B (ms)",
            np.round(np.median(errors, axis=0), 6),
        )
        print("A at .25 / .50, A-B at 2, joint", hits)
        np.testing.assert_array_equal(hits, expected)
        np.testing.assert_allclose(
            np.median(errors, axis=0), medians, atol=0.000005, rtol=0
        )
        if details:
            print("B frame | absolute errors (ms) in B gap, A gap, early A-B")
            for frame, row in zip(events[idx, 0], errors, strict=True):
                print(int(frame), *(f"{v:.6f}" for v in row))
        if not fit.startswith("sync"):
            fixed = np.abs(measured[idx, 1] - 190 / 16)
            assert (fixed <= 0.25).sum() == len(fixed) - 1 and max(fixed) <= 0.5
            print(
                "A centre median, hits .25 / .50",
                np.median(fixed),
                (fixed <= 0.25).sum(),
                (fixed <= 0.5).sum(),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cast", type=Path, help="local fileset 609583 tar.gz")
    parser.add_argument(
        "--details", action="store_true", help="report individual errors"
    )
    args = parser.parse_args()
    main(args.cast, args.details)
