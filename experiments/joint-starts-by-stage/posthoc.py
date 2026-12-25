"""Attempts to break the result of score.py, all chosen after the score. See the result page.

python3 -I experiments/joint-starts-by-stage/posthoc.py DIR
"""
import collections
import importlib.util
import pathlib
import random
import sys

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).resolve().parent / "score.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
P, L = S.P, S.P.L0


def aligned(w, o):
    """Clicks of the other coda that sit on a wearer click after one common shift, within 5 ms, best shift."""
    return max(sum(any(abs(a + d - b) <= .005 for a in w.clicks) for b in o.clicks)
               for d in {b - a for a in w.clicks for b in o.clicks})


def regular(c):
    """Even gaps, as in setting-dive/setting.py."""
    return bool(c.gaps) and max(c.gaps) < 1.5 * min(c.gaps)


def side(s):
    return {"descent": 1, "surface": 0, "shallow": 0, "ascent": 0}.get(s)


def main(root):
    bouts, (tags, others, date) = S.stages(), S.load(root)
    data = {date[t]: S.pieces(cs, bouts[t]) for t, cs in tags.items()}
    rows = S.table(data)
    seen = S.ratio(rows)
    total = sum(r[2] for r in rows)

    print(f"observed ratio {seen:.2f}\n\n1. CHANCE LIMITS")
    for spread in (.5, 1, 2):
        w = S.worlds(rows, 1, total, spread)
        print(f"made-up worlds, spread {spread}: as high {sum(x >= seen for x in w) / len(w):.4f}, 97.5% point {w[int(.975 * len(w))]:.2f}")
    by, rng, high = collections.defaultdict(list), random.Random(1), 0
    for r in rows:
        by[r[0]].append(r)
    for _ in range(10000):
        new = []
        for rs in by.values():
            g = [r[1] for r in rs]
            rng.shuffle(g)
            new += [(r[0], x, r[2], r[3]) for r, x in zip(rs, g)]
        high += S.ratio(new) >= seen - 1e-9
    print(f"stages dealt anew among the stretches of a date: as high {high / 10000:.4f}")
    num = den = 0
    for d, rs in by.items():
        for g in (0, 1):
            x = [r for r in rs if r[1] == g]
            if len(x) > 1:
                rate = sum(r[2] for r in x) / sum(r[3] for r in x)
                num += sum((r[2] - rate * r[3]) ** 2 - rate * r[3] for r in x)
                den += sum((rate * r[3]) ** 2 for r in x)
    print(f"spread of the real stretches, by moments {num / den:.2f}")

    print("\n2. ONE STRETCH LEFT OUT")
    out = sorted((S.ratio(rows[:i] + rows[i + 1:]), rows[i]) for i in range(len(rows)))
    print(f"lowest {out[0][0]:.2f} without {out[0][1][0]} {out[0][1][2]}/{out[0][1][3]:.2f}, next {out[1][0]:.2f}, highest {out[-1][0]:.2f}")

    print("\n3. ONE CODA LISTED FOR TWO WHALES")
    near = collections.defaultdict(list)
    for t, cs in tags.items():
        for c, a, b in P.clusters(P.screen(cs)[0]):
            for w in c:
                for o in c:
                    g = side(S.stage(bouts[t], w.start))
                    if w.voice == "w" and o.voice != "w" and g is not None:
                        d = o.start - w.start
                        if -L <= d < L or abs(d) < 1:
                            near[g, "near" if -L <= d < L else "far"].append((t, w, o, d))
    for g, name in ((1, "down"), (0, "not down")):
        for k in ("near", "far"):
            v = near[g, k]
            al = sum(aligned(w, o) >= max(3, len(o.clicks) - 1) for _, w, o, _ in v)
            two = [w.s01 != o.s01 for _, w, o, _ in v if w.s01 and o.s01]
            print(f"{name}, {k}: {len(v)} pairs, {al} where all clicks of the other coda but one fit the wearer's to 5 ms; in S01 both listed {len(two)}, two voices {sum(two)}")
    print("on the way down, delay of the other start in ms: " + ", ".join(
        f"{1000 * d:.0f}" for _, w, o, d in sorted(near[1, "near"], key=lambda x: x[3])))
    for false in (.1, .22, .3, .4, .5, .6):
        x = [(d, g, o * (1 - false) if g else o, n) for d, g, o, n in rows]
        print(f"if {false:.0%} of the near pairs on the way down were false and none elsewhere: ratio {S.ratio(x):.2f}")

    print("\n4. THE KIND OF CODA, the wearer's: even gaps or not")
    split, tot = [], collections.Counter()
    for t, cs in tags.items():
        for c, a, b in P.clusters(P.screen(cs)[0]):
            oth = [x.start - a for x in c if x.voice != "w"]
            for w in c:
                g = side(S.stage(bouts[t], w.start))
                if w.voice == "w" and g is not None:
                    O, N = S.count([w.start - a], oth, b - a, L)
                    split.append(((date[t], regular(w)), g, O[0] + O[1], N[0] + N[1]))
                    tot[g, regular(w), "o"] += O[0] + O[1]
                    tot[g, regular(w), "n"] += N[0] + N[1]
    for g in (1, 0):
        for r in (True, False):
            print(f"{'down' if g else 'not down'}, {'even' if r else 'uneven'}: {tot[g, r, 'o']} / {tot[g, r, 'n']:.1f} = {tot[g, r, 'o'] / tot[g, r, 'n']:.2f}")
    print(f"ratio inside a date and a kind {S.ratio(split):.2f}")
    print(f"even over uneven, inside a date and a side {S.ratio([((k[0], g), int(k[1]), o, n) for k, g, o, n in split]):.2f}")

    print("\n5. WHAT THE OTHER TAGGED WHALE OF THE DATE DID at each near start on the way down, clocks by TagOnTime")
    on = {r["Tag"]: sum(int(x) * y for x, y in zip(r["TagOnTime"].split(":"), (3600, 60, 1)))
          for r in P.table(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv") if r["TagOnTime"].count(":") == 2}
    for g, name in ((1, "down"), (0, "not down")):
        got = collections.Counter()
        for t, w, _, _ in near[g, "near"]:
            for u in bouts:
                if u != t and u[:-1] == t[:-1] and u in on and t in on:
                    got[S.stage(bouts[u], w.start + on[t] - on[u]) or "no record"] += 1
        print(f"wearer {name}: {dict(got)}")


if __name__ == "__main__":
    main(sys.argv[1])
