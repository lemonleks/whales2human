#!/usr/bin/env python3
"""python3 figure_right.py OUT.png: one whale whose line the old rule missed, and what both rules find at each place (T-4607)"""
import collections, sys
import numpy as np
import right_line as x
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

INK, SOFT, BG, CASE = "#0b0b0b", "#52514e", "#fcfcfb", "BLE2018-384_20181126T090618Z"; STYLE = (("version 3", "v3", "#52514e", "o"), ("version 4", "v4", "#2a78d6", "s"), ("version 4 mended", "mended", "#eb6834", "D")); short = dict(zip(("BLE2018-384", "BLE2019-705", "SAV2018-509", "WIL2018-504", "HAT2018-501", "HAT2019-378", "VAC2018-510", "VAC2019-510", "AE22023-705"), ("Blake 2018", "Blake 2019", "Savannah", "Wilmington", "Hatteras 2018", "Hatteras 2019", "Virginia 2018", "Virginia 2019", "Gulf of Maine")))
M = [r for r in x.rows(x.UP / "echo-version-4" / "new" / "atlantic-minutes.csv.gz") if float(r["ms"]) >= 26]; F = {(r["recording"], r["whale"], r["mid"]): r for r in x.rows(x.HERE / "minutes-version4.csv.gz")}; E = x.echoes("version4"); L = x.lines(x.rows(x.UP / "echo-version-4" / "new" / "atlantic-lines.csv.gz"), "new")
fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 6.4), dpi=130, facecolor=BG, gridspec_kw=dict(width_ratios=(1, 1.05)))
for t in (a, b): t.set_facecolor(BG); [s.set_visible(False) for s in t.spines.values()]; t.tick_params(length=0, colors=SOFT); t.grid(color="#e1e0d9", lw=.8, axis="both" if t is a else "x"); t.set_axisbelow(True)
e = E[CASE, "0"]; a.scatter(*e, s=9, color="#9aa3ad", label="echo of one click, by four microphones"); seen = set()
for r in M:
    if r["recording"] != CASE or r["whale"] != "0": continue
    m, ms, f = float(r["mid"]), float(r["ms"]), F[CASE, "0", r["mid"]]; x.mark([r], L, E, "n")
    q = [u for u in L[CASE] if abs(u[0] - m) <= 20 and u[3] == r["n", "rbest"][0]]
    if q: t = np.array([q[0][0] - 15, q[0][0] + 15]); a.plot(t, q[0][1] - 1 + q[0][2] * (t - q[0][0]), color="#2a78d6", lw=3, label=None if "l" in seen else "line of version 4, one microphone"); seen.add("l")
    k = "old" if f["v4_old"] == "1" else "none"; a.scatter([m], [ms], s=75, zorder=5, marker="o" if k == "old" else "X", color="#1b7f3b" if k == "old" else "#c2410c", edgecolor=BG, label=None if k in seen else f"middle of the minute, old rule: {'found' if k == 'old' else 'missed'}"); seen.add(k)
a.set_title("The lines follow this whale. Of 13 minutes the old rule missed 7,\nthe right rule 2 (Blake, 26 November 2018)", loc="left", fontsize=10.5, color=INK); a.set_xlabel("time in the recording, s", color=SOFT); a.set_ylabel("delay of the echo, ms", color=SOFT); a.legend(frameon=False, fontsize=9, labelcolor=INK)
G = collections.defaultdict(list); [G[x.c4.place(r)].append(F[r["recording"], r["whale"], r["mid"]]) for r in M]; share = lambda R, k: 100 * np.mean([int(r[k]) for r in R])
for i, (p, n) in enumerate(short.items()):
    for j, (name, k, col, mk) in enumerate(STYLE):
        u, v, y = share(G[p], k + "_old"), share(G[p], k + "_right"), i + (j - 1) * .24; b.plot([u, v], [y, y], color=col, lw=1.5, alpha=.6, zorder=1); b.scatter(u, y, s=38, facecolor=BG, edgecolor=col, linewidth=1.3, marker=mk, zorder=2, clip_on=False); b.scatter(v, y, s=52, color=col, marker=mk, edgecolor=BG, linewidth=.8, zorder=3, clip_on=False, label=name if not i else None)
b.set_yticks(range(len(short)), [f"{n}  ({len(G[p])})" for p, n in short.items()], color=INK); b.set_ylim(len(short) - .5, -.5); b.set_xlim(0, 100); b.set_title("Found: of 100 minutes of a known whale (in brackets: minutes)\nhollow: old rule, full: right rule", loc="left", fontsize=10.5, color=INK); h, l = b.get_legend_handles_labels(); fig.legend(h, l, loc="lower right", ncol=3, frameon=False, fontsize=10, labelcolor=INK)
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(sys.argv[1], metadata=dict(Software=None))
