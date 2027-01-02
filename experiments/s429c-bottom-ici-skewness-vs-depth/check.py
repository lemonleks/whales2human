#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s429c-bottom-ici-skewness-vs-depth (no numpy)."""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


def median_py(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 == 1 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def pct_py(s_sorted, q):
    pos = (len(s_sorted) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return s_sorted[lo] if lo == hi else s_sorted[lo] + (pos - lo) * (s_sorted[hi] - s_sorted[lo])


def avg_ranks_py(vals):
    indexed = sorted(enumerate(vals), key=lambda kv: kv[1])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = r
        i = j + 1
    return ranks


def spearman_py(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den > 1e-12 else None


def load_s429c_py(data_dir: Path):
    listed = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                listed.add(parts[1])
    raw = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in listed:
                continue
            try:
                tv, zv = float(parts[1]), float(parts[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw[tag].append((tv, zv))
    out = {}
    for tag, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        out[tag] = ([p[0] for p in pts], [p[1] for p in pts])
    return out


def split_segs_py(t, z, min_z):
    if len(t) < 30:
        return []
    starts, ends = [0], []
    for i in range(len(t) - 1):
        if t[i + 1] - t[i] > 120.0:
            ends.append(i)
            starts.append(i + 1)
    ends.append(len(t) - 1)
    return [(i, j + 1) for i, j in zip(starts, ends) if (j - i + 1) >= 30 and (t[j] - t[i]) >= 300.0 and max(z[i : j + 1]) >= min_z]


def agg_py(tvals, n_items, by_day):
    if not tvals:
        return 0, 0, None
    if by_day:
        d = defaultdict(list)
        for tag, v in tvals.items():
            k = tag[:-1] if tag and tag[-1].isalpha() else tag
            d[k].append(v)
        arr = [sum(d[k]) / len(d[k]) for k in sorted(d)]
    else:
        arr = [tvals[k] for k in sorted(tvals)]
    return len(arr), n_items, sum(arr) / len(arr)


def eval_spec_py(clicks, spec):
    min_z = 400.0 if spec == "G3" else 200.0
    thr = 0.85 if spec == "G1" else 0.80
    lo_ici = 0.50 if spec == "G4" else 0.20
    tvals, n_items = {}, 0
    for tag in sorted(clicks):
        t, z = clicks[tag]
        pts = []
        for i, j in split_segs_py(t, z, min_z):
            ts, zs = t[i:j], z[i:j]
            mz = max(zs)
            tb = [ts[k] for k, v in enumerate(zs) if v >= thr * mz]
            zb = [v for v in zs if v >= thr * mz]
            if len(tb) < 21:
                continue
            u = [tb[k + 1] - tb[k] for k in range(len(tb) - 1) if lo_ici < (tb[k + 1] - tb[k]) <= 2.50]
            if len(u) < 20:
                continue
            lu = sorted(math.log(x) for x in u)
            q25, q50, q75 = pct_py(lu, 25.0), pct_py(lu, 50.0), pct_py(lu, 75.0)
            if q75 - q25 > 1e-12:
                pts.append((median_py(zb), (q75 + q25 - 2.0 * q50) / (q75 - q25)))
        if len(pts) >= 6:
            rho = spearman_py([a[0] for a in pts], [a[1] for a in pts])
            if rho is not None:
                tvals[tag] = rho
                n_items += len(pts)
    return agg_py(tvals, n_items, spec == "G2")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    clicks = load_s429c_py(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        u, it, m = eval_spec_py(clicks, spec)
        s = scored[spec]
        assert u == s["units"], f"{spec} units: {u} vs {s['units']}"
        assert it == s["items"], f"{spec} items: {it} vs {s['items']}"
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-11, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
