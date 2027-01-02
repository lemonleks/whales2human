"""Score judge confirmation by hourly file-edge position in selected Gulf S6 cards."""
import argparse
import csv
import random
from collections import defaultdict


def read_rows(cards_path, hours_path):
    with open(hours_path, newline="", encoding="utf-8-sig") as f:
        encounter = {r["hour"]: r["encounter"] for r in csv.DictReader(f)}
    with open(cards_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    keys = set()
    eligible = []
    for r in rows:
        if r["what"] not in {"loud", "both"}:
            continue
        key = (r["hour"], r["start"], r["clicks"])
        if key in keys or r["hour"] not in encounter:
            raise ValueError(f"duplicate/unmatched loud card: {key}")
        keys.add(key)
        t, yes = float(r["start"]), int(r["yes"])
        if yes not in {0, 1, 2} or not 0 <= t < 3600:
            raise ValueError(f"invalid card: {key}")
        if t < 50:
            continue
        band = "edge" if t < 120 or t >= 3480 else "interior"
        side = "start" if t < 120 else "end" if t >= 3480 else "interior"
        eligible.append((r["hour"], encounter[r["hour"]], band, side, int(yes == 2)))
    return eligible, sorted(set(encounter.values()))


def rates(rows):
    n = len(rows)
    return (sum(r[4] for r in rows) / n if n else float("nan"), n, sum(r[4] for r in rows))


def estimate(rows):
    by = defaultdict(lambda: {"edge": [], "interior": [], "start": [], "end": []})
    for h, enc, band, side, y in rows:
        by[h][band].append(y)
        if side in ("start", "end"):
            by[h][side].append(y)
    diffs, starts, ends = [], [], []
    for h, d in by.items():
        if d["edge"] and d["interior"]:
            diffs.append(sum(d["edge"]) / len(d["edge"]) - sum(d["interior"]) / len(d["interior"]))
            if d["start"]:
                starts.append(sum(d["start"]) / len(d["start"]) - sum(d["interior"]) / len(d["interior"]))
            if d["end"]:
                ends.append(sum(d["end"]) / len(d["end"]) - sum(d["interior"]) / len(d["interior"]))
    return by, diffs, starts, ends


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cards", required=True)
    p.add_argument("--hours", required=True)
    a = p.parse_args()
    rows, all_encounters = read_rows(a.cards, a.hours)
    by, diffs, starts, ends = estimate(rows)
    encs = defaultdict(list)
    for row in rows:
        encs[row[1]].append(row)
    e = [r for r in rows if r[2] == "edge"]
    i = [r for r in rows if r[2] == "interior"]
    print(f"eligible cards={len(rows)}; edge={len(e)}; interior={len(i)}; excluded first50 and other={496-len(rows)}")
    print(f"edge confirmations={sum(r[4] for r in e)}/{len(e)}; interior confirmations={sum(r[4] for r in i)}/{len(i)}")
    print(f"eligible hours={len(diffs)}; encounters represented={len(encs)}; encounters with paired hours={len({enc for h,enc,*_ in rows if h in by and by[h]['edge'] and by[h]['interior']})}")
    for h in sorted(by):
        d = by[h]
        if d["edge"] and d["interior"]:
            print(f"hour {h}: edge {sum(d['edge'])}/{len(d['edge'])}; interior {sum(d['interior'])}/{len(d['interior'])}")
    for enc in sorted(encs):
        rr = encs[enc]
        print(f"encounter {enc}: edge {sum(r[4] for r in rr if r[2]=='edge')}/{sum(r[2]=='edge' for r in rr)}; interior {sum(r[4] for r in rr if r[2]=='interior')}/{sum(r[2]=='interior' for r in rr)}")
    point = sum(diffs) / len(diffs) if diffs else float("nan")
    rng = random.Random(20261223)
    groups = all_encounters
    draws = []
    # Keep one set of paired-hour differences for every encounter draw.
    byenc = {group: estimate(encs.get(group, ()))[1] for group in groups}
    for _ in range(10000):
        sampled = [rng.choice(groups) for _ in groups]
        ds = [difference for group in sampled for difference in byenc[group]]
        if ds:
            draws.append(sum(ds) / len(ds))
    draws.sort()
    lo, hi = draws[int(.025 * len(draws))], draws[int(.975 * len(draws))]
    print(f"equal-hour edge-minus-interior={point:.6f}; encounter-bootstrap 95%={lo:.6f} to {hi:.6f}; draws={len(draws)}")
    for name, vals in (("start-edge", starts), ("end-edge", ends)):
        print(f"{name} descriptive mean difference={sum(vals)/len(vals):.6f} across {len(vals)} hours" if vals else f"{name} descriptive unavailable")
    if len(e) < 20 or len(diffs) < 10 or len(encs) < 5:
        verdict = "UNDER-SUPPORTED"
    elif hi < 0:
        verdict = "EDGE DEFICIT"
    elif lo > 0:
        verdict = "OPPOSITE DIRECTION"
    else:
        verdict = "INCONCLUSIVE"
    print("verdict=" + verdict)


if __name__ == "__main__":
    main()
