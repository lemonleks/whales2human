#!/usr/bin/env python3
"""Step 2 as plan.md says it, without the half-minutes of ships: python3 count_clean.py test.csv clicks.csv.gz

Counts the clicks of clean_again.py. Marks, weeks and draws are those of count_six.py. Made after the count.
Beside it, without a vote: how many clicks stand at a line by chance? p is the share of the other clicks that stand there when the line is moved aside (eight delays). If E clicks of all n are echoes, then E + p (n - E) stand at the line. Each recording by itself.
"""
import csv, gzip, sys
import numpy as np
import count_six as s

c = s.c; c.RUNS = s.RUNS


def rows(f):
    o = {}
    for q in csv.DictReader(gzip.open(f, "rt")): o.setdefault(q["recording"], []).append([float(q["db"]), *(int(q[k]) for k in "ship line later any chance old new".split())])
    R = []
    for name, v in sorted(o.items()):
        a = np.array(v); ship, line, later, any_, chance, old, new = (a[:, i] for i in range(1, 8)); on = ship == 0; r = dict(recording=name, ship=int((~on).sum()), all=int(on.sum()))
        for k, m in dict(line=on & (line > 0), later=on & (later > 0) & (any_ == 0), neither=on & (any_ == 0) & (later == 0)).items(): r[k], r[k + "_old"], r[k + "_new"] = int(m.sum()), int((m & (old > 0)).sum()), int((m & (new > 0)).sum())
        q = on & (line == 0); p = chance[q].sum() / 8 / max(q.sum(), 1); r["echoes"] = max(0., (r["line"] - p * r["all"]) / (1 - p)) if p < 1 else 0.; R.append(r)
    return R


def count(R, name):
    K = sorted({c.week(r) for r in R}); f = lambda k: (R, lambda r: r[k]); U = c.Units(K, *map(f, ("line", "line_old", "line_new", "later", "later_old", "later_new", "neither", "neither_old", "neither_new", "echoes"))); n = U.all; of = c.of; d = lambda i: lambda x: of(i + 2, i)(x) - of(i + 1, i)(x); G = U.get
    print(f"{name}: {len(R)} recordings, {len(K)} weeks of a recorder; clicks of 18 dB or more: {sum(r['ship'] for r in R)} in half-minutes of ships, left out, {sum(r['all'] for r in R)} others")
    for i, t in ((0, "gone at a confirmed line"), (3, "gone 40 ms later"), (6, "lost at no line")): print(f"   {t:26s} of {n[i]:6.0f}: old {c.say(G(of(i + 1, i)))}, new {c.say(G(of(i + 2, i)))}, difference {c.say(G(d(i)), True)}")
    net, lost, more = G(lambda x: d(0)(x) - d(3)(x)), G(of(8, 6)), G(d(6)); print(f"   more gone at a confirmed line, less what is more gone 40 ms later: {c.say(net, True)}"); print(f"   at a confirmed line by chance: {100 * (1 - n[9] / max(n[0], 1)):.0f} of 100; gone for each 100 that are more than chance: old {c.say(G(of(1, 9)))}, new {c.say(G(of(2, 9)))}"); return [bool(net[1] > 0), bool(lost[0] <= c.LOST), bool(more[2] <= c.MORE)]


if __name__ == "__main__":
    T = {"p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]): r["region"] for r in csv.DictReader(open(sys.argv[1]))}; R = rows(sys.argv[2]); q = count(R, "all regions (vote)"); print("2 take out:", c.yes(*q), dict(zip(("more, whole range above 0", "at most 3 of 100 lost", "surely not 1 more lost"), q)))
    [print("  ", c.yes(*count([r for r in R if T[r["recording"]] == g], g))) for g in sorted(set(T.values()))]; m = max(R, key=lambda r: r["line"]); count([r for r in R if r is not m], f"without {m['recording']}, which has the most such clicks"); D = [count([r for r in R if T[r["recording"]] != g], "without " + g) for g in sorted(set(T.values()))]
