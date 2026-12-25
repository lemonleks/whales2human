#!/usr/bin/env python3
"""Generate results.png figure for T-2813 (last hunting buzz opening, T-2660 replication)."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    here = Path(__file__).resolve().parent
    data = json.loads((here / "results.json").read_text(encoding="utf-8"))
    c1 = data["cohort1_s429c_non_dominica"]
    c2 = data["cohort2_norway_s101b_s243c"]

    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.4), dpi=160)
    fig.patch.set_facecolor("#ffffff")

    def draw_forest(ax, rows, title, subtitle):
        y = np.arange(len(rows))[::-1]
        ax.axvline(0.0, color="#333333", linewidth=1.0, zorder=1)
        ax.axvline(11.2, color="#b03a2e", linestyle="--", linewidth=1.1, alpha=0.85,
                   label="T-2660 Dominica (+11.2 pts)")
        for yi, (lbl, d, col, marker) in zip(y, rows):
            ex = d["excess_pts"]
            lo = d["ci_lo_pts"]
            hi = d["ci_hi_pts"]
            ax.plot([lo, hi], [yi, yi], color=col, linewidth=2.2, zorder=2)
            ax.scatter([ex], [yi], color=col, s=58, marker=marker, zorder=3,
                       edgecolor="#ffffff", linewidth=0.6)
            txt = f"{ex:+.1f} pts  (p={d['p_one']:.3g})"
            ax.text(max(hi, 11.2) + 1.0, yi, txt, va="center", ha="left",
                    fontsize=7.8, color="#222222")
        ax.set_yticks(y)
        ax.set_yticklabels([r[0] for r in rows], fontsize=8.4)
        ax.set_xlabel("Excess slower/longer share vs. motion baseline (pct points, 95% CI)", fontsize=8.5)
        ax.set_title(title, fontsize=10.5, fontweight="bold", loc="left", pad=16)
        ax.text(0.0, 1.015, subtitle, transform=ax.transAxes, fontsize=7.9, color="#555555")
        ax.grid(axis="x", linestyle=":", alpha=0.45, color="#888888")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlim(-18, 48)

    c1_rows = [
        ("open_gap_15 · LAST (P1, pre+post)", c1["primary_open_gap_15_prepost"], "#1f618d", "o"),
        ("open_gap_15 · LAST (pre-only)", c1["open_gap_15_preonly"], "#5dade2", "o"),
        ("open_gap_15 · LAST (clean dives)", c1["open_gap_15_clean"], "#2874a6", "s"),
        ("open_gap_15 · LAST (multi-buzz)", c1["open_gap_15_multi"], "#2874a6", "D"),
        ("open_gap_15 · PENULT (placebo)", c1["open_gap_15_penult"], "#7f8c8d", "^"),
        ("ramp_15_s · LAST (post-15 Hz)", c1["ramp_15_s_prepost"], "#117864", "o"),
        ("dur_15_s · LAST (post-15 Hz)", c1["dur_15_s_prepost"], "#117864", "s"),
        ("open_gap_cut · LAST (0.2785 s)", c1["open_gap_cut_prepost"], "#b9770e", "o"),
        ("leadin_15_s · LAST (pre-15 Hz)", c1["leadin_15_s_prepost"], "#c0392b", "o"),
        ("leadin_15_s · PENULT (placebo)", c1["leadin_15_s_penult"], "#95a5a6", "^"),
    ]
    draw_forest(
        axes[0],
        c1_rows,
        "Cohort 1: S429C non-Dominica — FAIL",
        "24 tags · 186 dives · 122 LAST buzzes (pre+post vertical velocity)",
    )

    c2_rows = [
        ("open_gap_15 · LAST (enhanced)", c2["primary_open_gap_15_enh"], "#1f618d", "o"),
        ("open_gap_15 · LAST (core 7)", c2["open_gap_15_core"], "#5dade2", "o"),
        ("open_gap_15 · LAST (multi-buzz)", c2["open_gap_15_multi_enh"], "#2874a6", "D"),
        ("open_gap_15 · PENULT (placebo)", c2["open_gap_15_penult_enh"], "#b03a2e", "^"),
        ("ramp_15_s · LAST (post-15 Hz)", c2["ramp_15_s_enh"], "#117864", "o"),
        ("ramp_15_s · PENULT (placebo)", c2["ramp_15_s_penult_enh"], "#7f8c8d", "^"),
        ("dur_15_s · LAST (post-15 Hz)", c2["dur_15_s_enh"], "#117864", "s"),
        ("open_gap_cut · LAST (0.2785 s)", c2["open_gap_cut_enh"], "#b9770e", "o"),
        ("leadin_15_s · LAST (pre-15 Hz)", c2["leadin_15_s_enh"], "#c0392b", "o"),
        ("leadin_15_s · PENULT (placebo)", c2["leadin_15_s_penult_enh"], "#95a5a6", "^"),
    ]
    draw_forest(
        axes[1],
        c2_rows,
        "Cohort 2: Norway S101B+S243C males",
        "28 tags · 609 dives · 591 LAST buzzes (penultimate placebo fails)",
    )

    fig.suptitle(
        "T-2813: Fixed 15 Hz Buzz Opening vs. Pre-15 Hz Lead-in on Final Dives (Zero S590Z Overlap)",
        fontsize=12.0, fontweight="bold", y=0.985,
    )
    fig.legend(
        [plt.Line2D([0], [0], color="#b03a2e", linestyle="--", linewidth=1.2)],
        ["T-2660 Dominica reference (+11.2 pts, pre+post vertical motion)"],
        loc="lower center", bbox_to_anchor=(0.5, 0.005), frameon=False, fontsize=8.4,
    )
    plt.tight_layout(rect=[0.0, 0.035, 1.0, 0.94])
    out_path = here / "results.png"
    fig.savefig(out_path, dpi=160)
    print(f"Saved {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
