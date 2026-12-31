"""Measure how much of #5255's completion interval admits an already observed onset."""
import sys
from collections import defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from events import CASES, DATES, H, load, metrics, parent, pct, subsets, write


def loc(ids):
    return " ".join(map(str, sorted(ids)))


def known(choices):
    return "".join("WC"[x] for x in choices)


def arm_weights(panel):
    n = sum(e.arm == "C" for e in panel)
    return {e: F(1, n) if e.arm == "C" else F(-1, len(panel) - n) for e in panel}


def limits(event, weight, result):
    vals = [weight * (value - event.p) for value in result[0]]
    return min(vals), max(vals)


def deletion(panel, out):
    weights = arm_weights(panel)
    low, high = F(0), F(0)
    effects = defaultdict(lambda: [F(0), F(0)])
    for e in panel:
        a, b = limits(e, weights[e], e.outcome("local"))
        low += a
        high += b
        if e.blocked["joiner"]:
            key = e.join.line, next(iter(e.blocked["joiner"]))
            c, d = limits(e, weights[e], e.outcome("joiner"))
            effects[key][0] += c - a
            effects[key][1] += d - b
    edges = sorted(effects)
    def names(group):
        return " ".join(f"{i}/{j}" for i, j in group)
    summary = []
    for k in range(len(edges) + 1):
        possible = [(low + sum(effects[x][0] for x in subset),
                     high + sum(effects[x][1] for x in subset), subset)
                    for subset in combinations(edges, k)]
        by_high = sorted(possible, key=lambda x: (x[1], x[2]))
        summary.append(dict(n_links=k, assignments=len(possible), stable=sum(h < 0 for _, h, _ in possible),
                            min_low=pct(min(v[0] for v in possible)), max_low=pct(max(v[0] for v in possible)),
                            min_high=pct(by_high[0][1]), max_high=pct(by_high[-1][1]),
                            min_witness=names(by_high[0][2]), max_witness=names(by_high[-1][2])))
    out["subsets"] = summary
    out["leverage"] = [dict(reference=i, alternate=j, low_change=pct(a), high_change=pct(b),
                            high_if_ignored=pct(high + sum(v[1] for v in effects.values()) - b))
                       for (i, j), (a, b) in sorted(effects.items())]
    print("subset search", len(edges), sum(r["assignments"] for r in summary), "negative upper",
          sum(r["stable"] for r in summary))


def shifts(panel, mode, out):
    weights = arm_weights(panel)
    targets = defaultdict(list)
    for e in panel:
        targets[e.pair].append(e)
    lo, hi, free_lo, free_hi = F(0), F(0), F(0), F(0)
    states = 1
    for pair, events in sorted(targets.items()):
        cuts = sorted({-H, H}.union(*(e.breaks() for e in events)))
        states *= len(cuts)
        cols = defaultdict(list)
        aggregate = []
        for j, delta in enumerate(cuts):
            daily = []
            for e in events:
                outcome = e.outcome(mode, D(0), delta)
                a, b = limits(e, weights[e], outcome)
                daily.append((a, b))
                cols[e].append((a, b))
            vl, vh = (sum(x) for x in zip(*daily))
            aggregate.append((vl, vh))
            out["segments"].append(dict(mode=mode, recorders="/".join(pair), cases=len(events),
                                        left_ms=f"{delta*1000:.7f}", right_ms=f"{cuts[min(j+1,len(cuts)-1)]*1000:.7f}",
                                        right_closed=int(j == len(cuts) - 1), low_part=pct(vl), high_part=pct(vh)))
        lo += min(x[0] for x in aggregate)
        hi += max(x[1] for x in aggregate)
        free_lo += sum(min(x[0] for x in v) for v in cols.values())
        free_hi += sum(max(x[1] for x in v) for v in cols.values())
    out["shifts"].append(dict(mode=mode, groups=len(targets), products=states, one_per_case_low=pct(free_lo),
                              one_per_case_high=pct(free_hi), one_per_tag_pair_low=pct(lo), one_per_tag_pair_high=pct(hi)))
    print("one shift per case", mode, pct(free_lo), pct(free_hi), "shared", pct(lo), pct(hi))


def main(folder, dest):
    panel = load(folder)
    out = defaultdict(list)
    outcomes = {(mode, h): {e: e.outcome(mode, h) for e in panel} for mode in CASES for h in (D(0), H)}
    marks, _ = parent.read_marks(parent.inputs(folder)[0])
    shared = parent.read_shared(parent.inputs(folder)[2])
    for e in panel:
        row = dict(day=DATES[e.day], opener=e.home.line, matched_opener=e.alt.line,
                   ref_join=e.join.line, ref_next=e.follow.line, arm=e.arm, ref_class="WC"[e.y],
                   mutual=int(e.mutual), attachment=int(e.attached))
        for mode in CASES:
            result = outcomes[mode, H][e]
            row[mode] = known(result[0])
            row[mode + "_missing"] = int(result[2])
            row[mode + "_starts"] = loc(result[1])
            row[mode + "_nominal"] = known(outcomes[mode, D(0)][e][0])
        out["endpoints"].append(row)
        for k in sorted(e.blocked["prefix"]):
            a, b = marks[e.links[k]], marks[k]
            out["links"].append(dict(opener=e.home.line, day=e.day, first=a.line, second=b.line,
                                     arm=e.arm, joiner=int(k in e.blocked["joiner"]),
                                     eligible_original=int(k in outcomes["local", H][e][1]),
                                     complementary=int({a.focal, b.focal} == {0, 1}),
                                     shared=int(bool({a.line, b.line} & shared)),
                                     train=int(len(a.gaps) == len(b.gaps) and min((*a.gaps, *b.gaps)) > D(".001")
                                               and all(abs(x-y) <= D(".002") for x, y in zip(a.gaps, b.gaps))),
                                     strict=int(k in e.blocked["strict"]), before=row["local"], after=row["joiner"]))
    for (mode, h), result in outcomes.items():
        for scope, events in subsets(panel):
            test = metrics(events, result)
            out["contrasts"].append(dict(mode=mode, guard=int(h * 1000), panel=scope, **test))
            if scope == "all" and h:
                print(mode, test["C_known"], test["W_known"], test["C_flips"] + test["W_flips"],
                      "bounds", test["low"], test["high"], "pass", test["passes"])
    deletion(panel, out)
    for mode in ("local", "joiner", "strict", "prefix"):
        shifts(panel, mode, out)
    for key in sorted(out):
        write(dest / f"{key}.csv", out[key])
    print("Rows", " ".join(f"{key}={len(out[key])}" for key in sorted(out)))


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
