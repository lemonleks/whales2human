#!/usr/bin/env python3
"""Score s19a-ipi-trend-vs-duration on S19A (Hebrew-normalized 14 canonical dates, single-tag-per-date)."""

from __future__ import annotations
import argparse, csv, hashlib, itertools, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED = 2026122963
N_BOOT = 5000
HEBREW_MONTHS = {"\u05de\u05e8\u05e5": "03", "\u05de\u05d0\u05d9": "05"}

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

def norm_s19a_date(raw: str):
    s = (raw or "").strip()
    for heb, num in HEBREW_MONTHS.items():
        s = s.replace(heb, num)
    m = re.match(r"^(\d{2})-(\d{2})-(\d{4})$", s)
    assert m, f"Unrecognized S19A date: {raw!r}"
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}", int(m.group(3))

def load_s19a(data_dir: Path) -> list[dict]:
    p = data_dir / "S19A.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch")
    raw_dates = set()
    canon_dates = set()
    tag_counts = defaultdict(Counter)
    all_rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rd = (r.get("Date") or "").strip()
            tag = (r.get("Tag") or "").strip()
            if not rd or not tag:
                continue
            raw_dates.add(rd)
            cd, yr = norm_s19a_date(rd)
            canon_dates.add(cd)
            tag_counts[cd][tag] += 1
            all_rows.append((cd, yr, tag, r))
    assert len(raw_dates) == 18 and len(canon_dates) == 14, f"Expected 18 raw -> 14 canon dates, got {len(raw_dates)} -> {len(canon_dates)}"
    chosen_tag = {
        cd: sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        for cd, cnt in tag_counts.items()
    }
    rows = []
    for cd, yr, tag, r in all_rows:
        if tag != chosen_tag[cd]:
            continue
        nc_f = pfloat(r.get("nClicks"))
        if nc_f is None or int(round(nc_f)) < 2:
            continue
        nc = int(round(nc_f))
        icis = []
        for k in range(1, 41):
            v = pfloat(r.get(f"ICI{k}"))
            if v is None or v <= 0:
                break
            icis.append(v)
        valid_icis = icis if len(icis) == nc - 1 else []
        ipis_raw = []
        for k in range(1, 41):
            v = pfloat(r.get(f"IPI{k}"))
            if v is None or v <= 0:
                break
            ipis_raw.append(v)
        ipis = [] if any(v >= 65535.0 for v in ipis_raw) else ipis_raw
        foc_f = pfloat(r.get("Focal"))
        focal = int(round(foc_f)) if foc_f is not None else -1
        rows.append({
            "date": cd, "year": yr, "tag": tag, "nclicks": nc,
            "dur": pfloat(r.get("Duration")), "focal": focal,
            "pair_cat": (r.get("pair_category") or "").strip(),
            "icis": valid_icis, "ipis": ipis, "ipis_raw": ipis_raw,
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
    ipis = r['ipis']
    if len(ipis) < 3 or r['dur'] is None or r['dur'] <= 0:
        return None
    return (r['dur'], ipis[-1] - ipis[0])

def unit_stats(dvals: dict, n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray([dvals[k] for k in sorted(dvals)], dtype=float)
    n = len(arr)
    obs = float(np.mean(arr))
    if n <= 16:
        cnt = sum(1 for signs in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(s * v for s, v in zip(signs, arr)) / n) >= abs(obs) - 1e-15)
        p_val = float(cnt / (1 << n))
    else:
        rng = np.random.default_rng(seed)
        signs = rng.choice([-1.0, 1.0], size=(10000, n))
        p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / 10001)
    rng = np.random.default_rng(seed + 7)
    b_idx = rng.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": n, "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}

def evaluate_spec(rows, spec: str, seed: int) -> dict:
    by_d = defaultdict(list)
    for r in rows:
        if spec == 'G2' and r['focal'] != 1: continue
        if spec == 'G3' and r['pair_cat'] != '': continue
        if spec == 'G4' and r['year'] < 2015: continue
        v = coda_stat(r)
        if v is not None:
            by_d[r["date"]].append(v)
    dvals = {}
    n_items = 0
    for d, arr in by_d.items():
        min_n = 15 if spec == 'G1' else 6
        if len(arr) < min_n: continue
        stat = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        used = len(arr)
        if stat is not None:
            dvals[d] = stat
            n_items += used
    return unit_stats(dvals, n_items, seed)

def run_self_test():
    syn = []
    for d in range(8):
        dt = f"2015-03-{d+1:02d}"
        for i in range(12):
            nc = 4 + (i % 3)
            icis = [0.15 + 0.01 * i + 0.02 * k for k in range(nc - 1)]
            ipis = [3.0 + 0.05 * i + 0.02 * k for k in range(nc)]
            syn.append({"date": dt, "year": 2015, "tag": "t1", "nclicks": nc, "dur": sum(icis), "focal": i % 2, "pair_cat": "", "icis": icis, "ipis": ipis})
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
    rows = load_s19a(args.data_dir)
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
    orig_rows = [{**r, "ipis": r["ipis_raw"]} for r in rows]
    orig_p1 = evaluate_spec(orig_rows, "P1", SEED)
    out = {"verdict": "SUPPORTED" if ok else "NOT_SUPPORTED", "specs": res, "original_p1_unscreened": orig_p1}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
