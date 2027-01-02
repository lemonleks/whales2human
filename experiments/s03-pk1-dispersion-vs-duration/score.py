#!/usr/bin/env python3
"""Score Within-date coda duration vs. within-coda first-peak dispersion (meandist_pk1) in S03 on reused S03 (2023 Galapagos codas)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
SEED = 202612304
N_PERM = 10000
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str | None) -> float | None:
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() == "NA":
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def load_s03(data_dir: Path) -> list[dict]:
    p = data_dir / "s03_galapagos_2023.csv"
    if not p.exists():
        p = data_dir / "codasp.galapagos.20260423.csv"
    got = sha256_file(p)
    if got != EXPECTED_SHA:
        raise ValueError(f"SHA256 mismatch for {p.name}: {got} != {EXPECTED_SHA}")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            icis = [parse_float(r.get(f"ICI{i}")) for i in range(1, 26)]
            n_pos = sum(1 for x in icis if x is not None and x > 0)
            mn = parse_float(r.get("mismatchN"))
            rows.append({
                "date": (r.get("date") or "").strip(),
                "vowel": (r.get("autovbycoda") or "").strip(),
                "nclicks": n_pos + 1 if n_pos > 0 else 0,
                "mismatchN": int(round(mn)) if mn is not None else -1,
                "mismatchpct": parse_float(r.get("mismatchpct")),
                "pk1": parse_float(r.get("mean_pk1")),
                "pk2": parse_float(r.get("mean_pk2")),
                "dist_pk1": parse_float(r.get("meandist_pk1")),
                "dur": parse_float(r.get("codadur")),
            })
    assert len(rows) > 0, "Empty S03 table"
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


def unit_stats(dvals: dict[str, float], n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None], "by_date": {}}
    keys = sorted(dvals.keys())
    arr = np.asarray([dvals[k] for k in keys], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {
        "units": len(arr),
        "items": n_items,
        "mean_stat": obs,
        "p_val": p_val,
        "pos_units": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
        "by_date": {k: round(float(dvals[k]), 6) for k in keys},
    }


def filter_rows(rows, spec):
    out = []
    for r in rows:
        if r["dur"] is None or r["dur"] <= 0 or r["dist_pk1"] is None or r["dist_pk1"] < 0:
            continue
        if spec == "G1" and r["mismatchN"] != 0:
            continue
        if spec == "G2" and r["nclicks"] < 5:
            continue
        if spec == "G3" and r["vowel"] != "a":
            continue
        if spec == "G4" and r["vowel"] != "i":
            continue
        out.append((r["date"], r["dur"], r["dist_pk1"]))
    return out


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    pts = filter_rows(rows, spec)
    by_date = defaultdict(list)
    for dt, x, y in pts:
        by_date[dt].append((x, y))
    dvals = {}
    n_items = 0
    for dt in sorted(by_date):
        arr = by_date[dt]
        if len(arr) < 6:
            continue
        rho = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            dvals[dt] = rho
            n_items += len(arr)
    return unit_stats(dvals, n_items, seed)


def self_test() -> None:
    rows = []
    for di in range(12):
        for k in range(10):
            v = 1000.0 + k * 200.0
            rows.append({
                "date": f"202301{di:02d}",
                "vowel": "a" if k % 2 == 0 else "i",
                "nclicks": 4 + k,
                "mismatchN": 0,
                "mismatchpct": 0.05 * k,
                "pk1": v,
                "pk2": v * 1.3 + 50.0,
                "dist_pk1": 100.0 + k * 20.0,
                "dur": 0.5 + 0.1 * k,
            })
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 12 and res["mean_stat"] is not None and res["mean_stat"] > 0.5 and res["p_val"] < 0.01, res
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
    rows = load_s03(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)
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
