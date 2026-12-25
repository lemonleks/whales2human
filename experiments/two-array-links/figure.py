"""Optional paired comparison chart, one column per directed attempt."""
import runpy
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
run = runpy.run_path(str(HERE / "run.py"))
rows, _, _ = run["collect"](*run["load"]())
order = "WTL-"
rows.sort(key=lambda r: (order.index(r["local"]), order.index(r["gap"]), r["ids"]))
assert len(rows) == 80
for row in rows:
    row["either"] = row["gap"] if row["local"] == "-" else row["local"]
seen = sum(r["local"] != "-" for r in rows)
colors = {"W": "#006f72", "L": "#cc512d", "T": "#e8a534", "-": "#c7d3de"}
ink, muted = "#122f45", "#486076"
fig = Figure(figsize=(13.6, 5.2), dpi=125)


def label(x, y, text, size=12, color=ink, **opts):
    fig.text(x, y, text, fontsize=size, color=color, va="center", **opts)


def block(x, y, w, h, color):
    fig.add_artist(Rectangle((x, y-h/2), w, h, transform=fig.transFigure,
                             facecolor=color, edgecolor="none"))


label(.035, .91, "When pulse spacing was unclear, pace got 20 of 24 right", 22, weight="bold")
label(.035, .821, "80 choices across two hydrophone groups in Norway. Each column follows the same query.",
      13, muted)
for p, k, text in zip((.036, .17, .305, .403), "WLT-", ("Correct", "Wrong", "Tie", "No reliable reading")):
    block(p, .717, .012, .031, colors[k])
    label(p+.018, .717, text, 11.5)
start, width, gap = .189, .00852, .016
for n, left, header in [(seen, start, f"Pulse spacing readable   /   {seen}"),
                        (len(rows)-seen, start+seen*width+gap, f"Unavailable   /   {80-seen}")]:
    label(left, .60, header, 11.4, muted, weight="bold")
    block(left, .561, width*n-.0014, .003, "#91a8b6")
label(.939, .60, "Correct", 11.4, muted, weight="bold", ha="center")
for y, key, title in ((.49, "local", "Pulse spacing"), (.36, "gap", "Median gap"),
                      (.212, "either", "Combined*")):
    label(.035, y, title, 13, weight="bold")
    for i, r in enumerate(rows):
        x = start+i*width+(gap if i >= seen else 0)
        block(x, y, width-.0015, .087, colors[r[key]])
    label(.939, y, f"{sum(r[key] == 'W' for r in rows)}/80", 14, ha="center", weight="bold")
block(.035, .286, .93, .002, "#c2d0dc")
label(.035, .079, "* Tried after scoring. Use the median gap only when pulse spacing is unavailable.", 11.5, muted)
label(.966, .079, "S09 WhaleSonic   /   T-2686 tables", 10.5, muted, ha="right")
fig.savefig(HERE / "coverage.png", metadata={"Software": "Matplotlib"})
