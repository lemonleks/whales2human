"""Do whales start codas at the same moment more often while the tagged whale goes down? See plan.md.

python3 -I experiments/joint-starts-by-stage/score.py --test
python3 -I experiments/joint-starts-by-stage/score.py DIR --worlds   # exposure and made-up worlds, no observed count
python3 -I experiments/joint-starts-by-stage/score.py DIR --score

DIR holds S19A/ and S01/ as in experiments/README.md. Standard library only.
Tag reader, screens, stretches and the exact chance of a shifted pair come from answer-or-together/score.py.
"""
import bisect
import collections
import csv
import importlib.util
import math
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("parent", HERE.parent / "answer-or-together" / "score.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

SPREAD, WORLDS, HIGH, LOW = 0.5, 4000, 2.20, 0.40
SECOND = "sw078b sw078c sw090b sw091b sw100a sw106b sw114a sw119b sw133b".split()
ANSWERS = (1.247, 0.059, 0.069)          # g, p_w, p_o of "tuned primary" in answer-or-together/output.txt


def windows(L):
    return (-L, 0), (0, L), (-1, -L), (L, 1)


def stages():
    out = collections.defaultdict(list)
    with open(HERE.parent / "behaviour-labels" / "bouts.csv", newline="") as f:
        for r in csv.DictReader(f):
            out["sw" + r["tag"].split("_")[1]].append((float(r["start_s"]), float(r["end_s"]), r["phase"], r["phase_b"]))
    return out


def stage(bouts, t, method=2):
    i = bisect.bisect_right(bouts, t, key=lambda b: b[0]) - 1
    return bouts[i][method] if i >= 0 and t < bouts[i][1] else ""


def count(wear, oth, span, L):
    """Observed and expected pairs in the four windows, times from the start of the stretch."""
    O, N = [0] * 4, [0.0] * 4
    for w in wear:
        for o in oth:
            for i, (a, b) in enumerate(windows(L)):
                O[i] += a <= o - w < b if a else 0 <= o - w < b
                N[i] += sum(P.chance(o, w, k, span, a, b) for k in (-1, 0, 1))
    return O, N


def pieces(codas, bouts, L=P.L0, method=2):
    """One row for each stage of the wearer in each stretch: stage, stretch, observed, expected."""
    out = []
    for k, (cs, a, b) in enumerate(P.clusters(P.screen(codas)[0])):
        oth, by = [c.start - a for c in cs if c.voice != "w"], collections.defaultdict(list)
        for c in cs:
            if c.voice == "w":
                by[stage(bouts, c.start, method)].append(c.start - a)
        out += [(s, k, *count(w, oth, b - a, L)) for s, w in sorted(by.items()) if s]
    return out


def ratio(rows):
    """Common ratio of the rates inside a date, down over not down. rows: date, down, observed, expected.
    Given the pairs of a date, how many fall on the way down is binomial. Solved by bisection."""
    d = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])
    for date, down, o, n in rows:
        d[date][down] += o
        d[date][2 + down] += n
    d = [v for v in d.values() if v[2] > 0 and v[3] > 0]
    x, lo, hi = sum(v[1] for v in d), -5.0, 5.0
    for _ in range(40):
        q = math.exp((lo + hi) / 2)
        if sum((v[0] + v[1]) * q * v[3] / (q * v[3] + v[2]) for v in d) < x:
            lo = math.log(q)
        else:
            hi = math.log(q)
    return math.exp((lo + hi) / 2)


def poisson(rng, mu):
    limit, k, p = math.exp(-mu), 0, rng.random()
    while p > limit:
        k, p = k + 1, p * rng.random()
    return k


def worlds(rows, r, total, spread=SPREAD, m=WORLDS):
    """Estimates on made-up worlds with a true ratio r and `total` pairs on average."""
    rng = random.Random(f"{r:.4f}-{spread}")
    mu = [n * (r if down else 1) for _, down, _, n in rows]
    mu = [x * total / sum(mu) for x in mu]
    return sorted(ratio([(d, g, poisson(rng, x * (rng.gammavariate(1 / spread, spread) if spread else 1)), n)
                         for (d, g, _, n), x in zip(rows, mu)]) for _ in range(m))


def table(data, use=(0, 1), top=("surface", "shallow", "ascent")):
    """Pieces as rows for ratio(), only dates with both sides."""
    rows = [(d, int(s == "descent"), sum(o[i] for i in use), sum(n[i] for i in use))
            for d, ps in data.items() for s, _, o, n in ps if s == "descent" or s in top]
    both = {d for d, g, _, n in rows if g and n > 0} & {d for d, g, _, n in rows if not g and n > 0}
    return [r for r in rows if r[0] in both]


def show(label, rows, spread=True):
    o, n = ([sum(r[k] for r in rows if r[1] == g) for g in (1, 0)] for k in (2, 3))
    r = ratio(rows)
    if spread:
        w = worlds(rows, min(max(r, .05), 20), sum(o), m=1000)
        spread = f", estimates of worlds with this ratio {w[25]:.2f} to {w[974]:.2f}"
    print(f"{label}: down {o[0]} / {n[0]:.1f} = {o[0] / n[0]:.2f}; not down {o[1]} / {n[1]:.1f} = {o[1] / n[1]:.2f}; "
          f"ratio inside a date {r:.2f} on {len({x[0] for x in rows})} dates{spread or ''}", flush=True)
    return r


def load(root):
    """The parent's tag of each date, and the other tags of those dates."""
    main, date = P.load(root)
    return main, {t: cs for t in SECOND if (cs := second(root, t))}, date


def second(root, tag):
    """The parent's reader on one tag only, so that its choice of one tag for a date leaves this one."""
    table_, P.table = P.table, lambda r, rel: [x for x in table_(r, rel) if "S19A" not in rel or x["Tag"] == tag]
    try:
        return P.load(root)[0].get(tag)
    finally:
        P.table = table_


def main(root, mode):
    bouts, (tags, others, date) = stages(), load(root)
    data = {date[t]: pieces(cs, bouts[t]) for t, cs in tags.items()}
    rows = table(data)
    print("exposure, expected pairs within 0.15 s by stage of the wearer")
    for d, ps in sorted(data.items()):
        e = collections.Counter()
        for s, _, _, n in ps:
            e[s] += n[0] + n[1]
        print(f"  {d}: " + ", ".join(f"{s} {x:.2f}" for s, x in sorted(e.items())))
    if mode == "--worlds":
        total = 2.4 * sum(r[3] for r in rows)
        for spread in (0, .25, .5, 1):
            null = worlds(rows, 1, total, spread)
            print(f"spread {spread}: limits with no difference {null[int(.025 * WORLDS)]:.2f} to {null[int(.975 * WORLDS)]:.2f}")
            for r in (1, 1.5, 2, 2.5, 3, 4):
                w = worlds(rows, r, total, spread)
                print(f"  true {r}: median {st.median(w):.2f}, at least {HIGH} in {sum(x >= HIGH for x in w) / WORLDS:.2f}, "
                      f"at most {LOW} in {sum(x <= LOW for x in w) / WORLDS:.2f}, at most 1 in {sum(x <= 1 for x in w) / WORLDS:.3f}")
        return
    print("\nPLANNED VOTE")
    r = show("within 0.15 s", rows)
    one = {d: ratio([x for x in rows if x[0] != d]) for d in sorted({x[0] for x in rows})}
    print("  without one date: " + ", ".join(f"{d} {x:.2f}" for d, x in one.items()))
    print("VERDICT: " + ("MORE ON THE WAY DOWN" if r >= HIGH and min(one.values()) > 1 else
                         "LESS ON THE WAY DOWN" if r <= LOW and max(one.values()) < 1 else "UNDECIDED"))
    print("\nPLANNED CHECKS")
    far = show("0.15 to 1 s, both sides", table(data, (2, 3)))
    print(f"  near over far {r / far:.2f}")
    show("the other starts first, within 0.15 s", table(data, (0,)))
    show("the wearer starts first, within 0.15 s", table(data, (1,)))
    show("against shallow dives only", table(data, top=("shallow",)))
    show("against the surface only", table(data, top=("surface",)))
    show("stages by depth alone", table({date[t]: pieces(cs, bouts[t], method=3) for t, cs in tags.items()}))
    for L in (.05, .10, .20):
        show(f"within {L:.2f} s", table({date[t]: pieces(cs, bouts[t], L) for t, cs in tags.items()}))
    show("second tags of the same dates", table({t: pieces(cs, bouts[t]) for t, cs in others.items()}))
    pool = [(0, int(s == "descent"), o[0] + o[1], n[0] + n[1]) for ps in data.values() for s, _, o, n in ps]
    show("all 14 dates as one, partly known before", pool)
    print("\nONLY ANSWERS, the parent's planted whales scored by stage")
    raw = {t: P.clusters(P.screen(cs)[0]) for t, cs in tags.items()}
    jobs, pools = P.prepare({t: v for t, v in raw.items() if v})
    est = []
    for k in range(300):
        rng, got = random.Random(f"answers-{k}"), collections.defaultdict(list)
        for j in jobs:
            w = P.plant(rng, j, pools, "answer", P.L0, *ANSWERS)
            oth, by = [s - j[1] for v, s, _ in w if v != "w"], collections.defaultdict(list)
            for v, s, _ in w:
                if v == "w":
                    by[stage(bouts[j[0]], s)].append(s - j[1])
            got[date[j[0]]] += [(s, 0, *count(x, oth, j[2] - j[1], P.L0)) for s, x in by.items() if s]
        est.append(ratio(table(got)))
    est.sort()
    print(f"ratio inside a date: median {st.median(est):.2f}, 95% {est[7]:.2f} to {est[292]:.2f}, as high as observed {sum(x >= r for x in est)} of 300")
    print("\nPIECES, observed / expected within 0.15 s")
    for d, ps in sorted(data.items()):
        print(f"  {d}: " + "; ".join(f"{s} #{k} {o[0] + o[1]}/{n[0] + n[1]:.2f}" for s, k, o, n in ps))


def test():
    # four windows add up to the parent's three, observed and expected
    wear, oth = [0.0, 5.2, 9.0, 30.1], [0.1, 5.1, 9.9, 20.0, 29.6]
    O, N = count(wear, oth, 40.0, .15)
    p, q = P.counts(wear, oth, 40.0, .15)
    assert [O[0] + O[1], O[2], O[3]] == p and all(abs(a - b) < 1e-9 for a, b in zip((N[0] + N[1], N[2], N[3]), q))
    # one date has a closed form; a second date with another level must not move the ratio
    one = [("a", 1, 6, 2.0), ("a", 0, 10, 10.0)]
    assert abs(ratio(one) - 3) < 1e-6 and abs(ratio(one + [("b", 1, 60, 2.0), ("b", 0, 100, 10.0)]) - 3) < 1e-6
    b = [(0.0, 10.0, "surface", ""), (10.0, 20.0, "descent", ""), (30.0, 40.0, "ascent", "")]
    assert [stage(b, t) for t in (0, 9.9, 10, 25, 39, 40)] == ["surface", "surface", "descent", "", "ascent", ""]
    w = worlds([(d, g, 0, n) for d in "abcd" for g, n in ((0, 20.0), (1, 20.0))], 2, 300, 0, 300)
    assert 1.9 < st.median(w) < 2.1, st.median(w)
    print("tests passed")


if __name__ == "__main__":
    test() if sys.argv[1] == "--test" else main(sys.argv[1], sys.argv[2])
