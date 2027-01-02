#!/usr/bin/env python3
"""The picture of discoveries/engine-filter.md from the tables: python3 figure.py close PICTURE.png"""
import sys, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

folder, out = sys.argv[1:3]
SHIPS = pd.read_csv("close.csv").query("kind == 'close'"); SHIPS["key"] = SHIPS.recorder + "_" + SHIPS.recording; near = SHIPS.set_index("key").nearest_m.astype(int)
rows, on = [], False
for line in open(f"{folder}/count.txt"):                     # the table of every ship at the end of the count
    if line.startswith("each ship recording"): on = True; continue
    if on and line.strip():
        f = line.split(); rows.append((f[0], *map(int, f[1:8])))
d = pd.DataFrame(rows, columns="key asked known_none known_first known_mended other_none other_first other_mended".split()); assert len(d) == 39
d["m"] = d.key.map(near); d["none"] = d.other_none / 8; d["mended"] = d.other_mended / 8; d = d[d.none > 8].sort_values("none"); assert len(d) == 8
QUIET = 513 / 240                                            # other lines in a mix with a quiet recording, first lines of the count
place = {"CHB": "Charleston Bump", "HAT": "Cape Hatteras", "JAX": "Jacksonville", "WIL": "Wilmington"}
plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans"}); f, a = plt.subplots(figsize=(9, 4.6)); y = range(len(d))
a.hlines(y, d.mended, d.none, color="#c9c8c2", lw=2, zorder=1); a.scatter(d.none, y, s=170, color="#77766f", zorder=2, label="without a filter"); a.scatter(d.mended, y, s=80, color="#2a78d6", zorder=3, edgecolor="white", linewidth=1.5, label="mended filter")
a.axvline(QUIET, color="#52514e", ls="--", lw=1.2, zorder=0); a.text(QUIET + .1, len(d) - .45, "without any ship", fontsize=10, color="#52514e")
a.set_yticks(list(y), [f"{place[k[:3]]}, {k.split('_')[1][6:8].lstrip('0')} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(k.split('_')[1][4:6]) - 1]} {k.split('_')[1][:4]}, {m} m" for k, m in zip(d.key, d.m)])
a.set_xlim(0, 15); a.set_ylim(-.6, len(d) - .1); a.set_xlabel("lines in one mix that are not known from the whale recording"); a.grid(axis="x", color="#eceae4"); a.set_axisbelow(True)
for s in ("top", "right", "left"): a.spines[s].set_visible(False)
a.tick_params(axis="y", length=0); a.legend(loc="upper center", bbox_to_anchor=(.4, 1.13), ncol=2, frameon=False, markerscale=.7); f.tight_layout(); f.savefig(out, dpi=170)
