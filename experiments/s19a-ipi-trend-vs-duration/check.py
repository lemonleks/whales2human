#!/usr/bin/env python3
"""Independent pure-stdlib verification for s19a-ipi-trend-vs-duration (S19A)."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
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
    assert m
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}", int(m.group(3))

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
    ipis = r['ipis']
    if len(ipis) < 3 or r['dur'] is None or r['dur'] <= 0:
        return None
    return (r['dur'], ipis[-1] - ipis[0])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "S19A.csv"
    assert sha256_file(p) == EXPECTED_SHA
    raw_dates, canon_dates = set(), set()
    tag_counts = defaultdict(Counter)
    all_rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rd, tag = (r.get("Date") or "").strip(), (r.get("Tag") or "").strip()
            if not rd or not tag:
                continue
            raw_dates.add(rd)
            cd, yr = norm_s19a_date(rd)
            canon_dates.add(cd)
            tag_counts[cd][tag] += 1
            all_rows.append((cd, yr, tag, r))
    assert len(raw_dates) == 18 and len(canon_dates) == 14
    chosen = {cd: sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for cd, cnt in tag_counts.items()}
    rows = []
    for cd, yr, tag, r in all_rows:
        if tag != chosen[cd]:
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
        rows.append({
            "date": cd, "year": yr, "nclicks": nc, "dur": pfloat(r.get("Duration")),
            "focal": int(round(foc_f)) if foc_f is not None else -1,
            "pair_cat": (r.get("pair_category") or "").strip(),
            "icis": valid_icis, "ipis": ipis, "ipis_raw": ipis_raw,
        })
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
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
            stat = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            used = len(arr)
            if stat is not None:
                dvals[d] = stat
                n_items += used
        rs = ref["specs"][spec]
        assert len(dvals) == rs["units"] and n_items == rs["items"], f"Mismatch in {spec}"
        if dvals:
            mu = sum(dvals.values()) / len(dvals)
            max_diff = max(max_diff, abs(mu - rs["mean_stat"]))
    orig_by_d = defaultdict(list)
    for r in rows:
        v = coda_stat({**r, "ipis": r["ipis_raw"]})
        if v is not None:
            orig_by_d[r["date"]].append(v)
    orig_dvals = {}
    orig_items = 0
    for d, arr in orig_by_d.items():
        if len(arr) < 6:
            continue
        stat = spearman_py([a[0] for a in arr], [a[1] for a in arr])
        if stat is not None:
            orig_dvals[d] = stat
            orig_items += len(arr)
    ors = ref["original_p1_unscreened"]
    assert len(orig_dvals) == ors["units"] and orig_items == ors["items"], "Mismatch in original_p1_unscreened"
    orig_mu = sum(orig_dvals.values()) / len(orig_dvals)
    max_diff = max(max_diff, abs(orig_mu - ors["mean_stat"]))
    assert max_diff < 1e-12
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
