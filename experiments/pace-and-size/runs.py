"""The same tagged whales, sorted as the authors of the method do it: a class only where five windows in a row agree, otherwise undecided. plan-runs.md

    python3 runs.py try                                          made-up whales
    python3 runs.py count clall.txt ListOfTagsUsed.txt runs.csv

Solsona-Berga and others 2022: windows of five minutes, gaps from 0.3 to 1.4 s, the fullest step of 0.1 s, "indecisive (less than 5 consecutive windows with a consistent ICI)". They do it by eye,
this is a program. Inputs, whales and drawing as in tags.py"""

import hashlib
import sys

import numpy as np
from tags import CLASSES, LEAST, MALES, SHA, WINDOW, share, verdict

STEPS, ROW = np.arange(3, 15) / 10, 5


def classes(t):
    """For every window from the first click on its class, 0 to 2, or -1 with fewer than 15 gaps"""
    t = np.asarray(t, float)
    if len(t) < 2:
        return np.zeros(0, int)
    gap, at = np.diff(t), t[1:] - t[0]
    out = np.full(int(at[-1] // WINDOW) + 1, -1)
    for w in range(len(out)):
        h = np.histogram(gap[(at >= w * WINDOW) & (at < (w + 1) * WINDOW)], STEPS)[0]
        if h.sum() >= LEAST:
            out[w] = 0 if h.argmax() <= 2 else 1 if h.argmax() <= 4 else 2
    return out


def decided(c):
    """How many windows lie in rows of five or more of one class, for each class; how many such rows; and how many windows there are"""
    many, rows, a = np.zeros(3, int), np.zeros(3, int), 0
    for b in range(1, len(c) + 1):
        if b == len(c) or c[b] != c[a]:
            if c[a] >= 0 and b - a >= ROW:
                many[c[a]] += b - a
                rows[c[a]] += 1
            a = b
    return many, rows, int((c >= 0).sum())


def say(rows, draw):
    """rows: tag, who, windows in rows by class, rows by class, windows"""
    out = {}
    for who in ("males", "females"):
        every = [r for r in rows if r[1] == who]
        v = [r for r in every if sum(r[2])]
        m, low, high = share([r[2] / sum(r[2]) for r in v], [r[0][:8] for r in v], draw)
        out[who] = m, low, high
        print(f"{len(v)} of {len(every)} {who} have a class somewhere, {np.mean([sum(r[2]) / r[4] for r in every]):.0%} of their windows. Of these: " + ", ".join(f"{c} {a:.0%} ({b:.0%} to {d:.0%})" for c, a, b, d in zip(CLASSES, m, low, high)))
        print("   whales with such a row: " + ", ".join(f"{c} {sum(r[3][i] > 0 for r in every)}" for i, c in enumerate(CLASSES)) + f"; both “social group” and “adult male” {sum(r[3][0] > 0 and r[3][2] > 0 for r in every)}")
        print("   rows: " + ", ".join(f"{c} {sum(r[3][i] for r in every)}" for i, c in enumerate(CLASSES)) + ". Class of most of the decided windows: " + ", ".join(f"{c} {sum(int(np.argmax(r[2])) == i for r in v)}" for i, c in enumerate(CLASSES)))
    print("VERDICT, of the windows with a class")
    verdict("1. Does the method find the males, in more than half?", out["males"][1][2], out["males"][2][2], 0.5, "yes", "no")
    verdict("2. Does it take them for a social group, in more than a tenth?", out["males"][1][0], out["males"][2][0], 0.1, "yes", "no")
    verdict("3. Does it take females for adult males, in more than a tenth?", out["females"][1][2], out["females"][2][2], 0.1, "yes", "no")


if __name__ == "__main__":
    draw = np.random.default_rng(1)
    if sys.argv[1:] == ["try"]:
        assert [list(map(list, decided(np.array(c))[:2])) for c in ([0] * 4, [0] * 5, [0] * 5 + [-1] + [0] * 4, [2] * 6 + [0] * 5)] == [[[0] * 3, [0] * 3], [[5, 0, 0], [1, 0, 0]], [[5, 0, 0], [1, 0, 0]], [[5, 0, 6], [1, 0, 1]]]
        for name, long in (("males change between 0.5 and 0.95 s from window to window", 1), ("males change every ten windows", 10)):
            print(f"\nMade up, {name}")
            rows = []
            for who, n in (("males", 17), ("females", 38)):
                for i in range(n):
                    pace = np.repeat(np.where(draw.random(60 // long) < (0.4 if who == "males" else 1), 0.5, 0.95), long)
                    t = np.cumsum(np.concatenate([x * np.exp(draw.normal(0, 0.1, int(300 / x))) for x in pace]))
                    rows.append((f"{who[:2]}{i // 2:02d}_000", who, *decided(classes(t))))
            say(rows, draw)
        sys.exit()
    import pandas as pd

    for i, right in SHA.items():
        assert hashlib.sha256(open(sys.argv[i + 1], "rb").read()).hexdigest() == right, sys.argv[i + 1]
    clicks = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
    sex = pd.read_csv(sys.argv[3], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
    rows = []
    for tag, v in clicks.groupby("tag"):
        if tag in sex.index and (tag in MALES or sex.sex[tag] in ("F", "AF")):
            rows.append((tag, "males" if tag in MALES else "females", *decided(classes(np.unique(v.t)))))
    assert len(rows) == 17 + 38
    say(rows, draw)
    head = ["tag", "votes_as", "windows", *(f"in_rows_{c.replace(' ', '_')}" for c in CLASSES), *(f"rows_{c.replace(' ', '_')}" for c in CLASSES)]
    pd.DataFrame([(r[0], r[1], r[4], *r[2], *r[3]) for r in rows], columns=head).to_csv(sys.argv[4], index=False, lineterminator="\n")
