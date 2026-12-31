#!/usr/bin/env python3
"""Independent pure-stdlib verification for s782m-cv-vs-nclicks (S782M)."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
MED_DUPS = {str(k) for k in (set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101})}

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

def avg_ranks_py(vals):
    n = len(vals)
    idx = sorted(range(n), key=lambda k: vals[k])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[idx[j + 1]] == vals[idx[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for t in range(i, j + 1):
            ranks[idx[t]] = r
        i = j + 1
    return ranks

def spearman_py(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx * dy > 1e-12 else None

def coda_stat(icis):
    if len(icis) < 3:
        return None
    m = sum(icis) / len(icis)
    sd = math.sqrt(sum((v - m) ** 2 for v in icis) / len(icis))
    return (float(len(icis) + 1), sd / m)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "med.csv"
    assert sha256_file(p) == EXPECTED_SHA
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            if (r.get("codanum") or "").strip() in MED_DUPS:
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
                rows.append((dt, basin, icis))
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        min_n = 15 if spec == "G1" else 6
        by_k = defaultdict(list)
        for dt, basin, icis in rows:
            if spec == "G3" and not basin.startswith("BAL"):
                continue
            if spec == "G4" and not basin.startswith("HEL"):
                continue
            v = coda_stat(icis)
            if v is not None:
                by_k[(basin, dt) if spec == "G2" else dt].append(v)
        dvals = {}
        n_items = 0
        for k, arr in by_k.items():
            if len(arr) < min_n:
                continue
            stat = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            if stat is not None:
                dvals[k] = stat
                n_items += len(arr)
        rs = ref["specs"][spec]
        assert len(dvals) == rs["units"] and n_items == rs["items"], f"Mismatch in {spec}"
        if dvals:
            mu = sum(dvals.values()) / len(dvals)
            max_diff = max(max_diff, abs(mu - rs["mean_stat"]))
    assert max_diff < 1e-12
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
