#!/usr/bin/env python3
"""Independent pure-stdlib verification for s03-vowel-a-vs-i-mean-ici (S03)."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"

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

def coda_stat(r):
    if r['vowel'] not in ('a', 'i') or len(r['icis']) < 2:
        return None
    return (r['vowel'], sum(r['icis']) / len(r['icis']))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "s03_galapagos_2023.csv"
    assert sha256_file(p) == EXPECTED_SHA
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
                "date": dt, "vowel": (r.get("autovbycoda") or "").strip(),
                "mmpct": pfloat(r.get("mismatchpct")), "pk1": pfloat(r.get("mean_pk1")),
                "pk2": pfloat(r.get("mean_pk2")), "dpk2": pfloat(r.get("meandist_pk2")),
                "dur": pfloat(r.get("codadur")), "icis": icis,
            })
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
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
            stat = (sum(ga) / len(ga)) - (sum(gi) / len(gi))
            used = len(ga) + len(gi)
            if stat is not None:
                dvals[d] = stat
                n_items += used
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
