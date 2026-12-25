"""Audit S130 from a checksum-verified scratch folder. See plan.md."""

import csv
from decimal import Decimal
from math import ceil, exp, log
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

ROOT = Path("inputs/01_data")
FS = 256000
B = exp(log(0.01) / 256)
D = ceil(log(0.01 / 256) / log(B))
SCENES = {"scene3": (3, 4), "scene4": (6, 5), "scene8": (8, 9), "scene9": (11, 10)}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def samples(rows, name):
    t = [Decimal(m[name]) * FS for m in rows]
    assert all(v == round(v) for v in t)
    return np.array([round(v) for v in t])


def paired(rows, s):
    return np.array(
        [
            m["scene_id"] == s
            and bool(m["track"])
            and int(float(m["track"])) in SCENES[s]
            for m in rows
        ]
    )


def pressure(path, cutoff=5000):
    with sf.SoundFile(path) as f:
        assert (f.samplerate, f.channels, f.subtype, len(f)) == (
            FS,
            5,
            "PCM_16",
            24714720,
        )
        x = np.empty((3, len(f)))
        offset = 0
        for block in f.blocks(blocksize=65536):
            x[:, offset : offset + len(block)] = block[:, [0, 1, 4]].T
            offset += len(block)
    sos = butter(4, cutoff, "highpass", fs=FS, output="sos")
    for channel in x:
        channel[:] = sosfiltfilt(sos, channel)
    x[2] *= -3
    return x


def triggers(y, cut):
    high = np.flatnonzero(y > cut)
    # y[j] is centered on raw sample j+1. The diff marks its preceding index.
    return high[np.r_[high[0] > 0, np.diff(high) > D]] - 1


def nearest(edges, t):
    j = np.searchsorted(edges, t)
    left = edges[np.maximum(0, j - 1)]
    right = edges[np.minimum(j, len(edges) - 1)]
    return np.where(abs(left - t) <= abs(right - t), left, right)


def gaps(name, keys, table=None):
    keys = np.sort(keys)
    g = np.diff(keys)
    if table is not None:
        ok = np.isin(keys, table)
        g = g[ok[1:] & ok[:-1]]
    print(
        "gaps",
        name,
        len(g),
        min(g, default="-"),
        *[sum(g <= limit) for limit in (D, 1024, FS * 10 // 1541, 2047, 2560)],
    )


def bound(low, high):
    valid = low < high
    ends = np.unique(np.r_[low[valid], high[valid]])
    active = np.searchsorted(np.sort(low[valid]), ends, "right") - np.searchsorted(
        np.sort(high[valid]), ends, "right"
    )
    peak = active == max(active)
    start = np.flatnonzero(peak & ~np.r_[False, peak[:-1]])
    first_end = np.flatnonzero(~peak & np.r_[False, peak[:-1]])[0]
    print(
        "ceiling",
        len(low),
        "impossible",
        sum(~valid),
        "max",
        max(active),
        "regions",
        len(start),
        "first",
        f"[{ends[start[0]]:.6f}, {ends[first_end]:.6f})",
    )


def timing(name, y, cut, keys, ids):
    all_edges = triggers(y, cut)
    edges = all_edges[1:]
    err = abs(nearest(edges, keys) - keys)
    print(
        name,
        len(keys),
        "duplicate",
        len(keys) - len(np.unique(keys)),
        "candidates",
        len(edges),
        "hits",
        *[sum(err <= n) for n in (0, 2, 128)],
        "max",
        max(err),
        "first dropped",
        sum(keys == all_edges[0]),
    )
    gaps("edges", edges)
    gaps("table", keys)
    gaps("adjacent retained", edges, keys)
    assert min(keys) + 1 >= D and max(keys) + 1 < len(y)
    low = np.array([y[k + 1 - D : k + 1].max() for k in keys])
    high = y[keys + 1]
    assert np.array_equal((low <= cut) & (cut < high), np.isin(keys, all_edges))
    bound(low, high)
    bad = np.flatnonzero(low >= high)
    if len(bad):
        i = bad[0]
        print("empty interval", ids[i], f"[{low[i]:.6f}, {high[i]:.6f})")
    return edges, low, high


def delays(x, k):
    assert min(k) >= 500 and max(k) + 1548 <= x.shape[1]
    w = x[:, k[:, None] + np.arange(-500, 1548)].transpose(1, 0, 2)
    db = 10 * np.log10(np.mean(w**2, axis=(1, 2)) + 1e-12)
    z = np.fft.rfft(w)
    product = z[:, [1, 2, 2]] * z[:, [0, 0, 1]].conj()
    assert np.all(np.abs(product) > 0)
    g = np.fft.irfft(product / np.sqrt(np.abs(product)))
    j = (g[..., np.arange(-100, 100)].argmax(axis=-1) - 100).clip(-99, 98)
    a, b, c = [
        np.take_along_axis(g, ((j + i) % 2048)[..., None], axis=-1)[..., 0]
        for i in (-1, 0, 1)
    ]
    return j + (a - c) / (2 * (a + c - 2 * b)), db


def loop(lags):
    return abs(lags[:, 0] + lags[:, 2] - lags[:, 1])


def triplets(x, rows, ids, groups, choices):
    stored = np.array(
        [[float(m[f"B{tag}_samples"]) for tag in ("01", "02", "12")] for m in rows]
    )
    energy = np.array([float(m["energy_dB"]) for m in rows])
    saved = np.array([float(m["loop_error_cm"]) for m in rows])
    loc = choices["loc"]
    base, _ = delays(x, loc)
    before, after = [loop(z) * 154100 / FS for z in (stored, base)]
    named = np.array(
        [
            m["final_ID"] in ("Ali", "Daren") and float(m["optical_subset"]) == 1
            for m in rows
        ]
    )
    for tag, keep in (("all", groups["all"]), ("named", named)):
        if not keep.any():
            continue
        lost = keep & (before <= 10) & (after > 10)
        gained = keep & (before > 10) & (after <= 10)
        both = keep & (before <= 10) & (after <= 10)
        diff = abs(stored - base).max(axis=1)
        print(
            "loop",
            tag,
            keep.sum(),
            "field, stored, replay pass",
            *[sum(keep & (y <= 10)) for y in (saved, before, after)],
            "lost, gained",
            lost.sum(),
            gained.sum(),
            "both, >1",
            both.sum(),
            sum(both & (diff > 1)),
            "max change cm",
            f"{max(abs(after - before)[keep]):.4f}",
        )
        if lost.any():
            i = np.flatnonzero(lost)[0]
            print("lost row", ids[i], f"{before[i]:.4f} to {after[i]:.4f} cm")
    for name, k in choices.items():
        pred, db = delays(x, k)
        err = abs(pred - stored).max(axis=1)
        for tag, keep in groups.items():
            print(
                "delays",
                name,
                tag,
                sum(keep),
                *[
                    sum(keep & test)
                    for test in (
                        abs(k - loc) > 128,
                        err <= 1e-6,
                        err <= 0.1,
                        err > 1,
                        abs(db - energy) <= 1e-6,
                    )
                ],
            )
            if name == "strict":
                close = (
                    keep & (abs(k - loc) <= 128) & (loop(base) <= 1) & (loop(pred) <= 1)
                )
                changed = np.flatnonzero(close & (abs(pred - base).max(axis=1) > 1))
                print(
                    "stable screen",
                    tag,
                    sum(close),
                    "changes",
                    len(changed),
                    "first",
                    ids[changed[0]] if len(changed) else "-",
                )

    offsets(x, ids, loc, stored, base, named)


def offsets(x, ids, loc, stored, base, named):
    lags = np.stack([delays(x, loc + shift)[0] for shift in range(-128, 129)])
    assert np.array_equal(lags[128], base) and np.isfinite(lags).all()
    error = abs(lags - stored).max(axis=2)
    cm = abs(lags[:, :, 0] + lags[:, :, 2] - lags[:, :, 1]) * 154100 / FS
    for label, keep in (("all", np.ones(len(ids), bool)), ("named", named)):
        if not keep.any():
            continue
        for slack in (0.0, -1e-8, 1e-8):
            ok = cm <= 10 + slack
            lost = np.flatnonzero(keep & ~ok.any(axis=0))
            good = error <= 1 + slack
            print(
                "near",
                label,
                slack,
                "pass",
                sum(keep) - len(lost),
                "fail",
                len(lost),
                "first",
                ids[lost[0]] if len(lost) else "-",
                "match",
                *[sum(keep & (error.min(axis=0) <= v + slack)) for v in (1e-6, 0.1, 1)],
                "both",
                sum(keep & (ok & good).any(axis=0)),
            )


HEIGHT = np.hypot(21.5, 30.29)
BASE = np.array([[51.3, 0], [25.65, -HEIGHT], [-25.65, -HEIGHT]])


def geometry(t):
    cm = t * 154100 / FS
    g = cm @ np.linalg.pinv(BASE).T
    residual = np.linalg.norm(cm - g @ BASE.T, axis=1)
    closure = loop(cm)
    assert np.all(abs(residual - closure / np.sqrt(3)) < 1e-6)
    return cm, g, closure, residual


def constrained(point, projection):
    if np.linalg.norm(projection) > 1:

        def fit(lam):
            return np.linalg.solve(BASE.T @ BASE + lam * np.eye(2), BASE.T @ point)

        lo, hi = 0.0, 1.0
        while np.linalg.norm(fit(hi)) > 1:
            hi *= 2
        for _ in range(80):
            mid = (lo + hi) / 2
            if np.linalg.norm(fit(mid)) > 1:
                lo = mid
            else:
                hi = mid
        projection = fit(hi)
    return np.linalg.norm(point - BASE @ projection)


def angles(g):
    beta = np.pi / 2 + np.arctan2(-30.29, 21.5)
    y, z = g.T
    normal = np.sqrt(abs(1 - y * y - z * z))
    u = normal * np.cos(beta) - z * np.sin(beta)
    v = normal * np.sin(beta) + z * np.cos(beta)
    return np.degrees(np.arctan2(y, u)), np.degrees(np.arctan2(v, np.hypot(u, y)))


def compare_geo(tag, t, rows, ids):
    def col(name):
        return np.array([float(m[name]) for m in rows])

    cm, g, c, res = geometry(t)
    az, el = angles(g)
    fields = [
        abs(c - col("loop_error_cm")),
        abs(res - col("residuals_cm")),
        abs((az - col("AZ_C_deg") + 180) % 360 - 180),
        abs(el - col("EL_C_deg")),
    ]
    print(
        "geometry",
        tag,
        "matching loop, residual, azimuth, elevation",
        *[sum(a <= 1e-6) for a in fields],
    )
    if tag != "stored":
        return
    norm = np.linalg.norm(g, axis=1)
    needed = np.array([constrained(b, p) for b, p in zip(cm, g)])
    excess = (abs(cm) - np.linalg.norm(BASE, axis=1)).max(axis=1)
    named = np.array(
        [
            m["final_ID"] in ("Ali", "Daren") and float(m["optical_subset"]) == 1
            for m in rows
        ]
    )
    relation = abs(col("residuals_cm") - col("loop_error_cm") / np.sqrt(3))
    for label, keep in (("all", np.ones(len(rows), bool)), ("named", named)):
        if not keep.any():
            continue
        bad = np.flatnonzero(keep & (needed > 10))
        print(
            "disk",
            label,
            keep.sum(),
            "relation",
            sum(keep & (relation <= 1e-6)),
            "outside",
            sum(keep & (norm > 1)),
            "need >10 cm",
            len(bad),
            "baseline >0, >10 cm",
            sum(keep & (excess > 0)),
            sum(keep & (excess > 10)),
        )
        if len(bad):
            i = bad[0]
            print(
                "disk example",
                ids[i],
                "required cm",
                f"{needed[i]:.5f}",
                "baseline excess cm",
                f"{excess[i]:.5f}",
            )


def transfer():
    optical = read(ROOT / "ground_truth_optical/localization_optical_dataset.csv")
    intervals = []
    for session in ("081356", "085315", "085452"):
        print("3000 Hz", session)
        x = pressure(ROOT / f"raw_audio/20230504_{session}UTC_V12.wav", 3000)
        h = x[0]
        y = np.sqrt(np.maximum(0, h[1:-1] ** 2 - h[2:] * h[:-2]))
        y /= np.median(y)
        manual = read(
            ROOT / f"ground_truth_acoustic/20230504_{session}_validated_clicks.csv"
        )
        ids, rows = zip(
            *[
                (i, m)
                for i, m in enumerate(optical, 1)
                if int(m["session_id"]) == int(session)
            ]
        )
        loc = samples(rows, "T_H0_loc")
        clust = samples(rows, "T_H0_clust")
        first = triggers(y, 40)[1:]
        strict = triggers(y, 80)[1:]
        print(
            "permissive",
            len(first),
            "validated",
            np.isin(samples(manual, "T_H0"), first).sum(),
            "clust",
            np.isin(clust, first).sum(),
        )
        current = y[loc + 1]
        previous = np.array([max(y[j + 1 - D : j + 1]) for j in loc])
        intervals.append((previous, current))
        bound(previous, current)
        close = nearest(strict, loc)
        print("strict", len(strict), "exact", sum(close == loc), "of", len(loc))
        stored = np.array(
            [[float(m[f"B{tag}_samples"]) for tag in ("01", "02", "12")] for m in rows]
        )
        db = np.array([float(m["energy_dB"]) for m in rows])
        for tag, keys in (("supplied", loc), ("nearest", close)):
            pred, energy = delays(x, keys)
            match = abs(pred - stored).max(axis=1) <= 1e-6
            power = abs(db - energy) <= 1e-6
            print(
                tag,
                "lag triplets",
                match.sum(),
                "energy",
                power.sum(),
                "pass loop",
                sum(loop(pred) * 154100 / FS <= 10),
                "joint",
                sum(match & power & (keys == loc)),
            )
        compare_geo("stored", stored, rows, ids)
        compare_geo("rebuilt", pred, rows, ids)
        valid = strict[(strict >= 500) & (strict + 1548 <= x.shape[1])]
        _, _, c, res = geometry(delays(x, valid)[0])
        passed = valid[(c <= 10) & (res <= 10)]
        print(
            "candidates",
            len(strict),
            "in bounds",
            len(valid),
            "loop",
            sum(c <= 10),
            "both",
            len(passed),
            "table matches",
            np.isin(loc, passed).sum(),
        )
        del h, x, y
    print("common strict at 3000 Hz")
    bound(*(np.concatenate(a) for a in zip(*intervals)))


def main():
    state = 256.0
    for _ in range(D):
        assert state > 0.01
        state *= B
    assert state <= 0.01
    optical = read(ROOT / "ground_truth_optical/localization_optical_dataset.csv")
    intervals = []
    fitted = None
    print("quiet samples", D)
    for session in ("081356", "085315", "085452"):
        print("session", session)
        x = pressure(ROOT / f"raw_audio/20230504_{session}UTC_V12.wav")
        h = x[0]
        y = np.sqrt(np.maximum(0, h[1:-1] ** 2 - h[2:] * h[:-2]))
        y /= np.median(y)
        manual = read(
            ROOT / f"ground_truth_acoustic/20230504_{session}_validated_clicks.csv"
        )
        t = samples(manual, "T_H0")
        first, _, _ = timing("permissive", y, 40, t, [m["index"] for m in manual])
        for s in SCENES:
            keep = paired(manual, s)
            if keep.any():
                gaps(s, t[keep])
        ids, rows = zip(
            *[
                (i, m)
                for i, m in enumerate(optical, 1)
                if int(m["session_id"]) == int(session)
            ]
        )
        loc = samples(rows, "T_H0_loc")
        clust = samples(rows, "T_H0_clust")
        print("clust in permissive", np.isin(clust, first).sum(), "of", len(rows))
        strict, lo, hi = timing("strict", y, 80, loc, ids)
        intervals.append((lo, hi))
        shift = max(
            range(-512, 513),
            key=lambda j: (np.isin(loc + j, strict).sum(), -abs(j), -j),
        )
        print("best shift", shift, "hits", np.isin(loc + shift, strict).sum())
        if fitted is None:
            fitted = max(
                range(1, 161),
                key=lambda c: (sum((lo <= c) & (c < hi)), -abs(c - 80), -c),
            )
        alt = triggers(y, fitted)
        print(
            "fit",
            fitted,
            "with/without first",
            np.isin(loc, alt).sum(),
            np.isin(loc, alt[1:]).sum(),
        )
        groups = {"all": np.ones(len(rows), bool)}
        for s in ("scene3", "scene8"):
            keep = paired(rows, s)
            if keep.any():
                print(
                    "strict keys", s, sum(np.isin(loc[keep], strict)), "of", keep.sum()
                )
                groups[s] = keep
        triplets(
            x,
            rows,
            ids,
            groups,
            dict(
                loc=loc,
                strict=nearest(strict, loc),
                fit=nearest(alt[1:], loc),
                clust=clust,
                minus=loc - 1,
                plus=loc + 1,
            ),
        )
        del h, x, y
    print("common strict")
    bound(*(np.concatenate(a) for a in zip(*intervals)))


if __name__ == "__main__":
    main()
    transfer()
