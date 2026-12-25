#!/usr/bin/env python3
"""Within-dive initial-descent depth-click-pace scaling across 7 regions (S429C).

Implements experiments/s429c-descent-click-pace-ramp/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_meta(path: Path) -> dict[str, str]:
    if sha256_file(path) != SHA_TAGS:
        raise ValueError("SHA mismatch ListOfTagsUsed.txt")
    meta = {}
    with path.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.strip().split()
            if len(p) >= 3:
                meta[p[1].strip('"')] = p[2].strip('"')
    return meta


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError("SHA mismatch clall.txt")
    rt: dict[str, list[float]] = defaultdict(list)
    rz: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4 or p[1] == "NA" or p[3] == "NA":
                continue
            try:
                tv, zv = float(p[1]), float(p[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                tg = p[2].strip('"')
                rt[tg].append(tv)
                rz[tg].append(zv)
    out = {}
    for tg in sorted(rt):
        t = np.asarray(rt[tg], dtype=np.float64)
        z = np.asarray(rz[tg], dtype=np.float64)
        o = np.argsort(t, kind="mergesort")
        out[tg] = (t[o], z[o])
    return out


def extract_descents(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    subset: set[str] | None,
    max_z_frac: float | None = None,
    min_ints: int = 30,
) -> dict[str, list[tuple[np.ndarray, np.ndarray]]]:
    by_tag = {}
    for tag, (t, z) in clall.items():
        if subset is not None and tag not in subset:
            continue
        n = len(t)
        if n < min_ints + 2:
            continue
        g = np.diff(t)
        breaks = np.where(g > 600.0)[0]
        ds = np.r_[0, breaks + 1]
        de = np.r_[breaks + 1, n]
        did = np.empty(n, dtype=np.int32)
        dmax = np.empty(len(ds), dtype=np.float64)
        for di, (s, e) in enumerate(zip(ds, de)):
            did[s:e] = di
            dmax[di] = float(np.max(z[s:e]))

        keep = (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)
        tu, zu, du = t[keep], z[keep], did[keep]
        if len(tu) < min_ints + 1:
            continue

        same = du[1:] == du[:-1]
        ici = np.diff(tu)
        z0, z1 = zu[:-1], zu[1:]
        tm = 0.5 * (tu[:-1] + tu[1:])
        zm = 0.5 * (z0 + z1)
        di_int = du[:-1]
        dm = dmax[di_int]
        valid = same & (z0 >= 0.0) & (z1 >= 0.0) & (ici > 0.20) & (ici <= 2.50) & (dm >= 200.0)
        if not np.any(valid):
            continue

        vd = di_int[valid]
        vt = tm[valid]
        vz = zm[valid]
        vl = np.log(ici[valid])
        vdm = dm[valid]
        _, s_idx = np.unique(vd, return_index=True)
        e_idx = np.r_[s_idx[1:], len(vd)]

        dives = []
        for s, e in zip(s_idx, e_idx):
            tt = vt[s:e]
            t0 = float(tt[0])
            mask = tt <= (t0 + 300.0)
            if max_z_frac is not None:
                mask &= vz[s:e] <= (max_z_frac * vdm[s])
            zw = vz[s:e][mask]
            if len(zw) < min_ints:
                continue
            if float(zw[-1] - zw[0]) < 50.0:
                continue
            dives.append((zw / 1000.0, vl[s:e][mask]))
        if dives:
            by_tag[tag] = dives
    return by_tag


def rankdata_avg(x: np.ndarray) -> np.ndarray:
    xr = np.round(x, 12)
    order = np.argsort(xr, kind="mergesort")
    ranks = np.empty(len(xr), dtype=np.float64)
    sx = xr[order]
    n = len(xr)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and sx[j + 1] == sx[i]:
            j += 1
        ranks[order[i : j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    dx = x - x.mean()
    dy = y - y.mean()
    den = float(np.dot(dx, dx))
    return float(np.dot(dx, dy) / den) if den > 0.0 else 0.0


def spearman_r(x: np.ndarray, y: np.ndarray) -> float:
    rx, ry = rankdata_avg(x), rankdata_avg(y)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    den = math.sqrt(float(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / den) if den > 0.0 else 0.0


def eval_cohort(
    by_tag: dict[str, list[tuple[np.ndarray, np.ndarray]]],
    meta: dict[str, str] | None = None,
    use_spearman: bool = False,
    n_shifts: int = 500,
    seed: int = 20261224,
) -> dict:
    tags = sorted(by_tag.keys())
    n_tags = len(tags)
    n_dives = sum(len(by_tag[t]) for t in tags)
    n_ints = sum(len(x) for t in tags for x, _ in by_tag[t])

    tag_means = np.empty(n_tags, dtype=np.float64)
    tag_map = {}
    for ti, tg in enumerate(tags):
        vals = [spearman_r(x, y) if use_spearman else ols_slope(x, y) for x, y in by_tag[tg]]
        m = float(np.mean(vals))
        tag_means[ti] = m
        tag_map[tg] = m

    b_tag = float(tag_means.mean())
    pos_tags = int(np.sum(tag_means > 0.0))

    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(10000, n_tags))
    p_tag = float((1 + np.sum(np.abs(signs @ tag_means) / n_tags >= abs(b_tag) - 1e-15)) / 10001)
    idx = rng.integers(0, n_tags, size=(2000, n_tags))
    lo, hi = np.quantile(tag_means[idx].mean(axis=1), [0.025, 0.975], method="linear")

    rng_s = np.random.default_rng(seed)
    null_means = np.zeros(n_shifts, dtype=np.float64)
    for tg in tags:
        dlist = by_tag[tg]
        w = 1.0 / (n_tags * len(dlist))
        for x, y in dlist:
            m = len(x)
            if use_spearman:
                rx, ry = rankdata_avg(x), rankdata_avg(y)
                dx, dy = rx - rx.mean(), ry - ry.mean()
                nx = math.sqrt(float(np.dot(dx, dx)))
                ny = math.sqrt(float(np.dot(dy, dy)))
                if nx == 0.0 or ny == 0.0:
                    continue
                ux, uy = dx / nx, dy / ny
                offs = rng_s.integers(1, m, size=n_shifts)
                vals = np.array([float(np.dot(ux, np.roll(uy, int(o)))) for o in offs], dtype=np.float64)
            else:
                dx = x - x.mean()
                den = float(np.dot(dx, dx))
                if den == 0.0:
                    continue
                ux = dx / den
                offs = rng_s.integers(1, m, size=n_shifts)
                vals = np.array([float(np.dot(ux, np.roll(y, int(o)))) for o in offs], dtype=np.float64)
            null_means += w * vals
    nm = float(null_means.mean())
    p_shift = float((1 + np.sum(np.abs(null_means - nm) >= abs(b_tag - nm) - 1e-15)) / (n_shifts + 1))

    res = {
        "n_tags": n_tags,
        "n_dives": n_dives,
        "n_intervals": n_ints,
        "b_tag": b_tag,
        "pos_tags": pos_tags,
        "p_tag": p_tag,
        "p_shift": p_shift,
        "ci_lo": float(lo),
        "ci_hi": float(hi),
    }
    if meta is not None:
        reg_v: dict[str, list[float]] = defaultdict(list)
        for tg in tags:
            if tg in meta:
                reg_v[meta[tg]].append(tag_map[tg])
        regs = {}
        for r in sorted(reg_v):
            a = np.asarray(reg_v[r], dtype=np.float64)
            regs[r] = {"n_tags": len(a), "mean": float(a.mean()), "pos": int(np.sum(a > 0.0)), "neg": int(np.sum(a < 0.0))}
        res["regions"] = regs
        res["b_region"] = float(np.mean([v["mean"] for v in regs.values()]))
        res["same_sign_regions"] = sum(1 for v in regs.values() if v["mean"] * b_tag > 0.0)
        res["n_regions"] = len(regs)
    return res


def decide_verdict(p1: dict, g1: dict) -> str:
    if (
        abs(p1["b_tag"]) >= 0.05
        and p1["p_tag"] <= 0.01
        and p1["p_shift"] <= 0.01
        and p1["same_sign_regions"] >= 5
        and (p1["b_tag"] * g1["b_tag"]) > 0.0
        and g1["p_tag"] <= 0.025
        and g1["p_shift"] <= 0.025
    ):
        return "DESCENT_DEPTH_COUPLED"
    if p1["p_tag"] > 0.05 or p1["p_shift"] > 0.05 or abs(p1["b_tag"]) < 0.02:
        return "NOT_SUPPORTED"
    return "INCONCLUSIVE"


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    bn, bp = {}, {}
    for t in range(30):
        tg = f"tag_{t:02d}"
        dn, dp = [], []
        for _ in range(5):
            n = 100
            z = np.linspace(0.1, 0.5, n) + np.cumsum(rng.normal(0.0, 0.005, size=n))
            y = np.zeros(n)
            for i in range(1, n):
                y[i] = 0.8 * y[i - 1] + rng.normal(0.0, 0.04)
            dn.append((z, y))
            dp.append((z, y + 0.40 * z))
        bn[tg], bp[tg] = dn, dp
    rn = eval_cohort(bn, n_shifts=200, seed=101)
    rp = eval_cohort(bp, n_shifts=200, seed=102)
    print(f"  [AR(1) null]   b_tag={rn['b_tag']:+.4f}, p_tag={rn['p_tag']:.4f}, p_shift={rn['p_shift']:.4f}")
    print(f"  [Planted +.40] b_tag={rp['b_tag']:+.4f}, p_tag={rp['p_tag']:.4f}, p_shift={rp['p_shift']:.4f}")
    assert rn["p_shift"] > 0.10 and rp["p_shift"] < 0.01 and abs(rp["b_tag"] - 0.40) < 0.08
    print("Self-test PASSED.")


def fmt(label: str, r: dict) -> str:
    return (
        f"{label:28s} | tags={r['n_tags']:3d} dives={r['n_dives']:4d} ints={r['n_intervals']:6d} | "
        f"b_tag={r['b_tag']:+.4f} (pos={r['pos_tags']}/{r['n_tags']}) | "
        f"p_tag={r['p_tag']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    d = Path(args.data_dir)
    meta = load_meta(d / "ListOfTagsUsed.txt")
    clall = load_clall(d / "clall.txt")
    listed = set(meta.keys())

    d300 = extract_descents(clall, listed, max_z_frac=None, min_ints=30)
    d75 = extract_descents(clall, listed, max_z_frac=0.75, min_ints=20)
    dall = extract_descents(clall, None, max_z_frac=None, min_ints=30)

    p1 = eval_cohort(d300, meta=meta, use_spearman=False)
    g1 = eval_cohort(d75, meta=meta, use_spearman=False)
    g2 = eval_cohort(d300, meta=meta, use_spearman=True)
    g3 = eval_cohort(dall, meta=None, use_spearman=False)

    verdict = decide_verdict(p1, g1)
    print("=== S429C INITIAL-DESCENT DEPTH-CLICK-PACE SCALING ===")
    print(fmt("P1: 300s descent OLS", p1))
    print(f"  Equal-region mean (7 regions): b_region={p1['b_region']:+.4f}, same_sign={p1['same_sign_regions']}/{p1['n_regions']}")
    for reg, rv in p1["regions"].items():
        print(f"    {reg:15s}: n={rv['n_tags']:2d}, mean={rv['mean']:+.4f} (pos={rv['pos']}, neg={rv['neg']})")
    print(fmt("G1: strict transit <=0.75", g1))
    print(fmt("G2: Spearman rho", g2))
    print(fmt("G3: all tags OLS", g3))
    print(f"\nVERDICT: {verdict}")

    out = {"p1": p1, "g1_transit": g1, "g2_spearman": g2, "g3_all": g3, "verdict": verdict}
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
