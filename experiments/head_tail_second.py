"""POST HOC, AFTER A SECOND REVIEW (2026-12-26). Not part of the plan.

Written from the plan's text with its own reader, rules and resampler. It
imports none of the other head_tail programs, and leaves their outputs alone.

  1. Why the planted check failed: the plan's plants scored by the planned
     rule, by the post hoc rule and by a perfect one, with the bar recomputed
     (as planned) or held at its observed value, and plants that replace short
     calls instead of adding them.
  2. The other tag's view of every four-click row that has one.
  3. The excess E on other choices of rows.
  4. Recall of the post hoc rule by date, and the bound for one tag-day.
  5. How the count of head matches moves with the rule.
  6. What the labels and rows are.

  python3 -I experiments/head_tail_second.py --s19a S19A.csv --out experiments/head-tail/second.txt
"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from statistics import median

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}  # the plan's
BIG = ("2015-03-02", "sw061b")
SAME, SHARE, CLOCK = 0.0015, 0.005, 1.0  # s: identical calls, one click in two views, one clock


def read(path):
    """Every row with all gaps above zero. 'line' counts the header as line 1."""
    months = {"מרץ": 3, "מאי": 5}
    rows, zero = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            n = int(float(r["nClicks"]))
            try:
                g = tuple(float(r["ICI%d" % i]) for i in range(1, min(n, 41)))
            except ValueError:
                continue
            if n < 2 or len(g) != n - 1 or not all(x > 0 for x in g):
                continue
            d, m, y = r["Date"].split("-")
            at = [float(r["TsTo"])]
            for x in g:
                at.append(at[-1] + x)
            rows.append(dict(line=line, day="%s-%02d-%02d" % (y, int(months.get(m, m)), int(d)), tag=r["Tag"], n=n,
                             g=g, at=at, focal=r["Focal"], role={"1.0": "w", "0.0": "o"}.get(r["Focal"]),
                             lab=r["guy_coda_type"], who=r["Whale"], bout=r["Bout"]))
    return rows


def away(x, c):
    return max(abs(math.log(a / b)) for a, b in zip(x, c))


def shapes(t):
    return (("H", t[:3]), ("L", t[1:]), ("I", (t[0] + t[1], t[2], t[3])),
            ("I", (t[0], t[1] + t[2], t[3])), ("I", (t[0], t[1], t[2] + t[3])))


def planned(g, t, tau):
    hit = [k for k, c in shapes(t) if away(g, c) <= tau]
    return hit[0] if len(hit) == 1 else "-"


def nearest(g, t, cut=0.25, margin=0.10):
    d = sorted((away(g, c), k) for k, c in shapes(t))
    return d[0][1] if d[0][0] <= cut and d[1][0] - d[0][0] >= margin else "-"


def temps(calls):
    by = defaultdict(list)
    for c in calls:
        if c["five"]:
            by[c["day"]].append(c["g"])
    return {d: tuple(median(x) for x in zip(*v)) for d, v in by.items() if len(v) >= 5}


def pct(v, p):
    v = sorted(v)
    k = (len(v) - 1) * p / 100
    i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


def table(calls, rule):
    """Per date: counts of (role, what) with what = five, four, H, L."""
    t, out = temps(calls), defaultdict(Counter)
    for c in calls:
        if c["day"] in t:
            if c["five"]:
                out[c["day"]][c["role"], "five"] += 1
            elif c["n"] == 4:
                out[c["day"]][c["role"], "four"] += 1
                out[c["day"]][c["role"], rule(c, t[c["day"]])] += 1
    return out


def score(tab, days):
    s = Counter()
    for d in days:
        if d in tab:
            s.update(tab[d])
    if not s["o", "five"] or not s["w", "five"]:
        return None
    q = lambda what: s["o", what] / s["o", "five"] - s["w", what] / s["w", "five"]
    return q("H") - q("L"), q("four")


def upper(tab, days, draws, rng):
    v = [score(tab, rng.choices(days, k=len(days))) for _ in range(draws)]
    return pct([x[0] for x in v if x], 97.5)


def poisson_upper(k, p=0.05):
    lo, hi = 0.0, 100.0
    for _ in range(100):
        m = (lo + hi) / 2
        if sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(k + 1)) > p:
            lo = m
        else:
            hi = m
    return lo


def plants(L, calls, days, tau, observed_bar):
    L.append("# 1. The planted check, 200 plants x 200 date draws each. The plan allows 'ruled out' in at most 40.")
    donors = [i for i, c in enumerate(calls) if c["role"] == "o" and c["five"]]
    t0 = temps(calls)
    short = [i for i, c in enumerate(calls) if c["role"] == "o" and c["n"] == 4 and c["day"] in t0]
    same_day = defaultdict(list)
    for i in donors:
        same_day[calls[i]["day"]].append(i)

    def add(k, rng):
        out = list(calls)
        for i in rng.sample(donors, k):
            out[i] = dict(calls[i], g=calls[i]["g"][:3], n=4, five=False, cut=True)
        return out

    def swap(k, rng):
        out = list(calls)
        for i in rng.sample(short, k):
            src = calls[rng.choice(same_day[calls[i]["day"]])]
            out[i] = dict(src, g=src["g"][:3], n=4, five=False, cut=True)
        return out

    by_plan = lambda c, t: planned(c["g"], t, tau)
    by_near = lambda c, t: nearest(c["g"], t)
    perfect = lambda c, t: "H" if c.get("cut") else planned(c["g"], t, tau)
    alone = lambda c, t: "H" if c.get("cut") else "-"
    runs = [("added, planned rule", add, 61, by_plan), ("added, post hoc rule", add, 61, by_near),
            ("added, perfect rule", add, 61, perfect), ("added, perfect rule and no other match", add, 61, alone),
            ("added, perfect rule", add, 83, perfect), ("added, perfect rule", add, 100, perfect),
            ("swapped in, planned rule", swap, 61, by_plan), ("swapped in, post hoc rule", swap, 61, by_near),
            ("swapped in, perfect rule", swap, 61, perfect)]
    L.append("plants, rule                                 K  found  mean Delta  mean E/3  ruled out  same, bar held at %.4f"
             % observed_bar)

    def run(how, k, rule, seed):
        rng, ruled, held, ds, es, got = random.Random(seed), 0, 0, 0.0, 0.0, 0
        for _ in range(200):
            p = how(k, rng)
            t = temps(p)
            got += sum(rule(c, t[c["day"]]) == "H" for c in p if c.get("cut") and c["day"] in t)
            tab = table(p, rule)
            d, e = score(tab, days)
            up = upper(tab, days, 200, rng)
            ruled += up < e / 3
            held += up < observed_bar
            ds, es = ds + d / 200, es + e / 600
        return got / (200 * k), ds, es, ruled, held

    for name, how, k, rule in runs:
        L.append("%-41s %4d  %.3f     %+.4f   %+.4f    %3d/200  %3d/200" % ((name, k) + run(how, k, rule, 20261230)))
    L.append("added, perfect rule, K 61, 'ruled out' with ten other seeds: " +
             ", ".join(str(run(add, 61, perfect, s)[3]) for s in range(10)))


def clock(a, b):
    """(time on a, shift to b) of calls listed alike on both tags, around the commonest shift."""
    v = []
    for x in a:
        if x["n"] >= 4:
            m = [y for y in b if y["n"] == x["n"] and max(abs(p - q) for p, q in zip(x["g"], y["g"])) < SAME]
            if len(m) == 1:
                v.append((x["at"][0], m[0]["at"][0] - x["at"][0]))
    if not v:
        return []
    c = max((sum(abs(p[1] - q[1]) < CLOCK for q in v), p[1]) for p in v)[1]
    v = [p for p in v if abs(p[1] - c) < CLOCK]
    return v if len(v) >= 3 else []


def views(L, rows, t):
    L.append("")
    L.append("# 2. Second views. Clock of a tag pair from calls listed alike on both (4+ clicks, gaps within 1.5 ms);")
    L.append("#    a second view shares three clicks within 5 ms at the median shift of the five nearest such calls.")
    by, tags = defaultdict(list), defaultdict(set)
    for r in rows:
        by[r["day"], r["tag"]].append(r)
        tags[r["day"]].add(r["tag"])
    four = [r for r in rows if r["n"] == 4 and r["role"]]
    alone = sum(len(tags[r["day"]]) == 1 for r in four)
    L.append("four-click rows with a role: %d; on dates with one tag: %d; on dates with more: %d" %
             (len(four), alone, len(four) - alone))
    seen, linked = {}, Counter()
    for day in sorted(tags):
        for a in sorted(tags[day]):
            for b in sorted(tags[day] - {a}):
                ck = clock(by[day, a], by[day, b])
                if a < b:
                    L.append("  %s %s/%s: %d calls on one clock%s" %
                             (day, a, b, len(ck), ", shift %.2f s" % median(s for _, s in ck) if ck else ""))
                if not ck:
                    continue
                for x in by[day, a]:
                    if x["n"] not in (4, 5):
                        continue
                    s = median(v for _, v in sorted(ck, key=lambda p: abs(p[0] - x["at"][0]))[:5])
                    best = None
                    for y in by[day, b]:
                        near = [min(y["at"], key=lambda v: abs(v - u - s)) - u - s for u in x["at"]]
                        if sum(abs(e) < SHARE for e in near) >= 3:
                            best = (y, s, near)
                    if best and a < b:
                        linked[tuple(sorted((x["n"], best[0]["n"])))] += 1
                    if x["n"] == 4 and x["role"]:
                        seen.setdefault(x["line"], (x, []))[1].append((b, best))
    L.append("calls with a 4- or 5-click row on the first tag and a second view, by the two click counts: " +
             ", ".join("%d and %d: %d" % (k + (v,)) for k, v in sorted(linked.items())))
    L.append("four-click rows on a tag pair with a clock: %d; with a second view: %d" %
             (len(seen), sum(any(v for _, v in o) for _, o in seen.values())))
    role = {"1.0": "wearer", "0.0": "other", "": "no role"}
    for line, (x, others) in sorted(seen.items()):
        found = [(b, v) for b, v in others if v]
        if not found:
            L.append("  line %d %s (%s, %s): no second view" % (line, x["tag"], role[x["focal"]], x["lab"]))
        for b, (y, s, near) in found:
            s += median(near)
            extra = [i for i, v in enumerate(y["at"]) if min(abs(v - u - s) for u in x["at"]) > 0.02]
            L.append("  line %d %s (%s, %s; post hoc class %s): line %d %s (%s, %s), %d clicks, clicks agree within %.2f ms" %
                     (line, x["tag"], role[x["focal"]], x["lab"], nearest(x["g"], t[x["day"]]), y["line"], b,
                      role[y["focal"]], y["lab"], y["n"], 1000 * max(abs(e - median(near)) for e in near)))
            for i in extra:
                in_long = [(q["line"], 1000 * abs(v - y["at"][i])) for q in by[y["day"], b] if q is not y
                           for v in q["at"] if abs(v - y["at"][i]) < 0.001]
                in_short = [(q["line"], 1000 * abs(v + s - y["at"][i])) for q in by[x["day"], x["tag"]] if q is not x
                            for v in q["at"] if abs(v + s - y["at"][i]) < 0.001]
                L.append("      not in the four-click view: click %d of %d; the same moment is marked in another row of %s: %s; of %s: %s"
                         % (i + 1, y["n"], b, "; ".join("line %d (%.2f ms)" % q for q in in_long) or "none",
                            x["tag"], "; ".join("line %d (%.2f ms)" % q for q in in_short) or "none"))


def excess(L, rows, calls):
    L.append("")
    L.append("# 3. Four-click rows per 1+1+3 row, and the excess E of other whales over wearers")
    t = temps(calls)
    sets = [("dates with a template (the plan)", lambda c: c["day"] in t), ("all dates", lambda c: True)]
    for name, keep in sets + [(n + ", without sw061b", (lambda k: lambda c: k(c) and (c["day"], c["tag"]) != BIG)(k))
                              for n, k in sets] + \
            [("template dates, without sw061b and 2014-04-16",
              lambda c: c["day"] in t and (c["day"], c["tag"]) != BIG and c["day"] != "2014-04-16")]:
        v = Counter()
        for c in calls:
            if keep(c):
                v[c["role"], "five" if c["five"] else c["n"]] += 1
        L.append("  %-49s other %3d/%4d, wearer %2d/%3d, E %+.4f" %
                 (name, v["o", 4], v["o", "five"], v["w", 4], v["w", "five"],
                  v["o", 4] / v["o", "five"] - v["w", 4] / v["w", "five"]))
    for name, keep in (("all rows", lambda c: True), ("without sw061b", lambda c: (c["day"], c["tag"]) != BIG)):
        v = Counter((c["role"], c["n"]) for c in calls if keep(c))
        o, w = v["o", 4] / v["o", 5], v["w", 4] / v["w", 5]
        L.append("  four per five clicks, any type, %-15s other %d/%d, wearer %d/%d, ratio %.2f" %
                 (name + ":", v["o", 4], v["o", 5], v["w", 4], v["w", 5], o / w))
    late = Counter((c["day"], c["role"], c["day"] in t) for c in calls if c["n"] == 4 and c["day"] not in DEV)
    L.append("  four-click rows after 2015-03-31: " + ", ".join(
        "%s %s %d%s" % (d, {"o": "other", "w": "wearer"}[r], n, "" if k else " (no template)")
        for (d, r, k), n in sorted(late.items())))


def recall(L, calls):
    L.append("")
    L.append("# 4. Post hoc rule on every 1+1+3 row of other whales with its last click cut off, template without that row")
    fives, hit, tot = defaultdict(list), Counter(), Counter()
    for c in calls:
        if c["five"]:
            fives[c["day"]].append(c)
    t = temps(calls)
    for d in sorted(t):
        cols = [sorted(x) for x in zip(*(c["g"] for c in fives[d]))]
        for c in fives[d]:
            if c["role"] != "o":
                continue
            rest = []
            for col, x in zip(cols, c["g"]):
                v = list(col)
                v.remove(x)
                rest.append(median(v))
            tot[d] += 1
            hit[d] += nearest(c["g"][:3], tuple(rest)) == "H"
    for d in sorted(tot):
        L.append("  %s: %d of %d read as H (%.3f)" % (d, hit[d], tot[d], hit[d] / tot[d]))
    pooled = sum(hit.values()) / sum(tot.values())
    L.append("  all: %d of %d (%.3f)" % (sum(hit.values()), sum(tot.values()), pooled))
    d = BIG[0]
    k = sum(nearest(c["g"], t[d]) == "H" for c in calls if c["day"] == d and c["role"] == "o" and c["n"] == 4)
    up, r = poisson_upper(k), hit[d] / tot[d]
    L.append("  %s: %d H seen. 61 cut calls on that day would add %.1f H. One-sided 95%% Poisson bound %.2f / %.3f = %.1f calls of %d (%.1f%%)"
             % (d, k, 61 * r, up, r, up / r, tot[d], 100 * up / r / tot[d]))
    L.append("  the bound takes calls as independent; the %d four-click rows of other whales that day come from %d bouts" %
             (sum(c["role"] == "o" and c["n"] == 4 for c in calls if c["day"] == d),
              len({c["bout"] for c in calls if c["day"] == d and c["role"] == "o" and c["n"] == 4})))


def rules(L, calls):
    L.append("")
    L.append("# 5. Head matches on dates with a template, other whales / wearers, by cutoff (rows) and margin (columns)")
    t = temps(calls)
    four = [c for c in calls if c["n"] == 4 and c["day"] in t]
    margins = (0.0, 0.05, 0.10, 0.15, 0.20)
    L.append("        " + "  ".join("%5.2f" % m for m in margins))
    seen = []
    for cut in (0.15, 0.20, 0.25, 0.30, 0.40, 0.531, 0.60, 0.80):
        v = [Counter(c["role"] for c in four if nearest(c["g"], t[c["day"]], cut, m) == "H") for m in margins]
        seen += v
        L.append("  %.3f " % cut + "  ".join("%2d /%2d" % (x["o"], x["w"]) for x in v))
    L.append("  range: other %d to %d, wearer %d to %d" % (min(x["o"] for x in seen), max(x["o"] for x in seen),
                                                         min(x["w"] for x in seen), max(x["w"] for x in seen)))
    head = lambda g: max(g[:2]) <= 1.35 * min(g[:2]) and min(g[:2]) > 1.3 * g[2]
    five = [c for c in calls if c["five"] and c["day"] in t]
    n5 = Counter(c["role"] for c in five)
    h = Counter(c["role"] for c in four if head(c["g"]))
    ok = Counter(c["role"] for c in five if head(c["g"][:3]))
    L.append("  rule without a template (first two gaps within 1.35 times of each other, both over 1.3 times the third):")
    L.append("    finds %.3f of cut 1+1+3 rows of other whales, %.3f of wearers; four-click rows: other %d (%.2f%% of %d), wearer %d (%.2f%% of %d)"
             % (ok["o"] / n5["o"], ok["w"] / n5["w"], h["o"], 100 * h["o"] / n5["o"], n5["o"],
                h["w"], 100 * h["w"] / n5["w"], n5["w"]))
    L.append("    lines: " + ", ".join("%d %s %s" % (c["line"], c["role"], c["lab"]) for c in four if head(c["g"])))
    L.append("  lines read as H at 0.25 and 0.10: " + ", ".join(
        "%d %s %s" % (c["line"], c["role"], c["lab"]) for c in four if nearest(c["g"], t[c["day"]]) == "H"))


def facts(L, calls):
    L.append("")
    L.append("# 6. Labels and rows")
    r2 = [c for c in calls if c["lab"] == "4R2"]
    L.append("  4R2 rows with a role: %d; longest gap over 1.5 times the shortest: %d" %
             (len(r2), sum(max(c["g"]) > 1.5 * min(c["g"]) for c in r2)))
    big = [c for c in calls if (c["day"], c["tag"]) == BIG and c["role"] == "o" and c["n"] == 4]
    L.append("  sw061b four-click rows of other whales: %d, with caller number 2: %d" %
             (len(big), sum(float(c["who"]) == 2 for c in big)))
    clip = Counter(c["role"] for c in calls if c["n"] == 4 and 2 <= c["line"] <= 219)
    L.append("  four-click rows on lines 2 to 219, the stereo clips of T-748: other %d, wearer %d" % (clip["o"], clip["w"]))
    L.append("  four-click rows with a gap under 0.1 ms: " +
             ", ".join("line %d (%s, %s)" % (c["line"], c["tag"], c["lab"]) for c in calls if c["n"] == 4 and min(c["g"]) < 1e-4))
    five = [c for c in calls if c["five"]]
    link = {i: {i} for i in range(len(five))}
    by = defaultdict(list)
    for i, c in enumerate(five):
        by[c["day"]].append(i)
    twice = set()
    for ids in by.values():
        for a in ids:
            for b in ids:
                if a < b and five[a]["tag"] != five[b]["tag"] and \
                        max(abs(p - q) for p, q in zip(five[a]["g"], five[b]["g"])) <= 0.002:
                    twice |= {a, b}
                    if link[a] is not link[b]:
                        link[a] |= link[b]
                        for k in list(link[b]):
                            link[k] = link[a]
    groups = {id(s): s for s in link.values()}
    both = sum(five[i]["role"] == "w" and any(five[j]["role"] == "o" for j in link[i]) for i in twice)
    L.append("  1+1+3 rows: %d; alike on another tag of the day (2 ms): %d; joined, %d calls; wearer rows also counted as other: %d"
             % (len(five), len(twice), len(groups), both))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if hashlib.sha256(open(a.s19a, "rb").read()).hexdigest() != SHA:
        raise SystemExit("S19A checksum mismatch")
    rows = read(a.s19a)
    calls = [dict(r, five=r["n"] == 5 and r["lab"] == "1+1+3") for r in rows if r["role"] and r["n"] in (4, 5)]
    days = sorted({c["day"] for c in calls})
    t = temps(calls)
    tau = pct([away(c["g"], t[c["day"]]) for c in calls if c["five"] and c["day"] in DEV and c["day"] in t], 95)
    d, e = score(table(calls, lambda c, t_: planned(c["g"], t_, tau)), days)
    L = ["# head_tail_second.py output (POST HOC, after a second review)",
         "tau %.4f, Delta %+.4f, E %+.4f, E/3 %+.4f (as in results.txt)" % (tau, d, e, e / 3), ""]
    plants(L, calls, days, tau, e / 3)
    views(L, rows, t)
    excess(L, rows, calls)
    recall(L, calls)
    rules(L, calls)
    facts(L, calls)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
