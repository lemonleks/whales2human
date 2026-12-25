"""Test which samples determine the three delay estimates. See lock-plan.md.

Ordinary windows have shape (row, receiver, sample). The six perturbed
estimates have shape (sign, edit, row, baseline), in order + then −,
full then late then early, and 01 then 02 then 12.
"""

import hashlib
from pathlib import Path
import runpy

import numpy as np

source = Path(__file__).with_name("audit.py")
audit = runpy.run_path(str(source))
ROOT, read, samples = (audit[k] for k in ("ROOT", "read", "samples"))
J = np.arange(-500, 1548)


def product(w):
    z = np.fft.rfft(w)
    z = z[:, [1, 2, 2]] * z[:, [0, 0, 1]].conj()
    assert np.all(np.abs(z) > 0)
    return z


def estimate(w, weights=None):
    z = product(w)
    y = np.fft.irfft(z / (np.sqrt(abs(z)) if weights is None else weights))
    j = (y[..., np.arange(-100, 100)].argmax(axis=-1) - 100).clip(-99, 98)
    a, b, c = [
        np.take_along_axis(y, ((j + i) % 2048)[..., None], axis=-1)[..., 0]
        for i in (-1, 0, 1)
    ]
    return j + (a - c) / (2 * (a + c - 2 * b))


def taper(boundary):
    return (1 - np.cos(np.pi * np.clip((J - boundary) / 64, 0, 1))) / 2


def interventions(x, times, boundary, step, weights=None, parallel=False):
    w = taper(boundary)
    windows = times[:, None] + J
    assert windows.min() >= step and windows.max() + step < x.shape[1]
    base = x[:, windows].transpose(1, 0, 2)
    out = []
    for s in (step, -step):
        full = base.copy()
        full[:, 1] = x[1, windows - s]
        full[:, 2] = x[2, windows - s if parallel else windows + s]
        late = base + w * (full - base)
        early = base + (1 - w) * (full - base)
        assert np.array_equal(late[:, :, J <= boundary], base[:, :, J <= boundary])
        assert np.array_equal(
            early[:, :, J >= boundary + 64], base[:, :, J >= boundary + 64]
        )
        assert np.array_equal(late[:, 0], base[:, 0]) and np.array_equal(
            early[:, 0], base[:, 0]
        )
        out.append([estimate(v, weights) for v in (full, late, early)])
    return estimate(base), np.asarray(out)


def classify(base, modified, step, parallel=False):
    n = len(base)
    v = step * np.array([[1, -1, -2], [-1, 1, 2]])[:, None, None, :]
    if parallel:
        v = step * np.array([[1, 1, 0], [-1, -1, 0]])[:, None, None, :]
    delta = modified - base
    follow = (abs(delta - v) <= 1).all(axis=(0, 3))
    fixed = (abs(delta) <= 1).all(axis=(0, 3))
    assert (
        not (follow & fixed).any()
        and not ((v != 0) & (abs(delta - v) <= 1) & (abs(delta + v) <= 1)).any()
    )
    values = np.concatenate((base[None], modified.reshape(6, n, 3)))
    _, g, closure, _ = audit["geometry"](values.reshape(-1, 3))
    good = (
        ((closure <= 10) & (np.linalg.norm(g, axis=1) <= 1)).reshape(7, n).all(axis=0)
    )
    late = good & follow[0] & follow[1] & fixed[2]
    early = good & follow[0] & follow[2] & fixed[1]
    p = g.reshape(7, n, 2)
    # The distance between the two projections cannot exceed the full chord.
    distance = np.linalg.norm(p[2] - p[5], axis=1)
    bound = np.degrees(2 * np.arcsin(np.minimum(1, distance / 2)))
    return follow, fixed, good, late, early, bound


def check_controls(x, times, ids, scene, track, b, m):
    w = taper(384)
    k = times[:, None] + J
    raw = x[:, k].transpose(1, 0, 2)
    _, unchanged = interventions(x, times, 384, 0)
    assert (unchanged == b).all()
    weights = np.sqrt(abs(product(raw)))
    _, f = interventions(x, times, 384, 8, weights)
    _, d = interventions(x, times, 384, 8, parallel=True)
    primary = classify(b, m, 8)[3]
    fixed = classify(b, f, 8)[3]
    other = classify(b, d, 8, parallel=True)[3]

    def close(a):
        _, g, loop, _ = audit["geometry"](a)
        return (
            (abs(b - a).max(axis=1) <= 1)
            & (loop <= 10)
            & (np.linalg.norm(g, axis=1) <= 1)
        )

    sham = [estimate(raw + w * (x[:, k - s].transpose(1, 0, 2) - raw)) for s in (8, -8)]
    both = close(b) & close(sham[0]) & close(sham[1])
    tail = estimate(w * raw)
    front = estimate((1 - w) * raw)
    tail_f = estimate(w * raw, weights)
    front_f = estimate((1 - w) * raw, weights)
    for tag, check in (
        ("fixed", fixed),
        ("other", other),
        ("sham", both),
        ("tail", close(tail)),
        ("front", close(front)),
        ("front moved", abs(front - b).max(axis=1) > 1),
        ("tail frozen", close(tail_f)),
        ("front frozen", close(front_f)),
    ):
        print(tag, "all, primary late", check.sum(), (primary & check).sum())
    joint = primary & fixed & other & both & close(tail)
    print(
        "joint",
        joint.sum(),
        "front moved",
        sum(joint & (abs(front - b).max(axis=1) > 1)),
        "rows",
        *ids[joint],
    )
    if joint.any():
        i = np.flatnonzero(joint)[0]
        print("first joint", ids[i], scene[i], track[i])
        for name, v in (
            ("base", b[i]),
            ("main", m[:, :, i]),
            ("fixed", f[:, :, i]),
            ("other", d[:, :, i]),
            ("sham", np.array(sham)[:, i]),
            (
                "tail front frozen_tail frozen_front",
                np.array([tail, front, tail_f, front_f])[:, i],
            ),
        ):
            print(name)
            for q in v.reshape(-1, 3):
                print(" ", *(f"{a:.5f}" for a in q))


def synthetic():
    x = np.zeros((3, 8000))
    pulse = np.random.default_rng(2856).standard_normal(65) * np.hanning(65)
    for t in (2000, 5800):
        x[:, t - 32 : t + 33] = pulse
    b, m = interventions(x, np.array([2000, 5000]), 384, 8)
    _, _, _, late, early, _ = classify(b, m, 8)
    assert late.tolist() == [False, True] and early.tolist() == [True, False]
    print("early and late pulses passed")


def report(ids, scene, track, names, sel, b, m, step, detailed=False):
    follow, fixed, good, late, early, bound = classify(b, m, step)
    print(
        "n geometry full late early follow then fixed strongLate strongEarly neither",
        sel.sum(),
        (good & sel).sum(),
        *follow[:, sel].sum(axis=1),
        *fixed[:, sel].sum(axis=1),
        (late & sel).sum(),
        (early & sel).sum(),
        (~(late | early) & sel).sum(),
    )
    vals = bound[sel & late]
    if len(vals):
        print(
            "lower angle min median max",
            *(f"{t:.3f}" for t in (min(vals), np.median(vals), max(vals))),
        )
    if detailed:
        for label, active in (
            ("late", late),
            ("early", early),
            ("neither", ~(late | early)),
        ):
            hits = np.flatnonzero(sel & active)
            if len(hits):
                i = hits[0]
                print(
                    label,
                    ids[i],
                    names[i],
                    scene[i],
                    track[i],
                    "base full+ late+ early+ full- late- early-",
                )
                for a in (b[i], *m[:, :, i].reshape(6, 3)):
                    print(" ", *(f"{y:.5f}" for y in a))
            else:
                print(label, "no cases")
        for s, tr, name in sorted(set(zip(scene[sel], track[sel], names[sel]))):
            keep = sel & (scene == s) & (track == tr) & (names == name)
            print(s, tr, name, keep.sum(), (keep & late).sum(), (keep & early).sum())
        print(
            "min late excluding scene",
            min((late & sel & (scene != s)).sum() for s in set(scene[sel])),
        )


def run():
    synthetic()
    for pin in (
        source.parent / "inputs.sha256",
        source.parent.parent / "sparring-raw.sha256",
    ):
        for line in pin.read_text().splitlines():
            h, p = line.split()
            if p.startswith("01_data/"):
                with (Path("inputs") / p).open("rb") as f:
                    assert hashlib.file_digest(f, "sha256").hexdigest() == h
    table = read(ROOT / "ground_truth_optical/localization_optical_dataset.csv")
    for file, count in (("081356", 381), ("085452", 256)):
        ids = np.array(
            [
                i
                for i, r in enumerate(table, 1)
                if int(r["session_id"]) == int(file)
                and float(r["optical_subset"]) == 1
                and r["final_ID"] in ("Ali", "Daren")
            ]
        )
        assert len(ids) == count
        rows = [table[i - 1] for i in ids]
        scene, track, names = (
            np.array([r[key] for r in rows])
            for key in ("scene_id", "track", "final_ID")
        )
        times = samples(rows, "T_H0_loc")
        links = samples(rows, "T_H0_clust")
        validated = samples(
            read(ROOT / f"ground_truth_acoustic/20230504_{file}_validated_clicks.csv"),
            "T_H0",
        )
        matched = links[:, None] == validated
        ok = matched.sum(axis=1) == 1
        close = abs(times - links) <= 256
        isolated = ~((abs(times[:, None] - validated) <= 2560) & ~matched).any(axis=1)
        keep = ok & close & isolated
        print(
            file,
            "named unique close isolated",
            len(rows),
            ok.sum(),
            (ok & close).sum(),
            keep.sum(),
        )
        stored = np.array(
            [[float(r[f"B{k}_samples"]) for k in ("01", "02", "12")] for r in rows]
        )
        x = audit["pressure"](ROOT / f"raw_audio/20230504_{file}UTC_V12.wav", 3000)
        for boundary, step in (
            (384, 8),
            (256, 8),
            (512, 8),
            (768, 8),
            (384, 4),
            (384, 12),
        ):
            print(file, "b", boundary, "step", step)
            b, m = interventions(x, times, boundary, step)
            assert abs(b - stored).max() <= 1e-6
            primary = (boundary, step) == (384, 8)
            report(ids, scene, track, names, keep, b, m, step, primary)
            if primary:
                check_controls(
                    x,
                    times[keep],
                    ids[keep],
                    scene[keep],
                    track[keep],
                    b[keep],
                    m[:, :, keep],
                )
                print("unrestricted")
                report(ids, scene, track, names, np.ones(len(rows), bool), b, m, step)
                if (scene == "scene7").any():
                    print("scene7 isolated")
                    report(
                        ids, scene, track, names, keep & (scene == "scene7"), b, m, step
                    )
        del x


if __name__ == "__main__":
    run()
