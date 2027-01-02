"""Post-score diagnostic only: reasons for unusable bins and same-center sensitivity.
It does not alter or rescue the frozen primary decision.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("frozen_score", BASE / "score.py")
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)


def boot(v: np.ndarray) -> tuple[float, float, float]:
    r = np.random.default_rng(1)
    b = v[r.integers(len(v), size=(5000, len(v)))].mean(axis=1)
    lo, hi = np.quantile(b, [0.025, 0.975])
    return float(v.mean()), float(lo), float(hi)


def tag_sensitivity(g: np.ndarray) -> tuple[float, float] | None:
    if len(g) < 200:
        return None
    windows = np.lib.stride_tricks.sliding_window_view(g, 13)
    good = ((windows >= .1) & (windows <= 4)).all(axis=1)
    mids = 6 + np.flatnonzero(good)
    if not len(mids):
        return None
    usual = np.median(np.c_[windows[good, :5], windows[good, 8:]], axis=1)
    u = g[mids] - usual
    b = np.digitize(usual, score.EDGES)
    valid = np.zeros(len(g), bool)
    bins_at = np.full(len(g), -1)
    u_at = np.zeros(len(g))
    valid[mids], bins_at[mids], u_at[mids] = True, b, u
    points = []
    for k in sorted(set(int(x) for x in b if 0 < x < len(score.EDGES))):
        center = mids[b == k]
        if len(center) < 60:
            continue
        same = center[(center > 0) & (center + 1 < len(g))]
        same = same[valid[same - 1] & valid[same + 1] &
                    (bins_at[same - 1] == k) & (bins_at[same + 1] == k)]
        if len(same) == 0:
            continue
        ux = u_at[same]
        e = ux - (u_at[same - 1] + u_at[same + 1]) / 2
        sd_u = float(np.sqrt(np.mean((ux - ux.mean()) ** 2)))
        sd_e = float(np.sqrt(np.mean((e - e.mean()) ** 2) / 1.5))
        if sd_u > 0 and sd_e > 0:
            points.append((float(np.median(usual[b == k])), sd_u, sd_e, len(same)))
    if len(points) < 4 or np.ptp(np.log([p[0] for p in points])) < np.log(1.6):
        return None
    x = np.log([p[0] for p in points])
    return (float(np.polyfit(x, np.log([p[1] for p in points]), 1)[0]),
            float(np.polyfit(x, np.log([p[2] for p in points]), 1)[0]))


def main() -> None:
    raw = score.load(Path(sys.argv[1]))
    counts = {"gamma_or_lag": 0, "q": 0, "e_empty": 0,
              "e_variance": 0, "implied_variance": 0}
    tags_all, tags_same, tags_plain = [], [], []
    all_bins = same_bins = same_centers = 0
    for tag, times in raw.items():
        g = np.diff(times)
        if len(g) < 200:
            continue
        windows = np.lib.stride_tricks.sliding_window_view(g, 13)
        good = ((windows >= .1) & (windows <= 4)).all(axis=1)
        mids = 6 + np.flatnonzero(good)
        if not len(mids):
            continue
        usual = np.median(np.c_[windows[good, :5], windows[good, 8:]], axis=1)
        u = g[mids] - usual
        b = np.digitize(usual, score.EDGES)
        valid = np.zeros(len(g), bool)
        bins_at = np.full(len(g), -1)
        u_at = np.zeros(len(g))
        valid[mids], bins_at[mids], u_at[mids] = True, b, u
        p_all, p_same, p_plain = [], [], []
        for k in sorted(set(int(x) for x in b if 0 < x < len(score.EDGES))):
            center = mids[b == k]
            if len(center) < 60:
                continue
            all_bins += 1
            mu = float(u_at[center].mean())
            z = u_at[center] - mu
            g0 = float(np.mean(z * z))
            gamma = [g0]
            for lag in (1, 2):
                pair = center[(center + lag < len(g)) &
                              valid[np.minimum(center + lag, len(g) - 1)] &
                              (bins_at[np.minimum(center + lag, len(g) - 1)] == k)]
                gamma.append(float(np.mean((u_at[pair] - mu) *
                                           (u_at[pair + lag] - mu))) if len(pair) else np.nan)
            if g0 <= 0 or not np.isfinite(gamma).all():
                counts["gamma_or_lag"] += 1
                continue
            q = 1.5 - 2 * gamma[1] / g0 + .5 * gamma[2] / g0
            if q <= 0:
                counts["q"] += 1
                continue
            same = center[(center > 0) & (center + 1 < len(g))]
            same = same[valid[same - 1] & valid[same + 1] &
                        (bins_at[same - 1] == k) & (bins_at[same + 1] == k)]
            if not len(same):
                counts["e_empty"] += 1
                continue
            es = u_at[same] - (u_at[same - 1] + u_at[same + 1]) / 2
            ve = float(np.mean((es - es.mean()) ** 2))
            if ve <= 0:
                counts["e_variance"] += 1
                continue
            if q * g0 <= 0:
                counts["implied_variance"] += 1
                continue
            med = float(np.median(usual[b == k]))
            p_all.append((med, float(np.sqrt(g0))))
            ux = u_at[same]
            p_same.append((med, float(np.sqrt(np.mean((ux - ux.mean()) ** 2)))))
            p_plain.append((med, float(np.sqrt(ve / 1.5))) )
            same_bins += 1
            same_centers += len(same)
        def slope(points):
            if len(points) < 4 or np.ptp(np.log([p[0] for p in points])) < np.log(1.6):
                return None
            x = np.log([p[0] for p in points])
            return float(np.polyfit(x, np.log([p[1] for p in points]), 1)[0])
        a, b2, c = slope(p_all), slope(p_same), slope(p_plain)
        if a is not None:
            tags_all.append(a)
        if b2 is not None and c is not None:
            tags_same.append(b2)
            tags_plain.append(c)
    print(f"POSTHOC unusable candidate bins {sum(counts.values())}; reasons {counts}")
    print(f"POSTHOC same-center qualifying tags {len(tags_same)}; same-center bins {same_bins}; "
          f"same-center positions {same_centers}; primary-support all-u tags {len(tags_all)}")
    if tags_same:
        x, y = np.array(tags_same), np.array(tags_plain)
        print(f"POSTHOC beta_u_same_center {boot(x)} beta_e_same_center {boot(y)} "
              f"paired_delta {boot(x-y)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: posthoc.py <clall.txt>")
    main()
