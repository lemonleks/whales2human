"""Redraw the eight pairs of distances to the two references."""
import sys
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run

rows = run.read()
run.arrivals(rows, run.screen(rows))
cases = sorted(run.collect(rows, rows)[0], key=lambda r: r["time"])
assert len(cases) == 8 and run.wins(cases) == (8, 8, 6, 4)

ink, muted, linked, other = "#12314a", "#48617a", "#006c71", "#b74b20"
fig = Figure(figsize=(13.6, 7.4), dpi=125)


def text(x, y, label, size=12, color=ink, **kwargs):
    fig.text(x, y, label, va="center", color=color, fontsize=size, **kwargs)


def dot(x, y, color, marker):
    fig.add_artist(Line2D([x], [y], marker=marker, color=color, markersize=9,
                          markeredgecolor="white", transform=fig.transFigure, zorder=3))


def bar(x, y, w, h, color):
    fig.add_artist(Rectangle((x, y), w, h, color=color, lw=0, transform=fig.transFigure))


text(.036, .934, "Rhythm alone matched all eight click trains", 23, weight="bold")
text(.036, .865, "Each row compares two possible matches. A smaller distance is closer to the query.", 13, muted)
dot(.045, .79, linked, "o")
text(.063, .79, "Reference linked by arrival times", 12, linked, weight="bold")
dot(.465, .79, other, "D")
text(.483, .79, "Other reference", 12, other, weight="bold")
text(.967, .79, "Distances in milliseconds", 11, muted, ha="right")
text(.036, .703, "December 2023", 12, weight="bold")
text(.036, .656, "UTC minute", 11, muted)
panels = [("pulse", .224, .535, .8, "Pulse spacing inside a click"),
          ("gap", .625, .956, 500, "Median gap between clicks")]
for key, start, end, limit, title in panels:
    text(start, .703, title, 13, weight="bold")
    ticks = 4 if key == "pulse" else 5
    for k in range(ticks+1):
        x = start + (end-start)*k/ticks
        text(x, .656, f"{limit*k/ticks:g}", 10, muted, ha="center")
        bar(x, .115, .0009, .515, "#dfe7ed")

for index, case in enumerate(cases):
    y = .60 - .065*index
    text(.036, y, run.utc(case["time"]).strftime("%d %b   %H:%M"), 12)
    a, b, q = [rows[case[k]] for k in ("i", "j", "q")]
    for key, start, end, limit, _ in panels:
        if q[key] is None:
            bar(start-.006, y-.023, end-start+.012, .046, "#fff1da")
            text((start+end)/2, y, "Unreadable · used rhythm", 11, "#874508", ha="center")
            continue
        scale = (end-start)*(1000 if key == "gap" else 1)/limit
        left, right = [start+float(abs(q[key]-r[key]))*scale for r in (a, b)]
        assert start <= left < right <= end
        bar(left, y-.0016, right-left, .0032, "#96aabb")
        dot(left, y, linked, "o")
        dot(right, y, other, "D")
bar(.036, .094, .931, .0017, "#cad7e1")
text(.036, .049, "Combined  8/8     ·     Rhythm  8/8     ·     Pulse spacing  6/8", 11.5, weight="bold")
text(.967, .049, "S09 WhaleSonic   /   T-2686   /   T-2956", 10.5, muted, ha="right")
fig.savefig(HERE/"distances.png", metadata={"Software": "Matplotlib"})
