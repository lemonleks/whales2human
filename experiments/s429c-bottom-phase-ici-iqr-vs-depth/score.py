#!/usr/bin/env python3
"""Score Within-whale bottom-phase depth vs. click-interval spread IQR(ln ICI) in S429C on reused S429C."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}
SEED = 202612332
N_PERM = 10000
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def load_s429c(data_dir: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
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
                t, z = float(parts[1]), float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                raw[tag].append((t, z))
    out = {}
    for tag, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        out[tag] = (np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float))
    return out


def split_segments(t: np.ndarray, z: np.ndarray, min_z: float = 200.0) -> list[tuple[int, int]]:
    if len(t) < 30:
        return []
    e = np.flatnonzero(np.diff(t) > 120.0)
    starts = np.concatenate(([0], e + 1))
    ends = np.concatenate((e, [len(t) - 1]))
    return [
        (int(i), int(j) + 1)
        for i, j in zip(starts, ends)
        if (j - i + 1) >= 30 and (t[j] - t[i]) >= 300.0 and float(np.max(z[i : j + 1])) >= min_z
    ]


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        ranks[order[i : j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None


def unit_stats(tag_vals: dict[str, float], n_items: int, by_day: bool, seed: int) -> dict:
    if not tag_vals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    if by_day:
        d = defaultdict(list)
        for tag, v in tag_vals.items():
            d[day_id(tag)].append(v)
        arr = np.asarray([float(np.mean(d[k])) for k in sorted(d)], float)
    else:
        arr = np.asarray([tag_vals[k] for k in sorted(tag_vals)], float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def segment_value(ts, zs, spec):
    max_z = float(np.max(zs))
    if max_z < (400.0 if spec == "G3" else 200.0):
        return None
    frac = 0.85 if spec == "G1" else 0.80
    idx = np.flatnonzero(zs >= frac * max_z)
    if len(idx) < 21:
        return None
    tb, zb = ts[idx], zs[idx]
    dt = np.diff(tb)
    lo_ici = 0.50 if spec == "G4" else 0.20
    u = dt[(dt > lo_ici) & (dt <= 2.50)]
    if len(u) < 20:
        return None
    lu = np.log(u)
    q75, q25 = np.percentile(lu, [75.0, 25.0])
    return (float(np.median(zb)), float(q75 - q25))


def evaluate_spec(clicks, spec: str, seed: int) -> dict:
    tvals, n_items = {}, 0
    for tag in sorted(clicks):
        t, z = clicks[tag]
        pts = []
        for i, j in split_segments(t, z, 400.0 if spec == "G3" else 200.0):
            v = segment_value(t[i:j], z[i:j], spec)
            if v is not None:
                pts.append(v)
        if len(pts) >= 6:
            rho = spearman_rho([a[0] for a in pts], [a[1] for a in pts])
            if rho is not None:
                tvals[tag] = rho
                n_items += len(pts)
    return unit_stats(tvals, n_items, by_day=(spec == "G2"), seed=seed)

def self_test() -> None:
    clicks = {}
    for ti in range(10):
        ts, zs = [], []
        t_cur = 0.0
        for s in range(8):
            max_z = 300.0 + 40.0 * s
            # 600 clicks spanning >350s with increasing spread/depth/pauses
            for k in range(300):
                ts.append(t_cur)
                zs.append(max_z)
                t_cur += 0.9 if k % 2 == 0 else (0.9 + 0.05 * s)
            for k in range(300):
                ts.append(t_cur)
                zs.append(max_z if k < 299 else max_z * (0.3 + 0.06 * s))
                t_cur += 0.55 if k % 2 == 0 else (0.55 + 0.05 * s)
                if k in (50, 100, 150) and s > 2:
                    t_cur += 12.0 * (s - 2)
            t_cur += 300.0 + 100.0 * s
        clicks[f"sw26_{ti:03d}a"] = (np.array(ts, float), np.array(zs, float))
    res = evaluate_spec(clicks, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None, res
    print("SELF_TEST_PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    for fn, exp in SHAS.items():
        if sha256_file(args.data_dir / fn) != exp:
            raise ValueError(f"SHA256 mismatch for {fn}")
    clicks = load_s429c(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(clicks, spec, SEED + idx * 100)
    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G3", "G4")]
    passed = (
        p1["mean_stat"] is not None
        and p1["units"] >= 6
        and p1["p_val"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["units"] >= 6
            and x["p_val"] < 0.01
            and x["mean_stat"] * p1["mean_stat"] > 0
            for x in gate
        )
    )
    out["verdict"] = "EXPLORATORY_SIGNAL" if passed else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
