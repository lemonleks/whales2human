#!/usr/bin/env python3
"""Score s03-vowel-a-vs-i-mean-ici on S03 Galapagos coda dataset."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
SEED = 2026122977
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

def load_s03(data_dir: Path) -> list[dict]:
    p = data_dir / "s03_galapagos_2023.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = (r.get("date") or "").strip()
            if not dt:
                continue
            icis = []
            for k in range(1, 26):
                v = pfloat(r.get(f"ICI{k}"))
                if v is None or v <= 0:
                    break
                icis.append(v)
            rows.append({
                "date": dt,
                "vowel": (r.get("autovbycoda") or "").strip(),
                "mmpct": pfloat(r.get("mismatchpct")),
                "pk1": pfloat(r.get("mean_pk1")),
                "pk2": pfloat(r.get("mean_pk2")),
                "dpk2": pfloat(r.get("meandist_pk2")),
                "dur": pfloat(r.get("codadur")),
                "icis": icis,
            })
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

def coda_stat(r):
    if r['vowel'] not in ('a', 'i') or len(r['icis']) < 2:
        return None
    return (r['vowel'], sum(r['icis']) / len(r['icis']))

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
    by_d = defaultdict(list)
    for r in rows:
        if spec == 'G2' and (r['mmpct'] is None or r['mmpct'] > 0.25): continue
        if spec == 'G3' and len(r['icis']) < 3: continue
        if spec == 'G4' and (r['dur'] is None or r['dur'] > 1.2): continue
        v = coda_stat(r)
        if v is not None:
            by_d[r["date"]].append(v)
    dvals = {}
    n_items = 0
    for d, arr in by_d.items():
        ga = [v for k, v in arr if k == 'a']
        gi = [v for k, v in arr if k == 'i']
        min_g = 5 if spec == 'G1' else 3
        if len(ga) < min_g or len(gi) < min_g: continue
        stat = float(np.mean(ga) - np.mean(gi))
        used = len(ga) + len(gi)
        if stat is not None:
            dvals[d] = stat
            n_items += used
    return unit_stats(dvals, n_items, seed)

def run_self_test():
    syn = []
    for d in range(8):
        dt = f"2020-01-{d+1:02d}"
        for i in range(10):
            nc = 3 + (i % 4)
            icis = [0.15 + 0.01 * i + 0.01 * k for k in range(nc - 1)]
            syn.append({"date": dt, "vowel": "a" if i % 2 == 0 else "i", "mmpct": 0.1, "pk1": 1000.0 + 15.0 * i, "pk2": 2000.0 + 25.0 * i, "dpk2": 50.0 + 5.0 * i, "dur": 0.6 + 0.05 * i, "icis": icis})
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
    rows = load_s03(args.data_dir)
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
