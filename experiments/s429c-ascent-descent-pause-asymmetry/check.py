#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s429c-ascent-descent-pause-asymmetry.

Uses ZERO numpy/scipy. Verifies counts, d_tag, and d_region across P1, G1, G2, G3 to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    assert sha256_file(args.data_dir / "ListOfTagsUsed.txt") == SHA_TAGS
    assert sha256_file(args.data_dir / "clall.txt") == SHA_CLALL

    tag_reg = {}
    with (args.data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.strip().split()
            if len(p) >= 5:
                tag_reg[p[1].strip('"')] = p[2].strip('"')

    raw = defaultdict(list)
    with (args.data_dir / "clall.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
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

    for tag in raw:
        raw[tag].sort(key=lambda x: x[0])

    specs = [
        ("P1", True, 2.50, None, 200.0, 20, 60.0),
        ("G1", True, 5.00, None, 200.0, 20, 60.0),
        ("G2", True, 2.50, 200.0, 350.0, 15, 40.0),
        ("G3", False, 2.50, None, 200.0, 20, 60.0),
    ]
    max_diff = 0.0
    for key, listed, pthr, zband, mdz, min_c, min_s in specs:
        by_tag = defaultdict(list)
        n_dives = 0
        for tag in sorted(raw.keys()):
            if listed and tag not in tag_reg:
                continue
            pts = raw[tag]
            if len(pts) < 2:
                continue
            starts = [0]
            for i in range(len(pts) - 1):
                if pts[i + 1][0] - pts[i][0] > 600.0:
                    starts.append(i + 1)
            ends = starts[1:] + [len(pts)]
            for s, e in zip(starts, ends):
                seg = pts[s:e]
                max_z = max(p[1] for p in seg)
                if max_z < mdz:
                    continue
                i_max = next(i for i, p in enumerate(seg) if p[1] == max_z)
                hi_z = 0.75 * max_z
                seg_d = seg[: i_max + 1]
                seg_a = seg[i_max:]
                in_d = [(p[1] <= hi_z and (zband is None or p[1] >= zband)) for p in seg_d]
                in_a = [(p[1] <= hi_z and (zband is None or p[1] >= zband)) for p in seg_a]
                if sum(in_d) < min_c or sum(in_a) < min_c:
                    continue
                sd = sum(seg_d[i + 1][0] - seg_d[i][0] for i in range(len(seg_d) - 1) if in_d[i] and in_d[i + 1])
                sa = sum(seg_a[i + 1][0] - seg_a[i][0] for i in range(len(seg_a) - 1) if in_a[i] and in_a[i + 1])
                if sd < min_s or sa < min_s:
                    continue
                pfd = (
                    sum(
                        seg_d[i + 1][0] - seg_d[i][0]
                        for i in range(len(seg_d) - 1)
                        if in_d[i] and in_d[i + 1] and (seg_d[i + 1][0] - seg_d[i][0] > pthr)
                    )
                    / sd
                )
                pfa = (
                    sum(
                        seg_a[i + 1][0] - seg_a[i][0]
                        for i in range(len(seg_a) - 1)
                        if in_a[i] and in_a[i + 1] and (seg_a[i + 1][0] - seg_a[i][0] > pthr)
                    )
                    / sa
                )
                by_tag[tag].append(pfa - pfd)
                n_dives += 1

        ref = score[key]
        assert len(by_tag) == ref["n_tags"], f"{key} n_tags"
        assert n_dives == ref["n_dives"], f"{key} n_dives"
        t_means = {tg: sum(vs) / len(vs) for tg, vs in by_tag.items()}
        d_tag = sum(t_means.values()) / len(t_means)
        max_diff = max(max_diff, abs(d_tag - ref["d_tag"]))
        if listed:
            by_reg = defaultdict(list)
            for tg, val in t_means.items():
                by_reg[tag_reg[tg]].append(val)
            d_reg = sum(sum(vs) / len(vs) for vs in by_reg.values()) / len(by_reg)
            max_diff = max(max_diff, abs(d_reg - ref["d_region"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (4 cohorts + equal-region verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
