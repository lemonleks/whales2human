#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s429c-descent-click-pace-ramp.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

SHA_C = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_T = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha_ok(p: Path, exp: str) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != exp:
        raise SystemExit(f"SHA mismatch: {p.name}")


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    idx = sorted(((i, round(v, 12)) for i, v in enumerate(vals)), key=lambda t: t[1])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and idx[j + 1][1] == idx[i][1]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[idx[k][0]] = r
        i = j + 1
    return out


def ols_py(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    den = sum((a - mx) ** 2 for a in x)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / den if den > 0.0 else 0.0


def spearman_py(x: list[float], y: list[float]) -> float:
    rx, ry = avg_ranks(x), avg_ranks(y)
    n = len(rx)
    mx, my = sum(rx) / n, sum(ry) / n
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / math.sqrt(vx * vy) if (vx > 0.0 and vy > 0.0) else 0.0


def extract_py(raw, subset, max_frac, min_i):
    out = {}
    for tag, pts in raw.items():
        if subset is not None and tag not in subset:
            continue
        n = len(pts)
        if n < min_i + 2:
            continue
        dids = [0] * n
        dmax = []
        cd, cmx = 0, pts[0][1]
        for i in range(1, n):
            if pts[i][0] - pts[i - 1][0] > 600.0:
                dmax.append(cmx)
                cd += 1
                cmx = pts[i][1]
            else:
                if pts[i][1] > cmx:
                    cmx = pts[i][1]
            dids[i] = cd
        dmax.append(cmx)

        kept = []
        for i in range(n):
            gp = 9.0 if i == 0 else (pts[i][0] - pts[i - 1][0])
            gn = 9.0 if i == n - 1 else (pts[i + 1][0] - pts[i][0])
            if gp > 0.2 and gn > 0.2:
                kept.append((pts[i][0], pts[i][1], dids[i]))

        dm = defaultdict(list)
        for i in range(len(kept) - 1):
            t0, z0, d0 = kept[i]
            t1, z1, d1 = kept[i + 1]
            if d0 != d1 or z0 < 0.0 or z1 < 0.0 or dmax[d0] < 200.0:
                continue
            ici = t1 - t0
            if 0.20 < ici <= 2.50:
                dm[d0].append((0.5 * (t0 + t1), 0.5 * (z0 + z1), math.log(ici), dmax[d0]))

        dives = []
        for d0 in sorted(dm):
            arr = dm[d0]
            ts = arr[0][0]
            w = [x for x in arr if x[0] <= ts + 300.0 and (max_frac is None or x[1] <= max_frac * x[3])]
            if len(w) < min_i or (w[-1][1] - w[0][1]) < 50.0:
                continue
            dives.append(([x[1] / 1000.0 for x in w], [x[2] for x in w]))
        if dives:
            out[tag] = dives
    return out


def summ_py(by_tag, sp: bool):
    tm = {}
    nd, ni = 0, 0
    for tg in sorted(by_tag):
        vals = [spearman_py(x, y) if sp else ols_py(x, y) for x, y in by_tag[tg]]
        tm[tg] = sum(vals) / len(vals)
        nd += len(vals)
        ni += sum(len(x) for x, _ in by_tag[tg])
    return len(tm), nd, ni, sum(tm.values()) / len(tm), tm


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    d = Path(args.data_dir)
    sha_ok(d / "ListOfTagsUsed.txt", SHA_T)
    sha_ok(d / "clall.txt", SHA_C)

    meta = {}
    with (d / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.strip().split()
            if len(p) >= 3:
                meta[p[1].strip('"')] = p[2].strip('"')

    raw = defaultdict(list)
    with (d / "clall.txt").open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4 or p[1] == "NA" or p[3] == "NA":
                continue
            try:
                tv, zv = float(p[1]), float(p[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw[p[2].strip('"')].append((tv, zv))
    for k in raw:
        raw[k].sort(key=lambda x: x[0])

    listed = set(meta.keys())
    d300 = extract_py(raw, listed, None, 30)
    d75 = extract_py(raw, listed, 0.75, 20)
    dall = extract_py(raw, None, None, 30)

    checks = [
        ("p1", summ_py(d300, False), ref["p1"]),
        ("g1_transit", summ_py(d75, False), ref["g1_transit"]),
        ("g2_spearman", summ_py(d300, True), ref["g2_spearman"]),
        ("g3_all", summ_py(dall, False), ref["g3_all"]),
    ]
    md = 0.0
    for name, (nt, nd, ni, bt, tm), exp in checks:
        assert nt == exp["n_tags"] and nd == exp["n_dives"] and ni == exp["n_intervals"], f"{name} counts"
        diff = abs(bt - exp["b_tag"])
        md = max(md, diff)
        assert diff < 1e-9, f"{name} diff {diff}"
        if name == "p1":
            rv = defaultdict(list)
            for tg, v in tm.items():
                rv[meta[tg]].append(v)
            br = sum(sum(v) / len(v) for v in rv.values()) / len(rv)
            rd = abs(br - exp["b_region"])
            md = max(md, rd)
            assert rd < 1e-9, f"b_region diff {rd}"

    print(f"check.py PASSED (4 cohorts + equal-region verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
