#!/usr/bin/env python3
"""Reproducible post-review follow-ups for T-4756:
1. Listed-tags-only sensitivity across P1 and G1-G4 (restricting to tags in ListOfTagsUsed.txt).
2. Date-prefix-grouped sensitivity across P1 and G1-G4 (averaging original tag scores by deployment date prefix).
"""

from __future__ import annotations
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from score import SEED, load_s429c, build_segments, seg_stat, spearman_rho, unit_stats

def date_prefix(tag: str) -> str:
    return re.sub(r"[a-zA-Z]+$", "", tag)

def eval_panel(tag_loc, segs200, segs400, spec: str, seed: int, listed_only: bool, group_by_date: bool) -> dict:
    segs = segs400 if spec == "G2" else segs200
    min_n = 10 if spec == "G1" else 6
    tag_scores = {}
    n_items = 0
    for tag, slist in segs.items():
        loc = tag_loc.get(tag, "")
        if listed_only and not loc:
            continue
        if spec == "G3" and loc != "Azores":
            continue
        if spec == "G4" and (not loc or loc == "Azores"):
            continue
        arr = [v for s in slist if (v := seg_stat(s)) is not None]
        if len(arr) < min_n:
            continue
        stat = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if stat is not None:
            tag_scores[tag] = stat
            n_items += len(arr)
    if group_by_date:
        by_dp = defaultdict(list)
        for tag, s in tag_scores.items():
            by_dp[date_prefix(tag)].append(s)
        dvals = {dp: float(np.mean(vs)) for dp, vs in by_dp.items()}
    else:
        dvals = tag_scores
    return unit_stats(dvals, n_items, seed)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()
    tag_loc, clicks = load_s429c(args.data_dir)
    s200 = build_segments(clicks, 200.0)
    s400 = build_segments(clicks, 400.0)
    specs = ["P1", "G1", "G2", "G3", "G4"]
    out = {
        "listed_tags_only": {s: eval_panel(tag_loc, s200, s400, s, SEED + i * 101, True, False) for i, s in enumerate(specs)},
        "date_prefix_grouped": {s: eval_panel(tag_loc, s200, s400, s, SEED + i * 101, False, True) for i, s in enumerate(specs)},
    }
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
