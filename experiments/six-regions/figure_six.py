#!/usr/bin/env python3
"""The picture of the result, from the tables: python3 figure_six.py test.csv FOLDER OUT.png        half-minutes of ships are out in all three panels, so the last one comes from clicks.csv.gz"""
import collections, pathlib, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import places_six, count_here as c, count_six as s6, count_clean

F = pathlib.Path(sys.argv[2]); T = [r for r in c.table(sys.argv[1]) if r["kind"] == "whales"]; name = lambda r: "p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]); place = {name(r): r["region"] for r in T}; n = collections.Counter(place.values())
H, S, N, G, M = (collections.Counter() for _ in range(5)); L = [r for r in c.table(F / "islands-said.csv.gz") if r["recording"] in place and not s6.ship(r)]
for f in ("old", "new"):
    q = [r for r in L if r["finder"] == f]
    for h in c.halves(q): H[f, place[h["recording"]]] += 1
    for r in q: N[f, place[r["recording"]]] += 1; S[f, place[r["recording"]]] += c.sure(r)
    for r in count_clean.rows(F / "clicks.csv.gz"): G[f, place[r["recording"]]] += r["line_" + f]; M[f, place[r["recording"]]] += r["line"]
P = sorted(n, key=lambda p: -H["new", p]); INK, SOFT, GRID, COL = "#1f1f1c", "#6b6a64", "#e4e3de", dict(old="#8a8983", new="#2a6fbb"); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.edgecolor": GRID})
fig, A = plt.subplots(1, 3, figsize=(13, 3.7), sharey=True, facecolor="white")
for a, title, v in ((A[0], "Found: half-minutes with a\nconfirmed echo", lambda f, p: H[f, p]), (A[1], "Borne out: of 100 lines,\nhow many are confirmed", lambda f, p: 100 * S[f, p] / max(N[f, p], 1)), (A[2], "Taken out: of 100 loud clicks at\nconfirmed echo lines, how many go", lambda f, p: 100 * G[f, p] / max(M[f, p], 1))):
    top = max(v(f, p) for f in COL for p in P)
    for i, p in enumerate(P):
        x = {f: v(f, p) for f in COL}; a.plot([x["old"], x["new"]], [i, i], color=GRID, lw=3, zorder=1); near = min(x, key=x.get)
        for f in COL: a.scatter(x[f], i, s=75, color=COL[f], edgecolor="white", linewidth=1.5, zorder=3); a.annotate(f"{x[f]:.0f}", (x[f], i), xytext=(-9 if f == near else 9, 0), textcoords="offset points", ha="right" if f == near else "left", va="center", fontsize=9, color=SOFT)
    a.set_xlim(-.1 * top, 1.14 * top); a.set_title(title, loc="left", fontsize=10.5, fontweight="bold"); a.grid(axis="x", color=GRID, lw=.8); a.set_axisbelow(True); [s.set_visible(False) for s in a.spines.values()]; a.tick_params(length=0, colors=SOFT)
A[0].set_yticks(range(len(P)), P, color=INK); A[0].set_ylim(len(P) - .5, -.5)
fig.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=COL[f], ms=8, label=t) for f, t in (("old", "version 3"), ("new", "newest version"))], loc="lower left", ncol=2, frameon=False, bbox_to_anchor=(.1, -.02)); fig.tight_layout(rect=(0, .07, 1, 1)); fig.savefig(sys.argv[3], dpi=170, metadata={"Software": None})
