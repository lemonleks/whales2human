"""Independent Fraction-based reconstruction of both linkage panels."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
from pathlib import Path

B = 10**9
PAIRS = (("sw119a", "sw119b", "14"), ("sw078a", "sw078c", "15"),
         ("sw090a", "sw090b", "15"), ("sw091a", "sw091b", "15"))
PIN = ("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")


def units(text, scale=1):
    try:
        f = Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None
    if scale != 1 or f.denominator == 1:
        return round(f * scale)


def load(path):
    tags = {x for u, v, _ in PAIRS for x in (u, v)}
    rows = {}
    active = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        head, *body = csv.reader(f)
    field = head.index
    for key, cells in enumerate(body, 2):
        tag = cells[field("Tag")]
        if tag not in tags:
            continue
        start = units(cells[field("TsTo")], B)
        if start is None:
            raise ValueError(f"invalid onset at line {key}")
        n = units(cells[field("nClicks")])
        gaps = []
        for i in range(1, min(n or 0, 41)):
            value = units(cells[field(f"ICI{i}")], B)
            if value is None or value <= 0:
                break
            gaps.append(value)
        marks = list(accumulate([start, *gaps]))
        rows[key] = (start, marks[-1], n, gaps, marks,
                     (cells[field("REC")].strip(), units(cells[field("Bout")])),
                     units(cells[field("Whale")]))
        active[tag].append(key)
    for tag in active:
        active[tag].sort(key=lambda i: (rows[i][0], i))
    return rows, active


def run(rows, left, right, lag, eps, bounds):
    t = {i: rows[i][0] for i in left + right}
    e = {i: rows[i][1] for i in t}
    n = {i: rows[i][2] for i in t}
    scope = {i: rows[i][5] for i in t}
    role = {i: rows[i][6] for i in t}
    valid = {i for i in t if n[i] in range(4, 42) and len(rows[i][4]) == n[i]}
    twins = {}
    collisions = {}
    for ids in (left, right):
        marks = defaultdict(list)
        for i in ids:
            for time in rows[i][4]:
                marks[time // 2_000_000].append((time, i))
        occurrences = Counter(t[i] for i in ids)
        for i in ids:
            twins[i] = occurrences[t[i]] > 1
            bad = []
            for time in rows[i][4]:
                for bucket in range(time // 2_000_000 - 1, time // 2_000_000 + 2):
                    bad.extend(x for x, j in marks[bucket] if j != i and abs(x - time) <= 2_000_000)
            collisions[i] = min(bad, default=float("inf"))

    def clean(i, until):
        return not twins[i] and collisions[i] > until

    acoustic = {(i, j) for i, j in product([x for x in left if x in valid], [x for x in right if x in valid])
                if n[i] == n[j] and max(abs(a - b) for a, b in zip(rows[i][3], rows[j][3])) <= eps}

    def edges(a, b, offset):
        return {(i, j) for i, j in product(a, b) if (i, j) in acoustic and abs(t[j] - t[i] - offset) <= lag}

    def unique(es):
        first, second = zip(*es) if es else ((), ())
        ar, br = Counter(first), Counter(second)
        return {(i, j) for i, j in es if ar[i] == 1 and br[j] == 1}

    recent, prior, choices = {}, {}, {}
    for stream in (left, right):
        for i in stream:
            if i not in valid or not scope[i][0] or scope[i][1] is None or not clean(i, e[i]):
                continue
            earlier = [k for k in stream if t[k] < t[i]]
            recent[i] = earlier[-2:][::-1]
            prior[i] = [k for k in earlier if k in valid and scope[k] == scope[i] and e[k] < t[i]
                        and t[i] - t[k] <= 60 * B and clean(k, e[i])]
            choices[i] = stream

    links = {}
    for i, j in acoustic:
        if i in choices and j in choices:
            cross = unique(edges(prior[i], prior[j], t[j] - t[i]))
            independent = [(a, b) for a, b in cross if a not in recent[i] and b not in recent[j]]
            if len(independent) >= 2:
                links[i, j] = cross

    def history(i):
        h = recent[i]
        if len(h) < 2:
            return "missing_history"
        r, p = h
        if t[i] - t[p] > 8 * B:
            return "old_history"
        if scope[r] != scope[i] or scope[p] != scope[i]:
            return "history_scope"
        if r not in valid or p not in valid:
            return "bad_history"
        if twins[r] or twins[p]:
            return "tied_history"
        if e[p] >= t[r] or e[r] >= t[i]:
            return "overlap_history"
        if not clean(r, e[i]) or not clean(p, e[i]):
            return "competing_history"
        return "ok"

    def label(i):
        h1, h2 = recent[i]
        if any((role[x] or 0) <= 0 for x in (i, h1, h2)):
            return None
        return [role[h1] != role[i], role[h2] != role[i]]

    def next_for(i):
        window = e[i] + 8 * B
        later = [k for k in choices[i] if t[k] > t[i]]
        if not later:
            return None, "missing_target", []
        j = later[0]
        if t[j] <= e[i]:
            return j, "early_target", []
        if scope[i] != scope[j]:
            return j, "target_scope", []
        if t[j] > window:
            return j, "late_target", []
        if twins[j]:
            return j, "tied_target", []
        if j not in valid:
            return j, "bad_target", []
        if e[j] > window:
            return j, "late_target", []
        if not clean(j, window):
            return j, "competing_target", []
        return j, "ok", [k for k in later if t[k] > e[i] and k in valid and scope[k] == scope[i]
                         and e[k] <= window and clean(k, window)]

    def attached(i, j, ends):
        a, b = bounds
        pairs = ((a, t[recent[i][1]], ends[0]), (b, t[recent[j][1]], ends[1]))
        if any((lo is not None and x < lo) or (hi is not None and y > hi) for (lo, hi), x, y in pairs):
            return "outside"
        if any(None in bound for bound, _, _ in pairs):
            return "unresolved"
        return "inside"

    cases = []
    for i, j in sorted(unique(links)):
        hist = [history(i), history(j)]
        row = dict(cue=[i, j], history=[recent[i], recent[j]], history_status=hist)
        cases.append(row)
        if hist != ["ok", "ok"]:
            continue
        hlinks = set(zip(recent[i], recent[j]))
        if not hlinks.issubset(links[i, j]):
            row["history_status"] = ["unlinked", "unlinked"]
            continue
        roles = [label(i), label(j)]
        counts = [n[k] for k in recent[i]]
        slots = [r.index(True) if r and True in r else None for r in roles]
        pred = [counts[k] if k is not None else None for k in slots]
        if slots == [None, None]:
            state = "neither"
        elif None in slots:
            state = "one"
        elif slots[0] == slots[1]:
            state = "same_slot"
        elif pred[0] == pred[1]:
            state = "different_slot_same_count"
        else:
            state = "different_count"
        x, sx, ax = next_for(i)
        y, sy, ay = next_for(j)
        offset = t[j] - t[i]
        if (sx, sy) == ("ok", "ok"):
            if (x, y) in unique(edges(ax, ay, offset)):
                row["target_count"] = n[x]
                row["target_attachment"] = attached(i, j, (e[x], e[y]))
            else:
                sx = sy = "unlinked"
        row.update(roles=roles, counts=counts, state=state, prediction=pred, next=[x, y],
                   attachment=attached(i, j, (e[i], e[j])), target_status=[sx, sy],
                   scope=[list(scope[i]), list(scope[j])])
    return cases


def summary(cases):
    all_counts = Counter()
    strata = defaultdict(list)
    for row in cases:
        if "state" not in row:
            continue
        all_counts[row["state"]] += 1
        if all(relation is not None for relation in row["roles"]):
            strata[(tuple(row["tags"]), tuple(map(tuple, row["scope"])))].append(row)
        if "target_count" in row:
            all_counts["linked"] += 1
            baseline = row["counts"][0] != row["target_count"]
            all_counts["baseline_all_errors"] += baseline
            if None not in row["prediction"]:
                all_counts["scored"] += 1
                all_counts["baseline_errors"] += baseline
                for name, count in zip(("a_errors", "b_errors"), row["prediction"]):
                    all_counts[name] += count != row["target_count"]
    rotation = defaultdict(Fraction)
    for rows in strata.values():
        if len(rows) < 2:
            continue
        for row in rows:
            for bits, frequency in Counter(tuple(r["roles"][1]) for r in rows).items():
                pa = row["prediction"][0]
                pb = row["counts"][bits.index(True)] if any(bits) else None
                if pa is None and pb is None:
                    state = "neither"
                elif pa is None or pb is None:
                    state = "one"
                elif row["roles"][0].index(True) == bits.index(True):
                    state = "same_slot"
                elif pa == pb:
                    state = "different_slot_same_count"
                else:
                    state = "different_count"
                rotation[state] += Fraction(frequency, len(rows))
    return dict(all_counts), {key: str(value) for key, value in rotation.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("retag", type=Path)
    p.add_argument("deployments", type=Path)
    p.add_argument("--cases", type=Path)
    args = p.parse_args()
    for path, expected in zip((args.retag, args.deployments), PIN):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"input digest mismatch: {path}")
    rows, tags = load(args.retag)
    with args.deployments.open(newline="", encoding="utf-8-sig") as f:
        bounds = {d["tag"]: tuple(units(d[key], B) for key in ("on_whale_s", "off_whale_s"))
                  for d in csv.DictReader(f)}

    def construct(lag, gap):
        cases = []
        for a, b, year in PAIRS:
            estimates = [bounds.get(f"sw{year}_{tag[2:]}", (None, None)) for tag in (a, b)]
            panel = run(rows, tags[a], tags[b], lag, gap, estimates)
            for row in panel:
                row["tags"] = [a, b]
            cases.extend(panel)
        return cases

    independently = {"primary": construct(100_000_000, 2_000_000), "tight": construct(50_000_000, 1_000_000)}
    expected = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
    for mode, cases in independently.items():
        print(mode, len(cases), summary(cases))
        if expected is not None:
            def key(row):
                return tuple(row["tags"] + row["cue"])

            reference = {key(row): row for row in expected[mode]}
            if set(reference) != {key(row) for row in cases}:
                raise AssertionError(f"cue panels differ: {mode}")
            for row in cases:
                for field, value in row.items():
                    if reference[key(row)].get(field) != value:
                        raise AssertionError(f"case differs: {mode} {key(row)} {field}")
            print(f"{mode}: matched all {len(cases)} cue cases")
    if expected is None:
        print("Independent recount completed.")
    else:
        print("Independent cue, prefix, role forecast, target and attachment decisions match.")


if __name__ == "__main__":
    main()
