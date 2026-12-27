"""The way of the neighbours before and after a buzz, as a picture. Made after the count of towards.py, it changes nothing in it

    python3 towards_picture.py OUT FOLDER     writes towards.png; OUT and FOLDER as for towards.py"""

import collections
import pathlib
import sys

import matplotlib
import numpy as np

import towards

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
EDGES = np.arange(-95, 96, 10.)
SECONDS = (EDGES[1:] + EDGES[:-1]) / 2


def course(b, t, side, before, rb, ra, draw):
    """In place of towards.planted, which gets the same whale and time. How far B's bearing lies from where its way before t would have led it, positive towards A, in steps of 10 s. And how far it
    would lie there, had B turned straight to A at t + 10 s"""
    _, c, a = b
    s = c - t
    k = (s >= -towards.AWAY[1]) & (s <= -towards.AWAY[0])
    line = before / 60 * s
    off = np.sign(side) * (a - line - np.median(a[k] - line[k]))
    seen = [np.median(off[(s >= i) & (s < j)]) if ((s >= i) & (s < j)).sum() >= 2 else np.nan for i, j in zip(EDGES, EDGES[1:])]
    # the same geometry as in towards.planted
    v = np.clip(np.radians(before) / 60 * rb, -towards.SPEED, towards.SPEED)
    along = draw.choice((-1, 1)) * np.sqrt(towards.SPEED ** 2 - v ** 2)
    n = np.arange(0, towards.AWAY[1] + 1.)
    x, y = rb + along * n, v * n
    turn = towards.TURN
    to = np.array([ra * np.cos(np.radians(side)), ra * np.sin(np.radians(side))]) - (x[turn], y[turn])
    to = to / np.linalg.norm(to) * towards.SPEED
    x2, y2 = np.r_[x[:turn], x[turn] + to[0] * (n[turn:] - turn)], np.r_[y[:turn], y[turn] + to[1] * (n[turn:] - turn)]
    change = np.sign(side) * np.degrees(np.unwrap(np.arctan2(y2, x2)) - np.unwrap(np.arctan2(y, x)))
    return np.array([seen, np.interp(SECONDS, n, change, left=0)])


def middle(lines, times=2000):
    """The middle case at each step, and 95% by drawing days"""
    days = collections.defaultdict(list)
    for r in lines:
        days[r["day"]].append(r["turned"][0])
    days = [np.array(v) for v in days.values()]
    draw = np.random.default_rng(5)
    many = [np.nanmedian(np.concatenate([days[i] for i in draw.integers(0, len(days), len(days))]), 0) for _ in range(times)]
    return np.nanmedian(np.concatenate(days), 0), *np.nanquantile(many, (.025, .975), axis=0)


def main(out, folder):
    towards.planted = course
    calm, _, buzzes = towards.read(out, folder, True)
    mid, low, high = middle(buzzes)
    rest = middle(calm, 1)[0]
    turned = np.array([r["turned"][0] + r["turned"][1] for r in buzzes])
    every = np.nanmedian(turned, 0)
    draw = np.random.default_rng(6)  # every fifth turns: which ones, by lot, 200 times
    fifth = np.mean([np.nanmedian(np.where((draw.random(len(turned)) < .2)[:, None], turned, [r["turned"][0] for r in buzzes]), 0) for _ in range(200)], 0)
    for name, v in (("buzz", mid), ("low", low), ("high", high), ("calm", rest), ("all turn", every), ("every fifth", fifth)):
        print(f"{name:12}", " ".join(f"{x:5.2f}" for x in v))
    print(len(buzzes), "cases,", len(calm), "calm minutes")

    plt.rcParams |= {"font.family": "DejaVu Sans", "font.size": 12}
    f, ax = plt.subplots(figsize=(9.6, 5.6), layout="constrained")
    ax.axvline(0, color="#999", lw=1)
    ax.fill_between(SECONDS, low, high, color="#1f6f8b", alpha=.22, lw=0)
    ax.plot(SECONDS, mid, color="#1f6f8b", lw=2.6)
    ax.plot(SECONDS, rest, color="#888", lw=1.4, ls=":")
    k = SECONDS >= -5
    ax.plot(SECONDS[k], every[k], color="#c8553d", lw=2.2, ls="--")
    ax.set(xlim=(-95, 132), ylim=(-1.6, 2.6), xticks=range(-90, 91, 30), xlabel="seconds before and after the buzz begins",
           ylabel="degrees towards the whale that buzzed,\nbeside the neighbour's way before")
    for y, words, color in ((every[-1], "had all turned\nto it at once", "#c8553d"), (mid[-1], "the middle\nneighbour", "#1f6f8b")):
        ax.text(93, y, words, color=color, va="center", fontsize=11)
    ax.text(2, 2.42, "a whale closes in on prey", color="#666", fontsize=11, va="center")
    ax.set_title(f"After a whale's buzz its neighbours on balance keep their way: {len(buzzes)} cases", loc="left", fontsize=14)
    ax.spines[["top", "right"]].set_visible(False)
    f.savefig(HERE / "towards.png", dpi=130)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
