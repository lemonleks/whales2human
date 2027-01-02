"""Independent Decimal recount of the T-338 boundary comparison."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from itertools import combinations
from pathlib import Path

NANO = Decimal("0.000000001")
MILLI = Decimal("0.001")
SEC = Decimal(1)
TAGS = {"106a": 30655, "114b": 23390, "119b": 31620,
        "061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485}
DAYS = {x[:3] for x in TAGS}
WANT = {
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s19": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "hist": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}


def rounded_ns(x):
    return int((Decimal(x) * Decimal(10**9)).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))


def load(path, source):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for rid, r in enumerate(csv.DictReader(f), 2):
            if source == "s01":
                rec, tag, focal = r["REC"], r["REC"][2:6], r["Whale"] == "1"
                n = int(r["nClicks"])
            else:
                rec, tag, focal = r["REC"], r["Tag"][2:], float(r["Focal"] or 0) == 1
                n = int(float(r["nClicks"]))
            if tag[:3] not in DAYS:
                continue
            t = [rounded_ns(r["TsTo"])]
            for k in range(1, n):
                if not r.get(f"ICI{k}"):
                    break
                g = rounded_ns(r[f"ICI{k}"])
                if g <= 0:
                    break
                t.append(t[-1]+g)
            gaps = tuple(b-a for a, b in zip(t, t[1:]))
            rows.append({"id": rid, "tag": tag, "rec": rec, "focal": focal,
                         "t": tuple(t), "g": gaps, "blocked": False})
    return rows


def same(x, y, tol):
    return len(x) == len(y) and all(abs(a-b) <= tol for a, b in zip(x, y))


def split(g):
    return len(g) >= 4 and min(g[:2]) > max(g[2:4]) and 5*sum(g[:2]) >= 7*sum(g[2:4])


def regular(g):
    return len(g) >= 4 and 360_000_000 <= sum(g[:4]) <= 600_000_000 and 2*max(g[:4]) <= 3*min(g[:4])


def kind(g):
    if len(g) < 4 or min(g[:4]) < 15_000_000 or sum(g[:4]) > 2_000_000_000:
        return "invalid"
    return "split" if split(g) else "regular" if regular(g) else "other"


def close_match(a, b, tol):
    return len(a) == len(b) and all(abs(x-y) <= tol for x, y in zip(a, b))


def prepare(a, b):
    bytag = defaultdict(list)
    for x in b:
        bytag[x["tag"]].append(x)
    for x in a:
        matches = [y for y in bytag[x["tag"]]
                   if y["focal"] == x["focal"] and abs(y["t"][0]-x["t"][0]) <= 1_000_000
                   and same(x["g"][:4], y["g"][:4], 1_000_000)]
        x["blocked"] = len(matches) != 1
    for group in (a, b):
        buckets = defaultdict(list)
        for x in group:
            if x["focal"] and len(x["t"]) >= 5:
                buckets[(x["tag"][:3], len(x["t"]))].append(x)
        bad = set()
        for cells in buckets.values():
            for x, y in combinations(cells, 2):
                if x["tag"] != y["tag"] and same(x["g"], y["g"], 2_000_000):
                    bad |= {id(x), id(y)}
        for x in group:
            x["blocked"] |= id(x) in bad


def forecast_trials(rows):
    streams = defaultdict(list)
    for x in rows:
        if x["tag"] not in TAGS:
            continue
        streams[(x["tag"][:3], x["rec"])].append(x)
    accepted = []
    for (day, rec), seq in sorted(streams.items()):
        seq.sort(key=lambda x: (x["t"][0], x["id"]))
        marks = [(z, x["id"]) for x in seq for z in x["t"]]
        p = a = None
        for b in seq:
            if not b["focal"]:
                a = b
                continue
            if p is not None and b["t"][0]-p["t"][0] <= 16_000_000_000 and p["t"][-1] < b["t"][0] and a is not None and b["t"][0]-a["t"][0] <= 8_000_000_000 and len(a["t"]) >= 5 and p["t"][0] < a["t"][4] <= b["t"][0]-100_000_000:
                history = "split" if kind(a["g"]) == kind(p["g"]) == "split" else "regular" if regular(a["g"]) and regular(p["g"]) else None
                valid = (history == "split" and kind(b["g"]) != "invalid" and
                         b["t"][4] < (TAGS[b["tag"]]-30)*1_000_000_000 and
                         not any(q["blocked"] for q in (p, a, b)) and
                         not any(abs(z-w) <= 2_000_000 and rid != q["id"]
                                 for q in (p, a, b) for z in q["t"][:5]
                                 for w, rid in marks) and
                         not same(a["g"][:4], p["g"][:4], 2_000_000) and
                         not same(a["g"][:4], b["g"][:4], 2_000_000))
                if valid:
                    accepted.append((day, rec, p, a, b))
            p = b
    kept, used = [], set()
    for t in accepted:
        ids = {(t[1], c["id"]) for c in t[2:]}
        if not ids & used:
            kept.append(t)
            used.update(ids)
    return kept


def five_marks_map(source, target):
    index = defaultdict(list)
    by_key = {}
    for c in target:
        by_key[(c["tag"], c["rec"], c["focal"], c["id"])] = c
        for mark in c["t"]:
            index[(c["tag"], c["rec"], c["focal"])].append((mark, c["id"] ))
    mapped = split = fused = missing = 0
    result = {}
    for c in source:
        if len(c["t"]) < 5:
            continue
        owners, marks, valid = [], [], True
        for mark in c["t"][:5]:
            options = [(t, rid) for t, rid in index[(c["tag"], c["rec"], c["focal"])]
                       if abs(mark-t) <= 1_000_000]
            if len(options) != 1:
                valid = False
                break
            marks.append(options[0][0])
            owners.append(options[0][1])
        if not valid or len(owners) != 5 or any(a >= b for a, b in zip(marks, marks[1:])):
            missing += 1
            continue
        mapped += 1
        if len(set(owners)) > 1:
            split += 1
            result[(c["tag"], c["rec"], c["focal"], c["id"])] = ("split", *owners)
        elif abs(by_key[(c["tag"], c["rec"], c["focal"], owners[0])]["t"][0]-marks[0]) > 1_000_000:
            fused += 1
            result[(c["tag"], c["rec"], c["focal"], c["id"])] = ("fused", owners[0])
        else:
            result[(c["tag"], c["rec"], c["focal"], c["id"])] = (owners[0],)
    return result, (mapped, split, fused, missing)


def compare_by_start(first, second, trials_a, trials_b):
    by_tag = defaultdict(list)
    for row in second:
        if len(row["g"]) >= 4:
            by_tag[row["tag"], row["focal"]].append(row)
    edges = [(left["id"], right["id"]) for left in first if len(left["g"]) >= 4
             for right in by_tag[left["tag"], left["focal"]]
             if abs(left["t"][0] - right["t"][0]) <= 1_000_000
             and same(left["g"][:4], right["g"][:4], 1_000_000)]
    left_degree = Counter(x for x, _ in edges)
    right_degree = Counter(y for _, y in edges)
    match = {x: y for x, y in edges if left_degree[x] == right_degree[y] == 1}
    destinations = defaultdict(list)
    for trial in trials_b:
        destinations[tuple(c["id"] for c in trial[2:])].append(trial)
    paired = []
    for trial in trials_a:
        right = destinations.get(tuple(match.get(c["id"]) for c in trial[2:]), [])
        if len(right) == 1:
            paired.append((trial, right[0]))
    return paired


def score(trials, center):
    groups = defaultdict(list)
    for day, rec, p, a, b in trials:
        def vec(c):
            g = c["g"][:4]
            total = sum(g)
            return tuple(100*sum(g[:k])/total for k in (1, 2, 3))
        pp, aa, bb = vec(p), vec(a), vec(b)
        preds = (pp, tuple((x+y)/2 for x, y in zip(pp, center)),
                 tuple((x+y)/2 for x, y in zip(pp, aa)))
        groups[day].append(tuple(sum((x-y)**2 for x, y in zip(q, bb))/3 for q in preds))
    out = [sum(sum(q[i] for q in cases)/len(cases) for cases in groups.values())/len(groups)
            for i in range(3)]
    return out, groups


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    args = ap.parse_args()
    files = {"s01": args.root/"S01"/"sperm-whale-dialogues.csv",
             "s19": args.root/"dswp-2014-2016-retagged-maor-2025.csv",
             "hist": args.root/"S01"/"DominicaCodas.csv"}
    for label, path in files.items():
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != WANT[label]:
            raise SystemExit(f"{label} hash mismatch {got}")
    a_all, b_all = load(files["s01"], "s01"), load(files["s19"], "s19")
    legacy_b = [dict(row, t=row["t"][:5], g=row["g"][:4]) for row in b_all]
    prepare([], legacy_b)
    a, b = a_all, b_all
    prepare(a, b)
    a = [x for x in a_all if x["tag"] in TAGS]
    b = [x for x in b_all if x["tag"] in TAGS]
    t1, t2 = forecast_trials(a), forecast_trials(b)
    m1, s1 = five_marks_map(a, b)
    m2, s2 = five_marks_map(b, a)
    def key(t, mapping, source_s01):
        res = []
        for c in t[2:]:
            k = (c["tag"], c["rec"], c["focal"], c["id"])
            if k not in mapping or len(set(mapping[k])) != 1:
                return None
            res.append(c["id"] if source_s01 else mapping[k][0])
        return t[0], t[1], tuple(res)
    idx = defaultdict(list)
    for t in t2:
        k = key(t, m2, False)
        if k is not None:
            idx[k].append(t)
    pairs = [(x, idx[k][0]) for x in t1 if (k := key(x, m1, True)) is not None and len(idx.get(k, [])) == 1]
    # Recreate the frozen local center from exact-five historical split rows.
    historical = defaultdict(list)
    with files["hist"].open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if int(r["Date"][-4:]) not in range(2005, 2013) or r["nClicks"] != "5":
                continue
            g = tuple(rounded_ns(r[f"ICI{i}"]) for i in range(1, 5))
            if kind(g) != "split":
                continue
            total = sum(g)
            historical[r["Date"]].append(tuple(100*sum(g[:k])/total for k in (1, 2, 3)))
    center = tuple(sum(sum(x[i] for x in day)/len(day) for day in historical.values())/len(historical)
                   for i in range(3))
    paired_a, paired_b = [x for x, y in pairs], [y for x, y in pairs]
    print("independent-event-map S01->S19A mapped/split/fused/missing", *s1)
    print("independent-event-map S19A->S01 mapped/split/fused/missing", *s2)
    print("independent-selected S01/S19A/paired", len(t1), len(t2), len(pairs))
    print("independent-score center", *(f"{x:.6f}" for x in center))
    for label, trials in (("S01", paired_a), ("S19A", paired_b)):
        values, dates = score(trials, center)
        print("independent-paired-score", label, *(f"{x:.6f}" for x in values),
              "days", len(dates))
    legacy_trials = forecast_trials(legacy_b)
    legacy_pairs = compare_by_start(a, b, t1, legacy_trials)
    full_pairs = compare_by_start(a, b, t1, t2)
    for label, sample in (("historical-prefix", legacy_pairs), ("full-marks", full_pairs)):
        for side, trials in zip(("S01", "S19A"), zip(*sample)):
            values, _ = score(trials, center)
            print("independent-onset-gap", label, side, len(trials), *(f"{x:.6f}" for x in values))
    fused = {row for (_, _, _, row), value in m1.items() if value[0] == "fused"}
    owners = {value[1] for value in m1.values() if value[0] == "fused"}
    scored_a = {c["id"] for trial in t1 for c in trial[2:]}
    scored_b = {c["id"] for trial in t2 for c in trial[2:]}
    print("independent-fused-S01-rows/S19A-owners-scored", len(fused & scored_a), len(owners & scored_b))
    if (len(t1), len(t2), len(pairs), len(legacy_trials), len(legacy_pairs), len(full_pairs)) != (97, 98, 65, 99, 96, 97):
        raise SystemExit("independent recount did not match corrected trial counts")
    if s1 != (1394, 0, 13, 766) or s2 != (1382, 0, 0, 758) or fused & scored_a or owners & scored_b:
        raise SystemExit("independent recount did not match corrected boundary counts")



if __name__ == "__main__":
    main()
