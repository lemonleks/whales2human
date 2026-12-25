"""python3 company_figure.py   draws company.png from development-whales.csv and test-whales.csv"""
import numpy as np

import figure as F
from company import CLEAR, HOURS, LINE, sums
from company_after import joined
from review import pairs, read

plt = F.plt
plt.close("all")
D = joined(read("development-whales.csv"), read("test-whales.csv"))
day = np.unique(D["day"], return_inverse=True)[1]
total = day.max() + 1
ok, gap = pairs(D, False)
c, angle = D["y"][0], np.cos(np.radians(D["bear"][:, None] - D["bear"]))
r = np.random.default_rng(0).integers(total, size=(10001, total))
r[0] = np.arange(total)
SETS = (("same way", "#2a78d6", "o", 1), ("opposite ways", "#eb6834", "D", -1))
STEPS = (("one\nrecording", D["file"][:, None] == D["file"]), ("other recording,\nup to 1.5 h apart", (D["file"][:, None] != D["file"]) & (abs(gap) <= HOURS)), ("three days\napart or more", abs(gap) >= 72))
fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
for ax, q, title in zip(axes, (1, 3), ("Depth", "Click pace")):
    ax.axhline(0, color="#8c959f", lw=1)
    y = D["y"][q]
    g = np.isfinite(y) & (np.nan_to_num(abs(c)) > CLEAR)
    for x, (label, step) in enumerate(STEPS):
        i, j = np.nonzero(ok & np.tri(len(gap), k=-1, dtype=bool) & step & g[None] & g[:, None] & (abs(angle) > LINE))
        way = np.sign(c[i] * c[j] * angle[i, j])
        for name, colour, mark, sign in SETS:
            p = sums(y, i, j, day[i], way == sign, total)
            v = p[0][r].sum(1) / p[1][r].sum(1)
            a, b = np.percentile(v[1:], [2.5, 97.5])
            print(title, label.replace("\n", " "), name, f"{v[0]:+.2f} ({a:+.2f} to {b:+.2f})", p[2].sum(), "pairs", (p[2] > 0).sum(), "station-days")
            at = x - .12 * sign
            ax.plot([at] * 2, [a, b], color=colour, lw=2, solid_capstyle="round", zorder=2)
            ax.plot(at, v[0], mark, color=colour, ms=8, mec="white", mew=1.5, zorder=3, label=name if x == 0 else None)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_xticks(range(3), [s[0] for s in STEPS], fontsize=9)
    ax.set_xlim(-.5, 2.5)
    ax.grid(axis="y", color=F.GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_ylabel("Likeness of two whales (0 = none)")
fig.legend(*axes[0].get_legend_handles_labels(), title="The two whales swim", title_fontsize=10, loc="upper left", ncol=2, frameon=False, bbox_to_anchor=(.06, 1.02), fontsize=10)
fig.text(.5, .015, "How far apart in time the two whales were heard. Three seasons, bars: 95% interval over station-days", ha="center", color=F.SOFT, fontsize=9)
fig.tight_layout(rect=(0, .04, 1, .9))
fig.savefig(F.HERE / "company.png", dpi=170)
