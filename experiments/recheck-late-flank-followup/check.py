"""Audit follow-up sensitivity for the frozen T02 #3686 forecasts."""
import argparse
import csv
import hashlib
import io
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PARENT = "experiments/late-flanks/run.py"
BLOB = "7ce4fdd6bb80a64ab1f3a7e8af93c6b62efbab3f"
HORIZON = 550
D = Decimal


def pinned_file(relative):
    return subprocess.check_output(["git", "show", f"{BASE}:{relative}"], cwd=ROOT)


def capture(path):
    parent = pinned_file(PARENT)
    header = f"blob {len(parent)}\0".encode()
    if hashlib.sha1(header + parent).hexdigest() != BLOB:
        raise ValueError("wrong frozen parent scorer")
    source = parent.decode()
    anchor = "            if len(t) <= j or t[j]-R > 550:"
    if source.count(anchor) != 1:
        raise ValueError("cannot locate the parent follow-up screen")
    hook = "            retain(b, j, a, i + 1, R, after, times[a][i] - due, t)\n"
    source = source.replace(anchor, hook + anchor)
    declared = {
        line: int(row["nClicks"])
        for line, row in enumerate(csv.DictReader(path.read_text(encoding="utf-8").splitlines()), 2)
    }
    cases = []

    def retain(b, j, a, k, reference, own, late, target):
        tag = calls[b][0][0]
        gap = target[j] - reference if len(target) > j else None
        if gap is None:
            status = "declared_end" if j == declared[b] else "truncated"
        else:
            status = "scored" if gap <= HORIZON else "long"
        cases.append(Case(tag, env["GROUP"][tag], b, j, a, k, reference,
                          own, late / 2, gap, status, declared[b]))

    def read(path, digest):
        path = Path(path)
        if path.is_relative_to(ROOT):
            data = pinned_file(path.relative_to(ROOT).as_posix())
        else:
            data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"wrong input version: {path.name}")
        return csv.DictReader(data.decode().splitlines())

    env = {"__file__": str(ROOT / PARENT), "__name__": "frozen_late_flanks", "retain": retain,
           "print": lambda *args: None}
    exec(compile(source, PARENT, "exec"), env)
    env["read"] = read
    calls, wear, linked = inputs = env["load"](path)
    original = env["select"](inputs)
    states = Counter(case.status for case in cases)
    _, _, _, _, _ = parents = list(zip(*env["metrics"](original).values()))
    parent_gain = sum(parents[0]) / len(parents[0]) - sum(parents[1]) / len(parents[1])
    if len(cases) != 197 or states["scored"] != 146 or f"{parent_gain:.5f}" != "-1.18374":
        raise ValueError(f"parent replay disagrees: {len(cases)} {states} {parent_gain}")
    return cases, calls, wear, linked, parent_gain


@dataclass(frozen=True)
class Case:
    tag: str
    group: str
    b: int
    j: int
    a: int
    k: int
    reference: Decimal
    own: Decimal
    increment: Decimal
    gap: Decimal | None
    status: str
    declared: int

    def difference(self, gap):
        return abs(gap - self.own) - abs(gap - (self.own + self.increment))

    def alternate_difference(self, gap):
        shifted = 2 * (gap - self.own) - self.increment
        return min(self.increment, max(-self.increment, shifted))

    def terms(self):
        if self.status == "scored":
            observed = self.difference(self.gap)
            return observed, D(0), D(0)
        if self.status == "long":
            return D(0), D(0), D(0)
        knots = [0, HORIZON]
        knots.extend(k for k in (self.own, self.own + self.increment) if 0 <= k <= HORIZON)
        values = [self.difference(k) for k in knots] + [D(0)]
        lower, upper = min(values), max(values)
        assert lower == min(D(0), self.alternate_difference(0))
        assert upper == max(D(0), self.alternate_difference(HORIZON))
        return D(0), lower, upper


def weights(cases):
    landmarks = Counter((c.group, c.b) for c in cases)
    rows = Counter(group for group, _ in landmarks)
    return {c: Fraction(1, len(rows) * rows[c.group] * landmarks[c.group, c.b]) for c in cases}


def tally(cases):
    weighted = weights(cases)
    totals = [Fraction(0)] * 3
    for case, weight in weighted.items():
        for i, term in enumerate(case.terms()):
            totals[i] += Fraction(term) * weight
    observed, lower, upper = totals
    # Independent group-first summation, using clipped linear loss.
    nested = defaultdict(lambda: defaultdict(list))
    for c in cases:
        if c.status == "scored":
            terms = (c.alternate_difference(c.gap), 0, 0)
        elif c.status == "long":
            terms = (0, 0, 0)
        else:
            terms = (0, min(0, c.alternate_difference(0)), max(0, c.alternate_difference(HORIZON)))
        nested[c.group][c.b].append(terms)
    reconstructed = []
    for idx in range(3):
        group_means = []
        for members in nested.values():
            row_means = [sum(Fraction(t[idx]) for t in items) / len(items) for items in members.values()]
            group_means.append(sum(row_means) / len(row_means))
        reconstructed.append(sum(group_means) / len(group_means))
    assert reconstructed == totals
    return observed, observed + lower, observed + upper


def permitted(case, calls, wear, linked, single_tags, unresolved, gap):
    if (case.status != "declared_end" or case.b in linked or case.tag not in single_tags
            or unresolved[case.b] != 1):
        return False
    arrival = case.reference + gap
    if not 1 <= gap <= HORIZON or not wear[case.tag][0] <= arrival <= wear[case.tag][1]:
        return False
    if case.tag == "106a" and arrival >= 30625000:
        return False
    for row, (scene, _, kind, times) in calls.items():
        if scene[0] != case.tag:
            continue
        if any(abs(arrival - mark) <= 2 for mark in times):
            return False
        if row == case.b or kind != "B":
            continue
        if times[0] <= case.reference <= times[-1]:
            return False
        if any(case.reference < mark <= arrival + 2 for mark in times):
            return False
    return True


def ranked_completion(cases, calls, wear, linked, single_tags):
    w = weights(cases)
    unresolved = Counter(c.b for c in cases if c.status in ("truncated", "declared_end"))
    candidates = []
    for case in cases:
        # d(y) is nondecreasing. Search downward for its maximum, then find the first tie.
        if (case.status != "declared_end" or case.b in linked or case.tag not in single_tags
                or unresolved[case.b] != 1):
            continue
        latest = next((g for g in range(HORIZON, 0, -1)
                       if permitted(case, calls, wear, linked, single_tags, unresolved, g)), None)
        if latest is None or case.difference(latest) <= 0:
            continue
        gain = case.difference(latest)
        gap = next(g for g in range(1, latest+1) if case.difference(g) == gain
                   and permitted(case, calls, wear, linked, single_tags, unresolved, g))
        candidates.append((Fraction(gain) * w[case], case, gap))
    candidates.sort(key=lambda item: (-item[0], item[1].b, item[1].j))
    verify_completion(candidates, calls, wear)
    return candidates


def verify_completion(candidates, calls, wear):
    timeline = defaultdict(list)
    for row, (scene, _, kind, times) in calls.items():
        timeline[scene[0]].extend((t, row, kind == "B", False) for t in times)
    selected = {c.b: (c, g) for _, c, g in candidates}
    assert len(selected) == len(candidates)
    for c, g in selected.values():
        tag = c.tag
        t = c.reference + g
        _, _, role, times = calls[c.b]
        assert role == "B" and c.reference == times[-1] and 1 <= g <= HORIZON
        assert wear[tag][0] <= t <= wear[tag][1] and (tag != "106a" or t < 30625000)
        timeline[tag].append((t, c.b, True, True))
    for timepoints in timeline.values():
        timepoints.sort()
        for i, (t, row, _, added) in enumerate(timepoints):
            if not added:
                continue
            assert i == 0 or t - timepoints[i-1][0] > 2
            assert i == len(timepoints)-1 or timepoints[i+1][0] - t > 2
            c, _ = selected[row]
            assert all(not wearer or other == row for stamp, other, wearer, _ in timepoints
                       if c.reference < stamp <= t)
            assert not any(other != row and kind == "B" and marks[0] <= c.reference <= marks[-1]
                           for other, (scene, _, kind, marks) in calls.items() if scene[0] == c.tag)


def needed(start, gains):
    if start > 0:
        return 0
    for count, gain in enumerate(gains, 1):
        start += gain
        if start > 0:
            return count
    return None


def fmt(value):
    return f"{float(value):+.5f}"


def summarize(label, cases, calls, wear, linked, single_tags):
    w = weights(cases)
    observed, lower, upper = tally(cases)
    unresolved_mass = sum(w[c] for c in cases if c.status in ("declared_end", "truncated"))
    outer_gains = sorted((weight * Fraction(c.terms()[2]) for c, weight in w.items()), reverse=True)
    candidates = ranked_completion(cases, calls, wear, linked, single_tags)
    gains = [gain for gain, _, _ in candidates]
    minimum = needed(observed, gains)
    optimistic = needed(observed, outer_gains)
    best = observed + sum(gains)
    print(label, "issued", len(cases), "scored", sum(c.status == "scored" for c in cases),
          "states", dict(sorted(Counter(c.status for c in cases).items())))
    print(label, "observed", fmt(observed), "outer", fmt(lower), fmt(upper),
          "unresolved weight", f"{float(unresolved_mass):.5f}")
    print(label, "candidate extensions", len(candidates), "best", fmt(best),
          "required", minimum, "optimistic minimum", optimistic)
    if minimum:
        print(label, "witness contrast", fmt(observed + sum(gains[:minimum])))
    groups = sorted({c.group for c in cases})
    for group in groups:
        kept = [c for c in cases if c.group != group]
        local = [c for c in cases if c.group == group]
        print(label, "group", group, "issued", len(local), "scored", sum(c.status == "scored" for c in local),
              "own outer", *(fmt(x) for x in tally(local)), "deleted", *(fmt(x) for x in tally(kept)))
    return candidates


def synthetic():
    assert needed(Fraction(-2), [Fraction(2)]) is None
    assert needed(Fraction(-2), [Fraction(2), Fraction(1)]) == 2
    case = Case("test", "g", 2, 3, 3, 3, D(200), D(10), D(4), None, "declared_end", 3)
    assert case.terms() == (0, -4, 4)
    known = Case("test", "g", 4, 3, 3, 3, D(600), D(10), D(1), D(5), "scored", 4)
    calls = {2: (("test", "", ""), 1, "B", [D(10), D(100), D(200)]),
             4: (("test", "", ""), 1, "B", [D(50), D(500), D(600), D(605)])}
    wear = {"test": (0, 2000)}
    assert tally([case, known]) == (Fraction(-1, 2), Fraction(-5, 2), Fraction(3, 2))
    assert not ranked_completion([case, known], calls, wear, set(), {"test"})
    assert case.difference(12) == 0
    assert needed(Fraction(-1), [Fraction(0)]) is None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--private-tsv", type=Path)
    args = parser.parse_args()
    synthetic()
    cases, calls, wear, linked, gain = capture(args.csv.resolve())
    register = csv.DictReader(io.StringIO(pinned_file("tools/encounters.csv").decode()))
    views = [r["views"].split() for r in register]
    s19a = [[v.split(":")[1] for v in row if v.startswith("S19A:")] for row in views]
    single_tags = {row[0] for row in s19a if len(row) == 1}
    print("parent scored", 146, "gain", fmt(gain))
    candidates = summarize("all", cases, calls, wear, linked, single_tags)
    sensitivity = [c for c in cases if c.tag != "061b" and not
                   (c.tag == "106a" and c.reference + HORIZON >= 30625000)
                   and c.a not in linked and c.b not in linked]
    summarize("screened", sensitivity, calls, wear, linked, single_tags)
    if args.private_tsv:
        w = weights(cases)
        additions = {case: (gain, gap) for gain, case, gap in candidates}
        with args.private_tsv.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(("tag", "group", "b_line", "ordinal", "a_line", "a_ordinal", "r_ms",
                             "own_ms", "addition_ms", "observed_gap_ms", "status", "declared",
                             "weight", "observed", "outer_low", "outer_high", "witness_gap_ms",
                             "weighted_witness_gain"))
            for c in cases:
                gain, gap = additions.get(c, ("", ""))
                writer.writerow((c.tag, c.group, c.b, c.j, c.a, c.k, c.reference, c.own, c.increment,
                                 c.gap, c.status, c.declared, w[c], *c.terms(), gap, gain))


if __name__ == "__main__":
    main()
