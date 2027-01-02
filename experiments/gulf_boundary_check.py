"""Independent recount of the frozen Gulf edge-card test."""
import argparse
import csv
import random
from collections import Counter, defaultdict


def inputs(cards, hours):
    owner = {}
    with open(hours, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            owner[r["hour"]] = r["encounter"]
    data, seen = [], set()
    with open(cards, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["what"] not in ("loud", "both"):
                continue
            key = (r["hour"], r["start"], r["clicks"])
            if key in seen or r["hour"] not in owner:
                raise ValueError("duplicate/unmatched card " + repr(key))
            seen.add(key)
            t, vote = float(r["start"]), int(r["yes"])
            if not 0 <= t < 3600 or vote not in (0, 1, 2):
                raise ValueError("invalid card " + repr(key))
            if t < 50:
                continue
            side = "early" if t < 120 else "late" if t >= 3480 else "middle"
            data.append((r["hour"], owner[r["hour"]], side, vote == 2))
    return data, sorted(set(owner.values()))


def summarize(rows):
    by = defaultdict(lambda: {"e": [], "i": [], "a": [], "z": []})
    for h, g, side, y in rows:
        if side == "middle":
            by[h]["i"].append(y)
        else:
            by[h]["e"].append(y)
            by[h]["a" if side == "early" else "z"].append(y)
    paired = [h for h, d in by.items() if d["e"] and d["i"]]
    delta = [sum(by[h]["e"])/len(by[h]["e"]) - sum(by[h]["i"])/len(by[h]["i"]) for h in paired]
    return by, paired, delta


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cards", required=True)
    p.add_argument("--hours", required=True)
    a = p.parse_args()
    rows, allgroups = inputs(a.cards, a.hours)
    by, paired, ds = summarize(rows)
    edge = [r for r in rows if r[2] != "middle"]
    interior = [r for r in rows if r[2] == "middle"]
    groups = {g: [r for r in rows if r[1] == g] for g in allgroups}
    print(f"eligible cards={len(rows)}; edge={len(edge)}; interior={len(interior)}; excluded first50 and other={496-len(rows)}")
    print(f"edge confirmations={sum(r[3] for r in edge)}/{len(edge)}; interior confirmations={sum(r[3] for r in interior)}/{len(interior)}")
    print(f"eligible hours={len(paired)}; encounters represented={sum(bool(groups[g]) for g in allgroups)}; encounters with paired hours={len({next(r[1] for r in rows if r[0]==h) for h in paired})}")
    for h in sorted(paired):
        d = by[h]
        print(f"hour {h}: edge {sum(d['e'])}/{len(d['e'])}; interior {sum(d['i'])}/{len(d['i'])}")
    for g in allgroups:
        d = groups[g]
        e = [r for r in d if r[2] != "middle"]
        i = [r for r in d if r[2] == "middle"]
        print(f"encounter {g}: edge {sum(r[3] for r in e)}/{len(e)}; interior {sum(r[3] for r in i)}/{len(i)}")
    rng = random.Random(20261223)
    boot = []
    owner = {hour: group for hour, group, _, _ in rows}
    deltas_by_group = defaultdict(list)
    for hour, delta in zip(paired, ds):
        deltas_by_group[owner[hour]].append(delta)
    totals = {group: (sum(values), len(values)) for group, values in deltas_by_group.items()}
    for _ in range(10000):
        draws = Counter(rng.choice(allgroups) for _ in allgroups)
        weighted = [(draws[group] * total, draws[group] * count)
                    for group, (total, count) in totals.items()]
        n = sum(count for _, count in weighted)
        if n:
            boot.append(sum(total for total, _ in weighted) / n)
    boot.sort()
    point = sum(ds)/len(ds) if ds else float("nan")
    lo, hi = boot[int(.025*len(boot))], boot[int(.975*len(boot))]
    print(f"equal-hour edge-minus-interior={point:.6f}; encounter-bootstrap 95%={lo:.6f} to {hi:.6f}; draws={len(boot)}")
    for name, key in (("start-edge", "a"), ("end-edge", "z")):
        vals = [sum(by[h][key])/len(by[h][key])-sum(by[h]["i"])/len(by[h]["i"]) for h in paired if by[h][key]]
        print(f"{name} descriptive mean difference={sum(vals)/len(vals):.6f} across {len(vals)} hours" if vals else f"{name} descriptive unavailable")
    result = "UNDER-SUPPORTED" if len(edge)<20 or len(paired)<10 or sum(bool(groups[g]) for g in allgroups)<5 else "EDGE DEFICIT" if hi<0 else "OPPOSITE DIRECTION" if lo>0 else "INCONCLUSIVE"
    print("verdict=" + result)


if __name__ == "__main__":
    main()
