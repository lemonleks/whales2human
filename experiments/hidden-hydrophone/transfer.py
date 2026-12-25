"""Score the preselected models at the later mast arrival and test the unit-vector rival."""

from hashlib import sha256
from pathlib import Path
import csv
import sys
from collections import defaultdict

import numpy as np
from scipy.signal import sosfiltfilt
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa:E402
import predict as p  # noqa:E402
import projection  # noqa:E402


def grouped(predictions):
    locked = (
        Path(__file__)
        .with_name("panel-selection.txt")
        .read_text()
        .splitlines()[-1]
        .split()[0]
    )
    assert len(locked) == 64 and sha256(predictions.read_bytes()).hexdigest() == locked
    with predictions.open() as f:
        groups = defaultdict(list)
        for r in csv.DictReader(f):
            a, b = int(r["a"]), int(r["b"])
            assert r["echo"] in ("True", "False") and b - a >= 480
            groups[r["recording"]].append(
                (
                    a,
                    b,
                    float(r["g"]),
                    float(r["u"]),
                    float(r["z"]),
                    r["echo"] == "True",
                    float(r["D"]),
                    float(r["root"]),
                )
            )
    return groups


def evaluate(path, frozen):
    a, b = np.array([t[:2] for t in frozen]).T
    corner, mast = p.filtered(path, [2, 0])
    late, ok, _ = p.lead(corner, mast, b)
    z = np.array([t[4] for t in frozen])
    good = (a >= 256) & (a + 256 <= len(mast))
    raw = soundfile.read(path)[0][:, 0]
    short = raw[a[good, None] + np.arange(-256, 256)]
    separate = sosfiltfilt(p.BAND, short, axis=1).ravel()
    c = corner[a[good, None] + np.arange(-256, 256)].ravel()
    stamp = np.arange(256, len(c), 512)
    early, _, _ = p.lead(c, separate, stamp)
    error = abs(early - z[good])
    row = np.rec.fromrecords(frozen, names="a,b,g,u,z,echo,D,root")
    result = np.rec.fromarrays(
        [a, row.g, row.u, row.echo, row.D, row.root, late - z, ok],
        names="a,g,u,echo,D,root,Z,quality",
    )
    return result, (sum(~good), sum(error > 0.01), float(error.max(initial=0)))


def stats(r):
    em = abs(r.Z - r.D)
    es = abs(r.Z)
    win = np.where(r.echo, es - em, em - es) > 1e-12
    alt = abs(r.root - r.D) < abs(r.root)
    opt = np.where(alt, es - em, em - es) > 1e-12
    best = max(sum(es - em > 1e-12), sum(em - es > 1e-12))
    detail = []
    qualifies = True
    margins = []
    rates = []
    for kind in [True, False]:
        k = r.echo == kind
        if not k.any():
            qualifies = False
            detail.extend([0, 0, "-", "-", "-"])
            continue
        picked = em[k] if kind else es[k]
        other = es[k] if kind else em[k]
        x, y, z = (np.median(v) for v in (picked, other, abs(r.root[k] - r.Z[k])))
        detail.extend([sum(k), sum(win[k]), f"{x:.5f}", f"{y:.5f}", f"{z:.5f}"])
        qualifies &= sum(k) >= 20
        margins.append(y - x)
        rates.append(win[k].mean())
    ctrl = projection.rotates(r)
    hits = sum(win)
    passes = (
        qualifies
        and min(rates) >= 0.65
        and min(margins) >= 0.25
        and hits > best
        and hits > np.median(ctrl)
    )
    return (
        [
            *detail,
            hits,
            best,
            sum(opt),
            sum(alt != r.echo),
            int(np.median(ctrl)),
            max(ctrl),
            sum(ctrl >= hits),
            int(qualifies),
            int(passes),
        ],
        (float(np.mean(rates)) if qualifies else None),
        passes,
    )


def run(folder, frozen, out):
    groups = grouped(frozen)
    scores = []
    checks = []
    matched = []
    pooled = []
    with out.open("x", newline="") as f:
        write = csv.writer(f, lineterminator="\n").writerow
        write(
            [
                "file",
                "selected",
                "miss",
                "all_hits",
                "nM",
                "winM",
                "errM",
                "otherM",
                "rootM",
                "nS",
                "winS",
                "errS",
                "otherS",
                "rootS",
                "hit",
                "best",
                "root_choice_hits",
                "disagree",
                "rot_med",
                "rot_max",
                "rot_ge",
                "eligible",
                "pass",
                "local",
                "positive",
                "median_difference",
                "edge",
                "changed",
                "max_change",
            ]
        )
        for item in panel.inventory():
            name = item["file"]
            file = folder / name
            panel.verify(file, item)
            if not groups[name]:
                write(
                    [
                        name,
                        0,
                        0,
                        0,
                        *([0, 0, "-", "-", "-"] * 2),
                        *([0] * 11),
                        "-",
                        0,
                        0,
                        0,
                    ]
                )
                continue
            raw, check = evaluate(file, groups[name])
            r = raw[raw.quality]
            summary, score, passed = stats(r)
            all_hits = stats(raw)[0][10]
            if score is not None:
                scores.append((name[:7], score, int(passed)))
            d = list(projection.match(r))
            if d:
                matched.append(d)
            checks.append(check)
            pooled.append(r)
            write(
                [
                    name,
                    len(raw),
                    len(raw) - len(r),
                    all_hits,
                    *summary,
                    len(d),
                    sum(x > 0 for x in d),
                    f"{np.median(d):.5f}" if d else "-",
                    check[0],
                    check[1],
                    f"{check[2]:.9f}",
                ]
            )
            f.flush()
    print(
        "held predictions",
        sum(map(len, groups.values())),
        "measured",
        sum(map(len, pooled)),
    )
    print(
        "filter edges changes max",
        sum(t[0] for t in checks),
        sum(t[1] for t in checks),
        f"{max(t[2] for t in checks):.9f}",
    )
    for label, prefixes in [
        ("BLE", ["AMAR384", "AMAR705"]),
        ("SAV", ["AMAR509", "AMAR679"]),
        ("all", list({s[0] for s in scores})),
    ]:
        parts = [(b, q) for station, b, q in scores if station in prefixes]
        print(label, "qualifying passed", len(parts), sum(q for b, q in parts))
        if parts:
            print("balanced", round(np.mean([b for b, q in parts]), 5))
    values = np.array([s[1] for s in scores])
    if len(values) > 1:
        means = [np.delete(values, i).mean() for i in range(len(values))]
        samples = (
            np.random.default_rng(2795)
            .choice(values, (10000, len(values)), replace=True)
            .mean(1)
        )
        print(
            "leave-one and date bootstrap",
            *(
                f"{x:.5f}"
                for x in (min(means), max(means), *np.quantile(samples, [0.025, 0.975]))
            ),
        )
    if matched:
        d = np.concatenate(matched)
        print(
            "matched dates links positive median",
            len(matched),
            len(d),
            sum(d > 0),
            round(np.median(d), 5),
        )
    for label, kind in [("mirror", True), ("stable", False)]:
        r = np.concatenate(pooled).view(np.recarray)
        m = r.echo == kind
        er = abs(r.Z - np.where(r.echo, r.D, 0))
        rival = abs(r.Z - np.where(r.echo, 0, r.D))
        print(
            label,
            "n wins error alternative root",
            sum(m),
            sum((rival - er > 1e-12) & m),
            *(f"{np.median(a[m]):.5f}" for a in [er, rival, abs(r.root - r.Z)]),
        )
    print(
        "chosen root-only changed stronger-single",
        sum(rival - er > 1e-12),
        sum(
            np.where(
                abs(r.root - r.D) < abs(r.root),
                abs(r.Z) - abs(r.Z - r.D),
                abs(r.Z - r.D) - abs(r.Z),
            )
            > 1e-12
        ),
        sum((abs(r.root - r.D) < abs(r.root)) != r.echo),
        max(
            sum(abs(r.Z) - abs(r.Z - r.D) > 1e-12),
            sum(abs(r.Z - r.D) - abs(r.Z) > 1e-12),
        ),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
