"""Draws far.png: buzzes heard in an hour of following, by the distance and the depth of the whale. python3 far_picture.py"""

import matplotlib

from far import HERE, drawn
from far_depth import load, rate

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KM, DEPTHS = ((0, 1.5, "up to 1.5 km"), (1.5, 2.5, "1.5 to 2.5 km"), (2.5, 6, "2.5 km or more")), ((600, 9000, "deeper than 600 m", "#17456b"), (400, 600, "400 to 600 m", "#4f93c4"), (0, 400, "less than 400 m", "#b9d5ea"))
_, km, depth, _, day, h, n, *_ = load()
take = drawn(day)
f, a = plt.subplots(figsize=(10, 4.8), layout="constrained")
for q, (near, far, _) in enumerate(KM):
    for c, (up, down, text, colour) in enumerate(DEPTHS):
        k = (km >= near) & (km < far) & (depth >= up) & (depth < down)
        r, low, high = rate(k, take, n, h)
        x = q + (c - 1) * .28
        a.bar(x, r, .26, color=colour, label=text if not q else None)
        a.errorbar(x, r, [[r - low], [high - r]], color="black", capsize=3, lw=1.2)
        a.text(x, high + .3, f"{r:.1f}\n{n[k].sum():.0f} in {h[k].sum():.1f} h", ha="center", va="bottom", fontsize=9)
a.set(xticks=range(3), xticklabels=[t for *_, t in KM], ylim=(0, 22), xlabel="Distance of the whale from the recorder", ylabel="Buzzes heard in an hour of following")
a.legend(title="Depth of the whale", frameon=False, loc="upper right")
a.spines[["top", "right"]].set_visible(False)
f.savefig(HERE / "far.png", dpi=110)
