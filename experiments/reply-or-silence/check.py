"""Second count for reply or silence. Imports nothing from the scorer or coda-boundary.

check.py TABLE [CASES.csv]
Rebuilds the cases and the cue from the table, compares them with the scorer's private
case file when given, then counts wearer starts after less and more surprising endings.
"""

import csv
import random
import sys
from collections import defaultdict
from decimal import ROUND_HALF_EVEN, Decimal
from math import log

DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091a 097a 100b 103a 115b 133a 134a".split()
WEARER = [{"078a", "085a"}, {"114b", "133a"}, {"091a", "097a"}]
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
           "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
M = 1_000_000


def us(text):
    return int((Decimal(text or "0") * M).to_integral_value(ROUND_HALF_EVEN))


def load(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            role = int(r["Whale"])
            if r["Focal"] == "" and r["Tag"] == "sw133b" and role > 1 and r["IDN"] == "0":
                continue
            gaps = []
            for j in range(1, int(r["nClicks"])):
                g = us(r.get(f"ICI{j}"))
                if g <= 0:
                    break
                gaps.append(g)
            t0 = us(r["TsTo"])
            out.append(dict(line=line, rec=r["REC"], tag=r["REC"][2:6], role=role, t0=t0,
                            t1=t0 + sum(gaps), gaps=gaps, n=int(r["nClicks"])))
    return out


def whole(c):
    return (len(c["gaps"]) == c["n"] - 1 and c["n"] >= 4
            and min(c["gaps"]) >= 15000 and max(c["gaps"]) <= 600000)


def disputed(calls):
    lines, groups = set(), defaultdict(list)
    for c in calls:
        if c["role"] == 1 and c["gaps"]:
            groups[c["tag"][:3], len(c["gaps"])].append(c)
    for g in groups.values():
        for i, a in enumerate(g):
            for b in g[i + 1:]:
                if a["tag"] != b["tag"] and all(abs(x - y) <= 2000
                                                for x, y in zip(a["gaps"], b["gaps"])):
                    lines |= {a["line"], b["line"]}
    return lines


def others(tag):
    """Development dates that may teach about this tag: not it, not its wearer."""
    block = next((w for w in WEARER if tag in w), {tag})
    return [t for t in DEV if t not in block]


def cases(calls):
    bad = disputed(calls)
    recs = defaultdict(list)
    for c in calls:
        if c["tag"] in DEV + LATER:
            recs[c["rec"]].append(c)
    out = []
    for seq in recs.values():
        final = max(c["t0"] for c in seq)
        mine = [c for c in seq if c["role"] == 1]
        for a in seq:
            if a["role"] == 1 or not whole(a):
                continue
            if any(c is not a and abs(c["t0"] - a["t0"]) <= 2000 for c in seq):
                continue
            if any(c["t0"] <= a["t1"] and c["t1"] >= a["t0"] for c in mine):
                continue
            before = [c for c in mine if 0 < a["t0"] - c["t0"] <= 60 * M]
            if not before or a["t1"] + 5 * M > final:
                continue
            if a["tag"] in RELEASE and a["t1"] + 5 * M >= (RELEASE[a["tag"]] - 30) * M:
                continue
            after = [c for c in mine if 0 < c["t0"] - a["t1"] <= 5 * M]
            if any(c["line"] in bad for c in before + after):
                continue
            out.append(dict(a=a, tag=a["tag"], y=int(bool(after))))
    return out


def departure(a, pool):
    x, y = log(a["gaps"][0]), log(a["gaps"][1])
    ranked = sorted((round((log(p["gaps"][0]) - x) ** 2 + (log(p["gaps"][1]) - y) ** 2, 12),
                     p["line"], log(sum(p["gaps"]) / M)) for p in pool)[:32]
    return log(sum(a["gaps"]) / M) - sum(r[2] for r in ranked) / len(ranked)


def halves(part):
    """Wearer starts after the less and the more surprising half of each date."""
    lo = hi = lo_y = hi_y = 0
    for tag in {c["tag"] for c in part}:
        block = sorted(c["cue"] for c in part if c["tag"] == tag)
        k = len(block)
        mid = block[k // 2] if k % 2 else (block[k // 2 - 1] + block[k // 2]) / 2
        for c in part:
            if c["tag"] == tag:
                if c["cue"] <= mid:
                    lo, lo_y = lo + 1, lo_y + c["y"]
                else:
                    hi, hi_y = hi + 1, hi_y + c["y"]
    return lo_y, lo, hi_y, hi


def contrast(part):
    """Mean over dates of the correlation-free slope: mean cue of starts minus of silences."""
    diffs = []
    for tag in sorted({c["tag"] for c in part}):
        one = [c["cue"] for c in part if c["tag"] == tag and c["y"]]
        zero = [c["cue"] for c in part if c["tag"] == tag and not c["y"]]
        if len(one) >= 3 and len(zero) >= 3:
            diffs.append(sum(one) / len(one) - sum(zero) / len(zero))
    return (sum(diffs) / len(diffs) if diffs else 0.0), len(diffs)


def permute(part, tries=9999, seed=20261225):
    rng = random.Random(seed)
    real = contrast(part)[0]
    by = defaultdict(list)
    for c in part:
        by[c["tag"]].append(c)
    hits = 0
    for _ in range(tries):
        fake = []
        for block in by.values():
            ys = [c["y"] for c in block]
            rng.shuffle(ys)
            fake += [dict(c, y=v) for c, v in zip(block, ys)]
        hits += abs(contrast(fake)[0]) >= abs(real) - 1e-12
    return (hits + 1) / (tries + 1)


def main():
    calls = load(sys.argv[1])
    pool = [c for c in calls if c["role"] > 1 and whole(c) and c["tag"] in DEV + LATER]
    rows = cases(calls)
    for c in rows:
        dates = others(c["tag"])
        c["signed"] = departure(c["a"], [p for p in pool if p["tag"] in dates])
        c["cue"] = abs(c["signed"])
    print("cases", len(rows), "development", sum(c["tag"] in DEV for c in rows),
          "later", sum(c["tag"] in LATER for c in rows))
    if len(sys.argv) > 2:
        with open(sys.argv[2], newline="") as stream:
            theirs = {int(r["line"]): r for r in csv.DictReader(stream)}
        assert set(theirs) == {c["a"]["line"] for c in rows}, "different cases"
        worst = 0.0
        for c in rows:
            t = theirs[c["a"]["line"]]
            assert int(t["y"]) == c["y"] and t["tag"] == c["tag"], c["a"]["line"]
            worst = max(worst, abs(float(t["signed"]) - c["signed"]),
                        abs(float(t["surprise"]) - c["cue"]))
        print(f"all {len(rows)} cases, outcomes and cues agree with the scorer "
              f"(largest cue difference {worst:.1e})")
    for title, tags in (("development", DEV), ("later", LATER)):
        part = [c for c in rows if c["tag"] in tags]
        print(f"\n{title}: {len(part)} cases, wearer started after {sum(c['y'] for c in part)}")
        print("date n started:", " · ".join(
            f"{t} {sum(c['tag'] == t for c in part)} {sum(c['y'] for c in part if c['tag'] == t)}"
            for t in tags))
        lo_y, lo, hi_y, hi = halves(part)
        print(f"wearer started after {lo_y}/{lo} less surprising and {hi_y}/{hi} more "
              f"surprising endings")
        diff, dates = contrast(part)
        print(f"mean surprise before a start minus before none: {diff:+.4f} on {dates} dates, "
              f"two-sided permutation p {permute(part):.3f}")
        s_diff = contrast([dict(c, cue=c["signed"]) for c in part])
        print(f"same for the signed departure: {s_diff[0]:+.4f} on {s_diff[1]} dates, "
              f"p {permute([dict(c, cue=c['signed']) for c in part]):.3f}")


if __name__ == "__main__":
    main()
