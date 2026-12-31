#!/usr/bin/env python3
"""Score s782m-cv-vs-nclicks on S782M Mediterranean coda catalogue."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
MED_DUPS = {str(k) for k in (set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101})}
SEED = 20261229150
N_PERM = 10000
N_BOOT = 5000

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

def pfloat(s):
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() in ("NA", "NAN"):
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None

def load_s782m(data_dir: Path) -> list[dict]:
    p = data_dir / "med.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            cnum = (r.get("codanum") or "").strip()
            if cnum in MED_DUPS:
                continue
            dt = (r.get("date") or "").strip()
            basin = (r.get("loc") or "").strip().upper()
            if basin not in ("BAL", "HEL"):
                continue
            if not dt:
                continue
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 15) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "basin": basin, "icis": icis})
    assert len(rows) > 0
    return rows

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

def coda_stat(icis):
    if len(icis) < 3:
        return None
    m = sum(icis) / len(icis)
    sd = math.sqrt(sum((v - m) ** 2 for v in icis) / len(icis))
    return (float(len(icis) + 1), sd / m)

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

def evaluate_spec(rows, spec: str, seed: int) -> dict:
    min_n = 15 if spec == "G1" else 6
    by_k = defaultdict(list)
    for r in rows:
        if spec == "G3" and not r["basin"].startswith("BAL"):
            continue
        if spec == "G4" and not r["basin"].startswith("HEL"):
            continue
        val = coda_stat(r["icis"])
        if val is None:
            continue
        key = (r["basin"], r["date"]) if spec == "G2" else r["date"]
        by_k[key].append(val)
    dvals = {}
    n_items = 0
    for k, arr in by_k.items():
        if len(arr) < min_n:
            continue
        stat = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if stat is not None:
            dvals[k] = stat
            n_items += len(arr)
    return unit_stats(dvals, n_items, seed)

def run_self_test():
    syn = []
    for d in range(8):
        dt = f"2020-01-{d+1:02d}"
        for i in range(10):
            basin = "BAL" if i % 2 == 0 else "HEL"
            for m in (2, 3, 4, 5):
                icis = [0.10 + 0.01 * i + 0.02 * k for k in range(m)]
                syn.append({"date": dt, "basin": basin, "icis": icis})
    res = evaluate_spec(syn, "P1", 1)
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
    rows = load_s782m(args.data_dir)
    res = {s: evaluate_spec(rows, s, SEED + i * 101) for i, s in enumerate(["P1", "G1", "G2", "G3", "G4"])}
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
