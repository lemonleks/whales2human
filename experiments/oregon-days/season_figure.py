"""python3 season_figure.py OUT.png: September to February against March to July in the three years that we knew and in the three of plan-season.md, from the tables here and in ../oregon-seasons"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import season  # noqa: E402

INK, KNOWN, NEW = "#334155", "#94a3b8", "#1f5fa8"


def main(out):
    q = season.judged_days()  # before known(), which changes the lists of the other programs
    rows = [(y, NEW, [q[q.season == f"{y}, {s}"] for s in (season.DOWN, season.UP)]) for y in season.YEARS]
    d = season.known()
    rows += [(f"{y} to {y + 1}", KNOWN, [d[(d.run == y) & d.month.isin(m)] for m in (season.LOW, season.HIGH)]) for y in (2016, 2021, 2022)]
    fig, a = plt.subplots(figsize=(9, 3.9))
    for k, (name, colour, pair) in enumerate(sorted(rows, key=lambda r: r[0])):
        for column, style in (("heard", "o-"), ("seen", "o--")):
            a.plot([k - 0.18, k + 0.18], [100 * g[column].mean() for g in pair], style, color=colour, lw=2.2 if column == "heard" else 1.4, ms=7 if column == "heard" else 4.5, mfc=colour if column == "heard" else "white")
        a.text(k - 0.18, -3, f"{len(pair[0])}", ha="center", va="top", fontsize=8, color="#64748b")
        a.text(k + 0.18, -3, f"{len(pair[1])}", ha="center", va="top", fontsize=8, color="#64748b")
    a.text(-0.62, -3, "days", ha="right", va="top", fontsize=8, color="#64748b")
    a.set(xlim=(-0.5, len(rows) - 0.5), ylim=(0, 60), yticks=[0, 20, 40, 60], yticklabels=["0", "20%", "40%", "60%"])
    a.set_xticks(range(len(rows)), [r[0] for r in sorted(rows, key=lambda r: r[0])])
    a.tick_params(length=0, colors=INK)
    a.tick_params(axis="x", pad=22)
    a.grid(axis="y", color="#cbd5e1", lw=0.7)
    a.set_axisbelow(True)
    for s in a.spines.values():
        s.set_visible(False)
    for colour, style, label in ((NEW, "o-", "the three years of the test"), (KNOWN, "o-", "the three years that gave the idea"), (INK, "o--", "only what both AI reviewers call sperm whale")):
        a.plot([], [], style, color=colour, mfc="white" if "--" in style else colour, label=label)
    fig.legend(loc="upper center", ncols=3, frameon=False, fontsize=9, labelcolor=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(season.read.outside(out), dpi=110)


if __name__ == "__main__":
    main(sys.argv[1])
