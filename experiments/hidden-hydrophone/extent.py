"""Check a necessary finite-spacing gap bound on each retained candidate, including abstentions."""

from collections import defaultdict
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa: E402
import predict as p  # noqa: E402
import projection  # noqa: E402
from identity import needed  # noqa: E402

LEVELS = [0.125, 0.25, 0.5, 1.0]


def cases(folder):
    for f, h, _ in p.recordings(folder / "input"):
        yield f, h, "development"
    for meta in panel.inventory():
        f = folder / "panel" / meta["file"]
        panel.verify(f, meta)
        yield f, int(meta["depth"]), "panel"


def process(f, h):
    base, x, y, mast = p.filtered(f, [2, 1, 3, 0])
    _, t, unit, _ = p.direction(base, x, y)
    *_, links = p.repeated(t, unit)
    early = np.array([t[i] for i, _, _ in links], int)
    late = np.array([t[j] for _, j, _ in links], int)
    ticks = np.r_[early, late]
    with redirect_stdout(io.StringIO()):
        chosen = projection.classify(
            f, h, np.column_stack((early, late)), base, x, y, mast
        )
    kind = np.where(
        np.isin(early, chosen.a[chosen.echo]),
        "mirror",
        np.where(np.isin(early, chosen.a), "stable", "abstain"),
    )
    obs = [p.lead(base, ch, ticks) for ch in [mast, x, y]]
    delays = np.stack([r[0] for r in obs]).reshape(3, 2, -1)
    quality = np.stack([r[1] for r in obs]).reshape(6, -1).all(0)
    coef = np.stack([r[2] for r in obs]).reshape(6, -1).min(0)
    raw = sf.read(f)[0]
    clipped = (
        (abs(raw[ticks[:, None] + np.arange(-24, 40)]) >= 0.999)
        .any(axis=(1, 2))
        .reshape(2, -1)
        .any(0)
    )
    high = (~clipped) & (coef >= 0.90) & quality
    a = late - early
    b = a - (delays[:, 1] - delays[:, 0])
    assert np.all(b > 0)
    bound = needed(a, b, 0.56 / (h - 20))
    loose = needed(a, b, 0.65 / (h - 50))
    for lim, ratio in [(bound, 0.56 / (h - 20)), (loose, 0.65 / (h - 50))]:
        conflict = (
            np.log(np.maximum(a, b) - 0.5) - np.log(np.minimum(a, b) + 0.5) > ratio
        )
        assert np.array_equal(conflict, lim > 0.5)
    return early, kind, quality, high, bound[0], bound.max(0), loose.max(0)


def run(folder, out):
    groups = defaultdict(list)
    with out.open("x", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "file",
                "scope",
                "quality",
                "choice",
                "count",
                "mast_half",
                "loose_half",
                *[f"min_gt_{v}" for v in LEVELS],
                "max_loose",
                "peak_sample",
            ]
        )
        for f, h, scope in cases(folder):
            early, kind, good, high, mast, bound, loose = process(f, h)
            print(
                f.name, len(kind), "quality", sum(good), "high", sum(high), flush=True
            )
            for label, mask in [
                ("all", np.ones(len(kind), bool)),
                ("pass", good),
                ("high", high),
            ]:
                for name in ["any", "mirror", "stable", "abstain"]:
                    keep = mask if name == "any" else mask & (kind == name)
                    counts = [
                        int(sum(keep)),
                        int(sum(mast[keep] > 0.5)),
                        int(sum(loose[keep] > 0.5)),
                        *(int(sum(bound[keep] > v)) for v in LEVELS),
                    ]
                    groups[scope, label, name].append(counts)
                    peak = early[keep][loose[keep].argmax()] if keep.any() else "-"
                    writer.writerow(
                        [
                            f.name,
                            scope,
                            label,
                            name,
                            *counts,
                            f"{loose[keep].max(initial=0):.6f}",
                            peak,
                        ]
                    )
    print("scope quality choice count mast.5 loose.5 base.125 .25 .5 1")
    for key, vals in groups.items():
        if key[1] == "all" and key[2] != "any":
            continue
        total = np.array(vals)
        print(*key, *total.sum(0))
        if key[1:] == ("high", "any"):
            print(
                "files >=5 loose",
                sum(total[:, 2] >= 5),
                "minimum primary survivors after one file",
                sum(total[:, 5]) - max(total[:, 5]),
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
