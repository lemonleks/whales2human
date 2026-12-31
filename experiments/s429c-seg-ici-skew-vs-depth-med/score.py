#!/usr/bin/env python3
"""Score s429c-seg-ici-skew-vs-depth-med on S429C tagged-whale click-time dataset."""

from __future__ import annotations
import argparse, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS_SHA = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 2026122986
N_PERM = 10000
N_BOOT = 5000

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

def pct_sorted(s: list[float], p: float) -> float:
    n = len(s)
    k = (n - 1) * p
    f = int(k)
    c = min(f + 1, n - 1)
    return s[f] + (k - f) * (s[c] - s[f])

def load_s429c(data_dir: Path):
    pt = data_dir / "ListOfTagsUsed.txt"
    pc = data_dir / "clall.txt"
    if sha256_file(pt) != TAGS_SHA or sha256_file(pc) != CLALL_SHA:
        raise ValueError("SHA256 mismatch")
    tag_loc = {}
    with pt.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 3:
                tag_loc[parts[1].strip('"')] = parts[2].strip('"')
    clicks_by_tag = defaultdict(list)
    with pc.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            try:
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            tag = parts[2].strip('"')
            if math.isfinite(t) and math.isfinite(z):
                clicks_by_tag[tag].append((t, z))
    for tag in clicks_by_tag:
        clicks_by_tag[tag].sort(key=lambda x: x[0])
    return tag_loc, clicks_by_tag

def build_segments(clicks_by_tag, z_min: float):
    segs_by_tag = {}
    for tag, pts in clicks_by_tag.items():
        filt = [(t, z) for t, z in pts if z >= z_min]
        if len(filt) < 30:
            continue
        raw_segs = []
        cur = [filt[0]]
        for t, z in filt[1:]:
            if t - cur[-1][0] >= 300.0:
                raw_segs.append(cur)
                cur = [(t, z)]
            else:
                cur.append((t, z))
        raw_segs.append(cur)
        qsegs = []
        prev_last = None
        for s in raw_segs:
            if len(s) < 30:
                continue
            dur = s[-1][0] - s[0][0]
            if dur < 300.0:
                continue
            icis = [s[i + 1][0] - s[i][0] for i in range(len(s) - 1) if 0.0 < s[i + 1][0] - s[i][0] <= 10.0]
            if len(icis) < 20:
                continue
            zs = [z for _, z in s]
            z_s = sorted(zs)
            ici_s = sorted(icis)
            zm = sum(zs) / len(zs)
            z_sd = math.sqrt(sum((v - zm) ** 2 for v in zs) / len(zs))
            asc = sum(1 for i in range(len(s) - 1) if s[i + 1][1] < s[i][1]) / (len(s) - 1)
            qsegs.append({
                "dur": dur,
                "crate": len(s) / dur,
                "z_first": zs[0], "z_last": zs[-1],
                "z_med": pct_sorted(z_s, 0.5),
                "z_iqr": pct_sorted(z_s, 0.75) - pct_sorted(z_s, 0.25),
                "z_range": z_s[-1] - z_s[0],
                "z_max": z_s[-1], "z_sd": z_sd,
                "asc_frac": asc,
                "ici_med": pct_sorted(ici_s, 0.5),
                "ici_q25": pct_sorted(ici_s, 0.25),
                "ici_q75": pct_sorted(ici_s, 0.75),
                "ici_iqr": pct_sorted(ici_s, 0.75) - pct_sorted(ici_s, 0.25),
                "ici_q05": pct_sorted(ici_s, 0.05),
                "ici_q95": pct_sorted(ici_s, 0.95),
                "prev_gap": (s[0][0] - prev_last) if prev_last is not None else None,
            })
            prev_last = s[-1][0]
        if qsegs:
            segs_by_tag[tag] = qsegs
    return segs_by_tag

def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks

def spearman_rho(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None

def seg_stat(seg):
    if seg['ici_iqr'] <= 1e-12:
        return None
    skew = (seg['ici_q75'] + seg['ici_q25'] - 2.0 * seg['ici_med']) / seg['ici_iqr']
    return (seg['z_med'], skew)

def unit_stats(dvals: dict, n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray([dvals[k] for k in sorted(dvals)], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}

def evaluate_spec(tag_loc, segs200, segs400, spec: str, seed: int) -> dict:
    segs = segs400 if spec == "G2" else segs200
    min_n = 10 if spec == "G1" else 6
    dvals = {}
    n_items = 0
    for tag, slist in segs.items():
        loc = tag_loc.get(tag, "")
        if spec == "G3" and loc != "Azores":
            continue
        if spec == "G4" and (not loc or loc == "Azores"):
            continue
        arr = [v for s in slist if (v := seg_stat(s)) is not None]
        if len(arr) < min_n:
            continue
        stat = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if stat is not None:
            dvals[tag] = stat
            n_items += len(arr)
    return unit_stats(dvals, n_items, seed)

def run_self_test():
    syn = {}
    tag_loc = {}
    for ti in range(8):
        tag = f"t{ti}"
        tag_loc[tag] = "Azores" if ti % 2 == 0 else "Norway"
        pts = []
        t0 = 0.0
        for s in range(8):
            t_cur = t0
            for k in range(40 + 2 * s):
                dt = 7.5 + 0.2 * s + 0.05 * (k % 5) + 0.02 * ((k * k) % 7)
                t_cur += dt
                z = 500.0 + (8.0 + s) * k - (15.0 if (k % (3 + (s % 3)) == 0) else 0.0)
                pts.append((t_cur, z))
            t0 = t_cur + 600.0 + 80.0 * s
        syn[tag] = pts
    s200 = build_segments(syn, 200.0)
    res = evaluate_spec(tag_loc, s200, s200, "P1", 1)
    assert res["units"] == 8 and res["mean_stat"] is not None
    print("SELF_TEST_PASS")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    tag_loc, clicks_by_tag = load_s429c(args.data_dir)
    segs200 = build_segments(clicks_by_tag, 200.0)
    segs400 = build_segments(clicks_by_tag, 400.0)
    res = {s: evaluate_spec(tag_loc, segs200, segs400, s, SEED + i * 101) for i, s in enumerate(["P1", "G1", "G2", "G3", "G4"])}
    p1 = res["P1"]
    ok = (
        p1["units"] >= 6 and p1["mean_stat"] is not None and p1["p_val"] < 0.01
        and all(
            res[g]["units"] >= 6 and res[g]["mean_stat"] is not None
            and res[g]["p_val"] < 0.01 and (res[g]["mean_stat"] * p1["mean_stat"] > 0)
            for g in ["G1", "G2", "G3", "G4"]
        )
    )
    out = {"verdict": "SUPPORTED" if ok else "NOT_SUPPORTED", "specs": res}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
