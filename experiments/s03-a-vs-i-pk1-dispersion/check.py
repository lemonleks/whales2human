#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s03-a-vs-i-pk1-dispersion (no numpy)."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


def pfloat(s):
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


def read_rows(data_dir: Path):
    p = data_dir / "s03_galapagos_2023.csv"
    if not p.exists():
        p = data_dir / "codasp.galapagos.20260423.csv"
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            icis = [v for i in range(1, 26) if (v := pfloat(r.get(f"ICI{i}"))) is not None and v > 0]
            mn = pfloat(r.get("mismatchN"))
            out.append({
                "date": (r.get("date") or "").strip(),
                "vowel": (r.get("autovbycoda") or "").strip(),
                "nclicks": len(icis) + 1 if icis else 0,
                "ici1": icis[0] if icis else None,
                "ici_last": icis[-1] if icis else None,
                "mismatchN": int(round(mn)) if mn is not None else -1,
                "pk1": pfloat(r.get("mean_pk1")),
                "pk2": pfloat(r.get("mean_pk2")),
                "dist_pk1": pfloat(r.get("meandist_pk1")),
                "diff_pk1": pfloat(r.get("meandiff_pk1")),
                "dur": pfloat(r.get("codadur")),
            })
    return out


def filter_rows(rows, spec):
    out = []
    for r in rows:
        if r["vowel"] not in ("a", "i"):
            continue
        val = r["diff_pk1"] if spec == "G4" else r["dist_pk1"]
        if val is None or val <= 0:
            continue
        if spec == "G1" and r["nclicks"] < 4:
            continue
        if spec == "G2" and r["mismatchN"] != 0:
            continue
        if spec == "G3" and r["nclicks"] != 5:
            continue
        out.append((r["date"], r["vowel"], val))
    return out


def median_py(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 == 1 else 0.5 * (s[n // 2 - 1] + s[n // 2])

def eval_spec_py(rows, spec):
    pts = filter_rows(rows, spec)
    by_d = defaultdict(lambda: {"a": [], "i": []})
    for dt, vw, val in pts:
        by_d[dt][vw].append(val)
    vals, n_items = [], 0
    for dt in sorted(by_d):
        va, vi = by_d[dt]["a"], by_d[dt]["i"]
        if len(va) >= 3 and len(vi) >= 3:
            vals.append(math.log(median_py(va) / median_py(vi)))
            n_items += len(va) + len(vi)
    return len(vals), n_items, (sum(vals) / len(vals) if vals else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = read_rows(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        u, it, m = eval_spec_py(rows, spec)
        s = scored[spec]
        assert u == s["units"], f"{spec} units: {u} vs {s['units']}"
        assert it == s["items"], f"{spec} items: {it} vs {s['items']}"
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
