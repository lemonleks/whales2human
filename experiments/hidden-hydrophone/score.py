"""Open the mast channel only after verifying the serialized horizontal predictions."""

from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predict as p  # noqa:E402


def measure(folder, pairs):
    root = Path(__file__).resolve().parent
    pin = (root / "selection.txt").read_text().splitlines()[-1].split()[0]
    assert sha256(pairs.read_bytes()).hexdigest() == pin
    rows = np.genfromtxt(pairs, names=True, delimiter=",", encoding="ascii", dtype=None)
    data = []
    for path, h, _ in p.recordings(folder):
        match = rows[rows["file_"] == path.name]
        assert (match["H"] == h).all() and len(match) > 1
        a, b = match["a"], match["b"]
        peaks = np.stack([a, b]).reshape(-1)
        y, mast = p.filtered(path, [2, 0])
        obs, good, _ = p.lead(y, mast, peaks)
        raw = soundfile.read(path)[0]
        clipped = (np.abs(raw[peaks[:, None] + np.arange(-24, 40)]) >= 0.999).any(
            (1, 2)
        )
        ok = good.reshape(2, -1).all(0)
        cut = clipped.reshape(2, -1).any(0)
        actual = np.diff(obs.reshape(2, -1), axis=0)[0]
        out = np.rec.fromarrays(
            [
                match["file_"],
                a,
                b,
                match["u"],
                match["mirror"],
                match["free"],
                np.full(len(a), np.median(match["mirror"])),
                actual,
                ok,
                cut,
            ],
            names="file,a,b,u,mirror,free,constant,actual,ok,cut",
        )
        data.append(out)
    return data


def rotations(row, n, depth):
    count = len(row)
    g = (row.b - row.a) / p.FS
    off = 1 + (np.arange(n) % (count - 1))
    shifted = g[(np.arange(count)[None, :] - off[:, None]) % count]
    return np.abs(row.actual - p.change(row.u, shifted, depth))


def summary(rows, select, label):
    y = np.concatenate([r.actual[keep] for r, keep in zip(rows, select, strict=True)])
    predictions = np.concatenate(
        [
            np.stack([r.mirror, r.free, r.constant])[:, keep]
            for r, keep in zip(rows, select, strict=True)
        ],
        axis=1,
    )
    if not len(y):
        print(label, "none")
        return np.nan
    nrot = len(rows[0]) - 1 if label == "file" else 999
    errors = np.concatenate(
        [
            rotations(r, nrot, 868 if r.file[0].startswith("AMAR384") else 790)[:, keep]
            for r, keep in zip(rows, select, strict=True)
        ],
        axis=1,
    )
    ctrl = np.median(errors, axis=1)
    model, free, fixed = np.median(np.abs(predictions - y), axis=1)
    zero = np.median(np.abs(y))
    gain = np.abs(y) - np.abs(predictions[0] - y)
    print(
        label,
        len(y),
        *(
            f"{v:.5f}"
            for v in [
                np.median(y),
                np.median(predictions[0]),
                model,
                zero,
                free,
                fixed,
                np.median(ctrl),
            ]
        ),
        "w/t/l",
        sum(gain > 1e-12),
        sum(abs(gain) <= 1e-12),
        sum(gain < -1e-12),
        "rotations no worse",
        sum(ctrl <= model + 1e-12),
        "/",
        nrot,
    )
    return zero - model


def main(folder, pairs):
    groups = measure(folder, pairs)
    print(
        "scope n medianObserved medianPredicted MAE_mirror zero free constant rotation"
    )
    for row in groups:
        print(
            row.file[0],
            "selected failed clipped clipped-kept",
            len(row),
            sum(~row.ok),
            sum(row.cut),
            sum(row.ok & row.cut),
        )
        summary([row], [row.ok], "file")
        print("bins", *np.bincount(row.a[row.ok] // (30 * p.FS), minlength=18))
    delta = {}
    for date in sorted({r.file[0][8:16] for r in groups}):
        sub = [r for r in groups if r.file[0][8:16] == date]
        print(date)
        gain = summary(sub, [r.ok for r in sub], "date")
        if sum(sum(r.ok) for r in sub) >= 30:
            delta[date] = gain
        summary(sub, [r.ok & ~r.cut for r in sub], "uncut")
        summary(sub, [np.ones(len(r), bool) for r in sub], "all-quality")
    summary(groups, [r.ok for r in groups], "pooled")
    summary(groups, [r.ok & ~r.cut for r in groups], "pooled-uncut")
    summary(groups, [np.ones(len(r), bool) for r in groups], "pooled-all-quality")
    for skip in groups:
        keep = [r for r in groups if r is not skip]
        diff = summary(keep, [r.ok for r in keep], "omit-" + skip.file[0])
        print("gain", round(diff, 5))
    for skip in delta:
        others = [value for key, value in delta.items() if key != skip]
        if others:
            print("equal-date gain omitting", skip, round(np.mean(others), 5))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
