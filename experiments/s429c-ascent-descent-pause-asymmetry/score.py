#!/usr/bin/env python3
"""Ascent vs. descent transit click-pause asymmetry across seven regions (S429C).

Implements experiments/s429c-ascent-descent-pause-asymmetry/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tag_meta(path: Path) -> dict[str, dict]:
    if sha256_file(path) != SHA_TAGS:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    meta = {}
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 5:
                meta[parts[1].strip('"')] = {"region": parts[2].strip('"')}
    return meta


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            ts, zs = parts[1], parts[3]
            if ts == "NA" or zs == "NA":
                continue
            try:
                tv, zv = float(ts), float(zs)
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                tag = parts[2].strip('"')
                raw_t[tag].append(tv)
                raw_z[tag].append(zv)
    out = {}
    for tag in sorted(raw_t.keys()):
        t = np.asarray(raw_t[tag], dtype=np.float64)
        z = np.asarray(raw_z[tag], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tag] = (t[order], z[order])
    return out


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    total = 1 << n
    cnt = 0
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def mc_sign_flip_p(vals: np.ndarray, n_flips: int, rng: np.random.Generator) -> float:
    obs = abs(float(np.mean(vals)))
    signs = rng.choice([-1.0, 1.0], size=(n_flips, len(vals)))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def boot_ci(vals: np.ndarray, n_boot: int, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def eval_cohort(
    tags_data: dict[str, tuple[np.ndarray, np.ndarray]],
    tag_meta: dict[str, dict],
    listed_only: bool,
    pause_thr: float,
    z_min_band: float | None,
    min_dive_z: float,
    min_clicks: int,
    min_span: float,
    seed: int,
) -> dict:
    by_tag: dict[str, list[float]] = defaultdict(list)
    asc_by_tag: dict[str, list[float]] = defaultdict(list)
    desc_by_tag: dict[str, list[float]] = defaultdict(list)
    n_dives = 0

    for tag in sorted(tags_data.keys()):
        if listed_only and tag not in tag_meta:
            continue
        t, z = tags_data[tag]
        if len(t) < 2:
            continue
        gaps = np.diff(t)
        splits = np.where(gaps > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]

        for s, e in zip(starts, ends):
            td = t[int(s) : int(e)]
            zd = z[int(s) : int(e)]
            max_z = float(np.max(zd))
            if max_z < min_dive_z:
                continue
            i_max = int(np.argmax(zd))
            t_d, z_d = td[: i_max + 1], zd[: i_max + 1]
            t_a, z_a = td[i_max:], zd[i_max:]
            hi_z = 0.75 * max_z
            if z_min_band is None:
                md = z_d <= hi_z
                ma = z_a <= hi_z
            else:
                md = (z_d >= z_min_band) & (z_d <= hi_z)
                ma = (z_a >= z_min_band) & (z_a <= hi_z)

            dtd = np.diff(t_d)
            dta = np.diff(t_a)
            vd = md[:-1] & md[1:]
            va = ma[:-1] & ma[1:]
            if int(np.sum(md)) < min_clicks or int(np.sum(ma)) < min_clicks:
                continue
            span_d = float(np.sum(dtd[vd]))
            span_a = float(np.sum(dta[va]))
            if span_d < min_span or span_a < min_span:
                continue
            pf_d = float(np.sum(dtd[vd & (dtd > pause_thr)]) / span_d)
            pf_a = float(np.sum(dta[va & (dta > pause_thr)]) / span_a)
            by_tag[tag].append(pf_a - pf_d)
            desc_by_tag[tag].append(pf_d)
            asc_by_tag[tag].append(pf_a)
            n_dives += 1

    tags = sorted(by_tag.keys())
    tag_means = np.array([float(np.mean(by_tag[tg])) for tg in tags], dtype=np.float64)
    desc_mean = float(np.mean([float(np.mean(desc_by_tag[tg])) for tg in tags])) if tags else math.nan
    asc_mean = float(np.mean([float(np.mean(asc_by_tag[tg])) for tg in tags])) if tags else math.nan
    d_tag = float(np.mean(tag_means)) if tags else math.nan
    pos_tags = int(np.sum(tag_means > 0.0)) if tags else 0
    rng = np.random.default_rng(seed)
    p_tag = mc_sign_flip_p(tag_means, 10000, rng) if tags else 1.0
    ci = list(boot_ci(tag_means, 2000, rng)) if tags else [math.nan, math.nan]

    reg_summary = {}
    d_region = math.nan
    p_region = 1.0
    same_sign_regs = 0
    if listed_only and tags:
        by_reg: dict[str, list[float]] = defaultdict(list)
        for tg, val in zip(tags, tag_means):
            by_reg[tag_meta[tg]["region"]].append(float(val))
        regs = sorted(by_reg.keys())
        reg_vals = np.array([float(np.mean(by_reg[r])) for r in regs], dtype=np.float64)
        d_region = float(np.mean(reg_vals))
        p_region = exact_sign_flip_p(reg_vals)
        sgn = 1.0 if d_tag >= 0 else -1.0
        same_sign_regs = int(np.sum(reg_vals * sgn > 0.0))
        for r, rv in zip(regs, reg_vals):
            reg_summary[r] = {
                "n_tags": len(by_reg[r]),
                "mean": float(rv),
                "pos": sum(1 for x in by_reg[r] if x > 0.0),
            }

    return {
        "n_tags": len(tags),
        "n_dives": n_dives,
        "mean_desc": desc_mean,
        "mean_asc": asc_mean,
        "d_tag": d_tag,
        "pos_tags": pos_tags,
        "p_tag": p_tag,
        "ci95": ci,
        "d_region": d_region,
        "p_region": p_region,
        "same_sign_regs": same_sign_regs,
        "regions": reg_summary,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    meta = {f"T{i}": {"region": f"R{i % 7}"} for i in range(42)}
    for label, extra_asc in [("Symmetric null", 0.0), ("Planted +0.10 ascent pause", 0.10)]:
        data = {}
        for tg in meta:
            ts, zs = [], []
            t_cur = 0.0
            for _ in range(6):
                # Descent: 300s from 0 to 800m
                t_start = t_cur
                while t_cur - t_start < 300.0:
                    ts.append(t_cur)
                    zs.append(800.0 * (t_cur - t_start) / 300.0)
                    dt = 5.0 if rng.random() < 0.02 else 0.7
                    t_cur += dt
                # Bottom
                ts.append(t_cur)
                zs.append(850.0)
                t_cur += 10.0
                # Ascent: 300s from 800 to 0m
                t_a0 = t_cur
                p_pause = 0.02 + (0.025 if extra_asc > 0 else 0.0)
                while t_cur - t_a0 < 300.0:
                    ts.append(t_cur)
                    zs.append(800.0 * max(0.0, 1.0 - (t_cur - t_a0) / 300.0))
                    dt = 5.0 if rng.random() < p_pause else 0.7
                    t_cur += dt
                t_cur += 900.0
            data[tg] = (np.asarray(ts, dtype=np.float64), np.asarray(zs, dtype=np.float64))
        res = eval_cohort(data, meta, True, 2.50, None, 200.0, 20, 60.0, SEED + 1)
        print(f"  [{label}] d_tag={res['d_tag']:+.4f}, p_tag={res['p_tag']:.4f}")
        if extra_asc == 0.0:
            assert res["p_tag"] > 0.10
        else:
            assert res["d_tag"] > 0.05 and res["p_tag"] < 0.01

    # Boundary-crossing guard: continuous clicking (0.7 s) that crosses 0.75 * max_z twice on ascent must give 0.0 pause
    ts_b, zs_b = [], []
    t_c = 0.0
    for step in range(250):
        ts_b.append(t_c)
        zs_b.append(800.0 * step / 250.0)
        t_c += 0.7
    ts_b.append(t_c)
    zs_b.append(800.0)
    t_c += 0.7
    # Ascent crosses above 600 m (0.75*800), dips back to 700 m for 100 s of continuous clicking, then ascends to 0 m
    for z_val in (
        list(np.linspace(780.0, 520.0, 80))
        + list(np.linspace(525.0, 720.0, 70))
        + list(np.linspace(715.0, 500.0, 70))
        + list(np.linspace(495.0, 680.0, 60))
        + list(np.linspace(675.0, 50.0, 150))
    ):
        ts_b.append(t_c)
        zs_b.append(float(z_val))
        t_c += 0.7
    res_b = eval_cohort(
        {"TB": (np.asarray(ts_b, dtype=np.float64), np.asarray(zs_b, dtype=np.float64))},
        {"TB": {"region": "R0"}},
        True,
        2.50,
        None,
        200.0,
        20,
        60.0,
        SEED + 2,
    )
    print(f"  [Boundary-crossing 0-pause] desc={res_b['mean_desc']:.6f}, asc={res_b['mean_asc']:.6f}")
    assert res_b["mean_desc"] == 0.0 and res_b["mean_asc"] == 0.0, f"Boundary crossing inflated pause: {res_b}"
    print("Self-test PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.data_dir:
        raise SystemExit("--data-dir required")

    tag_meta = load_tag_meta(args.data_dir / "ListOfTagsUsed.txt")
    tags_data = load_clall(args.data_dir / "clall.txt")

    p1 = eval_cohort(tags_data, tag_meta, True, 2.50, None, 200.0, 20, 60.0, SEED)
    g1 = eval_cohort(tags_data, tag_meta, True, 5.00, None, 200.0, 20, 60.0, SEED + 10)
    g2 = eval_cohort(tags_data, tag_meta, True, 2.50, 200.0, 350.0, 15, 40.0, SEED + 20)
    g3 = eval_cohort(tags_data, tag_meta, False, 2.50, None, 200.0, 20, 60.0, SEED + 30)

    sgn = 1.0 if p1["d_tag"] >= 0 else -1.0
    if (
        abs(p1["d_tag"]) >= 0.02
        and p1["p_tag"] <= 0.01
        and p1["same_sign_regs"] >= 5
        and g1["d_tag"] * sgn > 0
        and g1["p_tag"] <= 0.025
        and g2["d_tag"] * sgn > 0
        and g2["p_tag"] <= 0.025
    ):
        verdict = "TRANSIT_PAUSE_ASYMMETRIC"
    elif p1["p_tag"] > 0.05 or abs(p1["d_tag"]) < 0.01:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S429C ASCENT VS DESCENT TRANSIT CLICK-PAUSE ASYMMETRY ===")
    for name, r in [
        ("P1 transit >2.5s (listed)", p1),
        ("G1 transit >5.0s (listed)", g1),
        ("G2 midwater 200..0.75z   ", g2),
        ("G3 all tags >2.5s        ", g3),
    ]:
        print(
            f"{name} | tags={r['n_tags']:3d} dives={r['n_dives']:4d} | "
            f"desc={r['mean_desc']:.4f} asc={r['mean_asc']:.4f} d_tag={r['d_tag']:+.4f} "
            f"(pos={r['pos_tags']}/{r['n_tags']}) p_tag={r['p_tag']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
        )
    print(f"  P1 Equal-region mean (7 regs): d_region={p1['d_region']:+.4f}, same_sign={p1['same_sign_regs']}/7, p_reg={p1['p_region']:.4f}")
    for reg, rv in sorted(p1["regions"].items()):
        print(f"    {reg:15s}: n={rv['n_tags']:2d}, mean={rv['mean']:+.4f} (pos={rv['pos']}/{rv['n_tags']})")
    print(f"\nVERDICT: {verdict}")

    out = {"verdict": verdict, "P1": p1, "G1": g1, "G2": g2, "G3": g3}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
