"""Descriptive checks on the spent sample. No model selection or new verdict."""

import gzip
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snell_audit as audit


def profile_errors(cache, profiles):
    """Mackenzie at every native 400-700 m level, minus the frozen interpolation."""
    cells = {"29.375,-78.375,": 868, "32.125,-77.375,": 790}
    values = {}
    for var in ("t", "s"):
        with gzip.open(cache / f"woa23_decav_{var}00an04.csv.gz", "rt") as stream:
            next(stream)
            depths = np.fromstring(next(stream).split(":")[1], sep=",")
            select = (depths >= 400) & (depths <= 700)
            for line in stream:
                if line.startswith(tuple(cells)):
                    h = next(value for prefix, value in cells.items() if line.startswith(prefix))
                    row = np.fromstring(line, sep=",")[2:]
                    values[h, var] = pd.Series(row[np.flatnonzero(select)], index=depths[select])
                    if (868, var) in values and (790, var) in values:
                        break
    for h, (levels, speeds) in profiles.items():
        t, s = values[h, "t"], values[h, "s"]
        z = t.index.to_numpy()
        delta = audit.speed(t, s, z) - np.interp(z, levels, speeds)
        print("WOA minus linear, m/s", h, delta.to_dict())
        assert len(z) == 9 and np.isfinite(delta).all()
        print("depth-weighted mean", np.trapezoid(delta, z) / (z[-1] - z[0]))


def replay(cache):
    minutes = audit.groups()
    bottom = pd.read_csv(audit.TABLES["../whale-minutes/recorders.csv"]).set_index("recorder").depth_m
    profiles = audit.profiles(cache)
    profile_errors(cache, profiles)
    for h, profile in profiles.items():
        grids = [audit.table(profile, invert) for invert in (False, True)]
        for name in audit.TEST:
            if bottom[name] != h:
                continue
            data = audit.observe(cache, name, minutes[name])
            rows = audit.localize(data, h, grids, 1530)
            # The primary table saves only nominal range. Recover the Snell range too.
            fits = audit.fit(grids[0], *audit.sample(rows))
            np.testing.assert_array_equal(fits[:, 0], rows.snell)
            rows["snell_range"] = fits[:, 1]
            yield rows


def comparisons(d):
    """Keep every frozen match and donor. Only change the units of the depth scores."""
    a, b, r = (d[col].to_numpy() for col in ("flat", "snell", "r"))
    nominal = (a - a.mean()) / a.std()
    fixed = (b - a.mean()) / a.std()
    centered = (b - b.mean()) / a.std()
    own = (b - b.mean()) / b.std()
    scores = np.column_stack([nominal, fixed, centered, own])
    shift = (b.mean() - a.mean()) / a.std()
    day = d.group.to_numpy()
    bearing = np.rint(d.bearing.to_numpy() * 10).astype(int)
    pairs, effects = [], []
    for ids in d.groupby(["recording", "minute"]).indices.values():
        for i, j in combinations(ids, 2):
            if abs((bearing[i] - bearing[j] + 1800) % 3600 - 1800) <= 200:
                continue
            pairs.append(
                [r[i], r[j], nominal[i], nominal[j], fixed[i], fixed[j], d.snell_range[i], d.snell_range[j]]
            )
            pools = [(day != day[k]) & (r >= r[k] * 0.9) & (r <= r[k] * 1.1) for k in (i, j)]
            if min(mask.sum() for mask in pools) < 20:
                continue
            left, right = (scores[mask].mean(0) for mask in pools)
            excess = scores[i] * scores[j] - left * right
            # Both products include the same squared shift. Only a cross term survives.
            cross = shift * (centered[i] + centered[j] - left[2] - right[2])
            effects.append([*excess, cross])
    print(d.unit.iloc[0], "n, mean shift (m), SDs", len(a), b.mean() - a.mean(), a.std(), b.std())
    print("track correlations flat/r, Snell/r, Snell/refit", corr(a, r), corr(b, r), corr(b, d.snell_range))
    return np.array(pairs), np.array(effects).reshape(-1, 5)


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def summary(pairs, effects):
    if len(effects):
        flat, fixed, centered, own, cross = effects.mean(0)
        np.testing.assert_allclose(fixed - centered, cross, atol=1e-12)
        print("supported, flat, fixed, centered, own", len(effects), flat, fixed, centered, own)
        terms = np.array([cross, centered - own, own - flat])
        print("mean, spread, remaining", terms, "shares", terms / (fixed - flat))
    for name, p in (("all", pairs), ("both near", pairs[(pairs[:, :2] < 2500).all(1)])):
        if len(p) < 2:
            continue
        # Both orders give identical endpoint marginals even for asymmetric track IDs.
        r, flat, snell, refit = (p[:, k : k + 2].reshape(-1) for k in (0, 2, 4, 6))

        def partner(x):
            return x.reshape(-1, 2)[:, ::-1].reshape(-1)

        print(name, len(p), "range r", corr(r, partner(r)), "refitted range r", corr(refit, partner(refit)))
        for model, z, x in (("1500", flat, r), ("Snell", snell, refit)):
            residual = z - np.polyval(np.polyfit(r, z, 1), r)
            print(
                model,
                "depth/r, depth/own range, pair r, detrended r",
                corr(z, r),
                corr(z, x),
                corr(z, partner(z)),
                corr(residual, partner(residual)),
            )


def main(cache):
    audit.verify(cache)
    results, tracks = [], []
    for rows in replay(cache):
        tracks.append(rows[["flat", "snell", "r", "snell_range"]])
        case = comparisons(rows)
        summary(*case)
        results.append(case)
    pairs, effects = (np.concatenate(blocks) for blocks in zip(*results))
    assert (len(pairs), len(effects)) == (3598, 3558)
    np.testing.assert_allclose(effects.mean(0)[:2], [0.20961930, 0.66603867], atol=1e-8)
    all_rows = pd.concat(tracks)
    assert len(all_rows) == 6342
    print("Pooled, raw track-minute correlations", len(all_rows))
    print(all_rows.corr())
    summary(pairs, effects)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
