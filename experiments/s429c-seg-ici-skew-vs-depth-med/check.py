#!/usr/bin/env python3
"""Independent pure-stdlib verification for s429c-seg-ici-skew-vs-depth-med (S429C)."""

from __future__ import annotations
import argparse, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS_SHA = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

def pct_sorted(s, p):
    n = len(s)
    k = (n - 1) * p
    f = int(k)
    c = min(f + 1, n - 1)
    return s[f] + (k - f) * (s[c] - s[f])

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

def seg_stat(seg):
    if seg['ici_iqr'] <= 1e-12:
        return None
    skew = (seg['ici_q75'] + seg['ici_q25'] - 2.0 * seg['ici_med']) / seg['ici_iqr']
    return (seg['z_med'], skew)

def build_segs(clicks_by_tag, z_min):
    out = {}
    for tag, pts in clicks_by_tag.items():
        filt = [(t, z) for t, z in pts if z >= z_min]
        if len(filt) < 30:
            continue
        raw, cur = [], [filt[0]]
        for t, z in filt[1:]:
            if t - cur[-1][0] >= 300.0:
                raw.append(cur)
                cur = [(t, z)]
            else:
                cur.append((t, z))
        raw.append(cur)
        qsegs, prev_last = [], None
        for s in raw:
            if len(s) < 30 or s[-1][0] - s[0][0] < 300.0:
                continue
            dur = s[-1][0] - s[0][0]
            icis = [s[i + 1][0] - s[i][0] for i in range(len(s) - 1) if 0.0 < s[i + 1][0] - s[i][0] <= 10.0]
            if len(icis) < 20:
                continue
            zs = [z for _, z in s]
            z_s, ici_s = sorted(zs), sorted(icis)
            zm = sum(zs) / len(zs)
            z_sd = math.sqrt(sum((v - zm) ** 2 for v in zs) / len(zs))
            asc = sum(1 for i in range(len(s) - 1) if s[i + 1][1] < s[i][1]) / (len(s) - 1)
            qsegs.append({
                "dur": dur, "crate": len(s) / dur, "z_first": zs[0], "z_last": zs[-1],
                "z_med": pct_sorted(z_s, 0.5), "z_iqr": pct_sorted(z_s, 0.75) - pct_sorted(z_s, 0.25),
                "z_range": z_s[-1] - z_s[0], "z_max": z_s[-1], "z_sd": z_sd, "asc_frac": asc,
                "ici_med": pct_sorted(ici_s, 0.5), "ici_q25": pct_sorted(ici_s, 0.25),
                "ici_q75": pct_sorted(ici_s, 0.75), "ici_iqr": pct_sorted(ici_s, 0.75) - pct_sorted(ici_s, 0.25),
                "ici_q05": pct_sorted(ici_s, 0.05), "ici_q95": pct_sorted(ici_s, 0.95),
                "prev_gap": (s[0][0] - prev_last) if prev_last is not None else None,
            })
            prev_last = s[-1][0]
        if qsegs:
            out[tag] = qsegs
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    pt, pc = args.data_dir / "ListOfTagsUsed.txt", args.data_dir / "clall.txt"
    assert sha256_file(pt) == TAGS_SHA and sha256_file(pc) == CLALL_SHA
    tag_loc = {}
    with pt.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 3:
                tag_loc[parts[1].strip('"')] = parts[2].strip('"')
    clicks = defaultdict(list)
    with pc.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 4:
                try:
                    t, z = float(parts[1]), float(parts[3])
                except ValueError:
                    continue
                tag = parts[2].strip('"')
                if math.isfinite(t) and math.isfinite(z):
                    clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    s200, s400 = build_segs(clicks, 200.0), build_segs(clicks, 400.0)
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        segs = s400 if spec == "G2" else s200
        min_n = 10 if spec == "G1" else 6
        dvals, n_items = {}, 0
        for tag, slist in segs.items():
            loc = tag_loc.get(tag, "")
            if spec == "G3" and loc != "Azores":
                continue
            if spec == "G4" and (not loc or loc == "Azores"):
                continue
            arr = [v for s in slist if (v := seg_stat(s)) is not None]
            if len(arr) < min_n:
                continue
            stat = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            if stat is not None:
                dvals[tag] = stat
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
