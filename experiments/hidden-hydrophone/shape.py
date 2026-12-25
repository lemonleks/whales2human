"""Is an inverted waveform more similar than its matched neighbor?"""

import csv
from pathlib import Path
import sys
from collections import defaultdict
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa:E402
import predict as p  # noqa:E402
from transfer import grouped  # noqa:E402


def blocks(r, x, y):
    t = r.a
    gap = r.b - t
    unit = np.column_stack((x, y)) / np.hypot(x, y)[:, None]
    free = np.ones(len(t), bool)
    groups = []
    for i in range(len(t)):
        if not free[i]:
            continue
        for j in range(i + 1, len(t)):
            if t[j] - t[i] > 5 * p.FS:
                break
            if (
                free[j]
                and abs(r.u[j] - r.u[i]) <= 0.1
                and unit[j] @ unit[i] >= p.COS
                and 250 * abs(gap[j] - gap[i]) <= 4000 + t[j] - t[i]
            ):
                free[j] = False
                groups.append((i, j))
                break
    return np.array(groups, dtype=int).reshape(-1, 2)


def scores(c, a, b):
    idx = np.arange(-16, 32)
    early = c[a[:, None] + idx]
    late = c[b[:, None, None] + idx + np.arange(-4, 5)[:, None]]
    norm = np.linalg.norm(early, axis=1)[:, None] * np.linalg.norm(late, axis=2)
    dots = (early[:, None, :] * late).sum(2)
    corr = np.divide(dots, norm, where=norm > 0, out=np.zeros_like(dots))
    inv, pos = -corr.min(1), corr.max(1)
    values = np.array([inv, pos, np.maximum(inv, pos)]).reshape(3, -1, 2).mean(2)
    return *values, int(sum(c[a] * c[b] < 0))


def compare(d):
    return [sum(d > 1e-12), sum(abs(d) <= 1e-12), sum(d < -1e-12)]


def run(folder, frozen, features, out):
    kept = grouped(frozen)
    index = {}
    with features.open() as f:
        for row in csv.DictReader(f):
            index[row["recording"], int(row["a"]), int(row["b"])] = (
                float(row["xa"]),
                float(row["ya"]),
            )
    assert len(index) == 47911
    log = defaultdict(dict)
    with out.open("x", newline="") as dest:
        w = csv.writer(dest, lineterminator="\n")
        w.writerow(
            "file class assigned unmatched blocks inv ties loss sign sign_ties sign_loss absolute abs_ties abs_loss opposite crossed".split()
        )
        for meta in panel.inventory():
            name = meta["file"]
            path = folder / name
            panel.verify(path, meta)
            (c,) = p.filtered(path, [2])
            record = np.array(kept[name], dtype="i8,i8,f8,f8,f8,?,f8,f8").view(
                np.recarray
            )
            record.dtype.names = tuple("a,b,g,u,z,echo,D,root".split(","))
            for label, tag in [("mirror", True), ("stable", False)]:
                r = record[record.echo == tag]
                xy = np.array(
                    [index[name, i, j] for i, j in zip(r.a, r.b, strict=True)]
                ).reshape(-1, 2)
                groups = blocks(r, *xy.T)
                a = r.a[groups].ravel()
                b = r.b[groups].ravel()
                inv, pos, mag, opp = scores(c, a, b)
                mix, _, mag_mix, opp_mix = scores(c, a, r.b[groups[:, ::-1]].ravel())
                values = [
                    len(r),
                    len(r) - 2 * len(groups),
                    len(groups),
                    *compare(inv - mix),
                    *compare(inv - pos),
                    *compare(mag - mag_mix),
                    opp,
                    opp_mix,
                ]
                w.writerow([name, label, *values])
                log[label][name] = values
            print(name, flush=True)
    passed = {}
    for label, rows in log.items():
        print(label, "totals", *np.sum(list(rows.values()), axis=0))
        good = {k: v for k, v in rows.items() if v[2] >= 20}
        passed[label] = {k: int(min(v[3], v[6]) >= 0.6 * v[2]) for k, v in good.items()}
        print(label, "eligible passed", len(good), sum(passed[label].values()))
        if len(good) > 1:
            rates = np.array([[v[i] / v[2] for i in [3, 6, 9]] for v in good.values()])
            deleted = (rates.sum(0) - rates) / (len(good) - 1)
            for col, kind in enumerate(["inverted", "sign", "absolute"]):
                print(
                    kind,
                    "mean delete-min delete-max",
                    *(
                        f"{x:.6f}"
                        for x in [
                            rates[:, col].mean(),
                            deleted[:, col].min(),
                            deleted[:, col].max(),
                        ]
                    ),
                )
    both = passed["mirror"].keys() & passed["stable"].keys()
    print(
        "both eligible, mirror passed, stable passed",
        len(both),
        *(sum(rows[k] for k in both) for rows in passed.values()),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
