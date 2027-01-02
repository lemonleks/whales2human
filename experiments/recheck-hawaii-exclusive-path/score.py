"""Run the frozen Hawaiian common-calendar compatibility audit."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import gzip
import hashlib
import io
from itertools import combinations, pairwise
from pathlib import Path
import statistics
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PIN = "1e6b61647f3e77662b471d4f9e1e9b0abd005917"
DIGESTS = {
    "groups": "c9ebd0b4ce106396a4be7139221bd4157808939212054ee4925f482fbcee0bfb",
    "whale_clicks": "a97aa999d5619a015a1c04a75a5b40d24bd2be7bd5a6a76bc86c15604986c8c3",
}
SECOND = 1_000_000
LOW, HIGH = 12_000, 5_900_000
ERROR = 5_000
CAP = 250_000
PANELS = (("main", 150_000, 12), ("shorter", 100_000, 12), ("faster", 150_000, 24))
EXPECTED_DATES = {"20170801": 13, "20170918": 185, "20171028": 261}


@dataclass(frozen=True)
class Pair:
    minute: str
    i: int
    j: int
    a: tuple[int, ...]
    b: tuple[int, ...]
    donor: str = "-"
    edge: int = 0
    collisions: int = 0

    @property
    def date(self):
        return self.minute.split("_")[1]


class VisitLimit(Exception):
    """The frozen operation cap leaves this orientation unresolved."""


class Visits:
    def __init__(self, cap):
        self.count = 0
        self.cap = cap

    def add(self, count=1):
        self.count += count
        if self.count > self.cap:
            raise VisitLimit


def source(name):
    blob = subprocess.check_output(
        ["git", "show", f"{PIN}:experiments/head-and-direction/{name}.csv.gz"], cwd=ROOT
    )
    if hashlib.sha256(blob).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Digest mismatch for {name}")
    return csv.DictReader(io.StringIO(gzip.decompress(blob).decode("utf-8")))


def in_both_windows(points, left_start, right_end):
    return (
        sum(left_start <= t < 27 * SECOND for t in points) >= 8
        and sum(33 * SECOND <= t < right_end for t in points) >= 8
    )


def parent_pairs():
    directions = defaultdict(list)
    for row in source("groups"):
        directions[row["minute"], int(row["line"])].append(Decimal(row["direction"]))
    lines = defaultdict(lambda: defaultdict(list))
    for row in source("whale_clicks"):
        time = Decimal(row["t_s"]) * SECOND
        if int(time) != time or not 0 <= time < 60 * SECOND:
            raise ValueError(f"Invalid time in {row['minute']}")
        lines[row["minute"]][int(row["line"])].append(int(time))
    candidates = []
    july_count = 0
    for minute, tracks in sorted(lines.items()):
        entire = sorted(time for track in tracks.values() for time in track)
        if any(right - left < LOW for left, right in pairwise(entire)):
            raise ValueError(f"Global minimum spacing violated in {minute}")
        eligible = {}
        for line, times in sorted(tracks.items()):
            if times != sorted(times) or (minute, line) not in directions:
                raise ValueError(f"Unsorted or unjoined line {minute}, {line}")
            if in_both_windows(times, 0, 60 * SECOND):
                eligible[line] = statistics.median(directions[minute, line])
        for i, j in combinations(eligible, 2):
            if abs(eligible[i] - eligible[j]) < Decimal("0.025"):
                continue
            if minute.startswith("1706_201707"):
                july_count += 1
            else:
                candidates.append(Pair(minute, i, j, tuple(tracks[i]), tuple(tracks[j])))
    actual = Counter(pair.date for pair in candidates)
    if july_count != 165 or actual != EXPECTED_DATES:
        raise ValueError(f"Parent count mismatch: July={july_count}, dates={actual}")
    return candidates


def core(points):
    return tuple(t for t in points if 6 * SECOND <= t < 54 * SECOND)


def exclusions(pair, gap, drift):
    reasons = []
    for side, points in (("a", pair.a), ("b", pair.b)):
        if not in_both_windows(points, 6 * SECOND, 54 * SECOND):
            reasons.append(f"{side}_core")
        if any(
            (1000 - drift) * (right - left) < 1000 * (gap + 2 * ERROR)
            for left, right in pairwise(points)
        ):
            reasons.append(f"{side}_spacing")
    return ",".join(reasons)


def merged(left, right, visits):
    """Union two sorted disjoint lists of closed integer intervals."""
    output = []
    i = j = 0
    while i < len(left) or j < len(right):
        if j == len(right) or (i < len(left) and left[i] <= right[j]):
            lo, hi = left[i]
            i += 1
        else:
            lo, hi = right[j]
            j += 1
        visits.add(2)
        if output and lo <= output[-1][1] + 1:
            output[-1] = output[-1][0], max(output[-1][1], hi)
        else:
            output.append((lo, hi))
    return output


def matched(left, right, visits):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        visits.add(2)
        start = max(left[i][0], right[j][0])
        end = min(left[i][1], right[j][1])
        if start <= end:
            result.append((start, end))
            visits.add()
        if left[i][1] <= right[j][1]:
            i += 1
        else:
            j += 1
    return result


def expand(intervals, delta, low, high, visits):
    result = []
    for start, end in intervals:
        visits.add(2)
        lo, hi = max(low, start - delta), min(high, end + delta)
        if result and lo <= result[-1][1] + 1:
            result[-1] = result[-1][0], hi
        else:
            result.append((lo, hi))
    return result


def time_windows(anchor, gap, error, visits):
    """Allowed times from either independent nearby emission or one matched anchor."""
    separate = []
    start = -(60 * SECOND)
    same = []
    for time in anchor:
        if start <= time - gap:
            separate.append((start, time - gap))
        start = max(start, time + gap)
        same.append((time - error, time + error))
    separate.append((start, 2 * 60 * SECOND))
    return merged(separate, same, visits)


def lag_windows(time, windows, low, high, visits):
    allowed = []
    for start, end in reversed(windows):
        visits.add()
        if end < time - high:
            break
        lo, hi = max(low, time - end), min(high, time - start)
        if lo <= hi:
            allowed.append((lo, hi))
            visits.add()
    return allowed


def minimum(anchor, marks, budget, gap, drift, *, low=LOW, high=HIGH, error=ERROR, cap=CAP):
    """Return minimum in budget, or labels for over-budget and operational cap."""
    visits = Visits(cap)
    stages = [[(low, high)]] + [[] for _ in range(budget)]
    previous = None
    try:
        windows = time_windows(anchor, gap, error, visits)
        for time in marks:
            delta = 0 if previous is None else (drift * (time - previous) + 999) // 1000
            previous = time
            hits = lag_windows(time, windows, low, high, visits)
            expanded = [expand(state, delta, low, high, visits) for state in stages]
            stages = [
                merged(
                    matched(expanded[cost], hits, visits),
                    expanded[cost - 1] if cost else [],
                    visits,
                )
                for cost in range(budget + 1)
            ]
            if not any(stages):
                return "over", visits.count
        return next(cost for cost, state in enumerate(stages) if state), visits.count
    except VisitLimit:
        return "cap", cap


def clock(minute):
    time, fraction = minute.split("_")[2:4]
    return ((int(time[:2]) * 60 + int(time[2:4])) * 60 + int(time[4:6])) * 1000 + int(fraction)


def screened(anchor, shifted):
    all_kept = []
    outside = collisions = 0
    for time in sorted(shifted):
        if not 0 <= time < 60 * SECOND:
            outside += 1
            continue
        idx = bisect_left(anchor, time)
        adjacent = anchor[max(0, idx - 1) : idx + 1]
        if any(abs(time - other) < LOW for other in adjacent) or (
            all_kept and time - all_kept[-1] < LOW
        ):
            collisions += 1
        else:
            all_kept.append(time)
    return tuple(all_kept), outside, collisions


def controls(candidates):
    chosen = {}
    for pair in candidates:
        if not exclusions(pair, *PANELS[0][1:]):
            chosen.setdefault(pair.minute, pair)
    result = defaultdict(list)
    for pair in chosen.values():
        early = tuple(t for index, t in enumerate(pair.a) if (index // 3) % 2 == 0)
        late = [t for index, t in enumerate(pair.a) if (index // 3) % 2 == 1]
        for tag, offset, drift in (("plant_near", 120_000, 500), ("plant_far", 3_000_000, -2000)):
            picked, edge, collision = screened(
                early, [round((t * SECOND + offset * SECOND + drift * t) / SECOND) for t in late]
            )
            result[tag].append(Pair(pair.minute, pair.i, pair.j, early, picked, "-", edge, collision))
        eligible_donors = [
            other for other in chosen.values()
            if other.date == pair.date and abs(clock(other.minute) - clock(pair.minute)) >= 90_000
        ]
        if eligible_donors:
            donor = min(
                eligible_donors,
                key=lambda other: (abs(len(core(other.b)) - len(core(pair.b))), other.minute),
            )
            picked, edge, collision = screened(pair.a, donor.b)
            result["donor"].append(
                Pair(pair.minute, pair.i, pair.j, pair.a, picked, donor.minute, edge, collision)
            )
    return result, len(chosen)


def evaluate(pair, group, panel, solver):
    name, gap, drift = panel
    bad = exclusions(pair, gap, drift)
    a, b = core(pair.a), core(pair.b)
    entry = {
        "group": group, "panel": name, "date": pair.date, "minute": pair.minute,
        "i": pair.i, "j": pair.j, "core_a": len(a), "core_b": len(b),
        "budget_a": len(a) // 10, "budget_b": len(b) // 10,
        "min_a": "-", "min_b": "-", "visits_a": 0, "visits_b": 0, "reason": bad or "-",
        "donor": pair.donor, "edge": pair.edge, "collisions": pair.collisions,
    }
    if bad:
        entry["state"] = "excluded"
        return entry
    first, av = solver(pair.b, a, len(a) // 10, gap, drift)
    second, bv = solver(pair.a, b, len(b) // 10, gap, drift)
    entry.update(min_a=first, min_b=second, visits_a=av, visits_b=bv)
    if isinstance(first, int) or isinstance(second, int):
        entry["state"] = "compatible"
    elif first == "cap" or second == "cap":
        entry["state"] = "unresolved"
    else:
        entry["state"] = "incompatible"
    return entry


def candidates_and_rows(solver=minimum):
    cases = parent_pairs()
    plants, control_minutes = controls(cases)
    rows = [evaluate(case, "field", panel, solver) for panel in PANELS for case in cases]
    rows.extend(
        evaluate(case, group, PANELS[0], solver)
        for group in ("plant_near", "plant_far", "donor") for case in plants[group]
    )
    return rows, control_minutes


def counts(rows):
    result = Counter(row["state"] for row in rows)
    result["eligible"] = len(rows) - result["excluded"]
    result["resolved"] = result["compatible"] + result["incompatible"]
    return result


def fraction(num, denom):
    return f"{100 * num / denom:.2f}%" if denom else "NA"


def summary(rows):
    c = counts(rows)
    why = Counter(reason for row in rows for reason in row["reason"].split(",") if reason != "-")
    caps = sum(row[side] == "cap" for row in rows for side in ("min_a", "min_b"))
    print(
        f"pairs={len(rows)} minutes={len({row['minute'] for row in rows})} "
        f"eligible={c['eligible']} compatible={c['compatible']} "
        f"incompatible={c['incompatible']} unresolved={c['unresolved']} "
        f"exclusions={','.join(f'{key}:{n}' for key, n in sorted(why.items())) or '-'} "
        f"caps={caps} max_visits={max((max(row['visits_a'], row['visits_b']) for row in rows), default=0)} "
        f"bounded={fraction(c['incompatible'], c['eligible'])}.."
        f"{fraction(c['incompatible'] + c['unresolved'], c['eligible'])}"
    )


def report(rows, control_minutes):
    print("Parent 624 pairs: 459 non-July, 165 July quarantined")
    main = [row for row in rows if row["group"] == "field" and row["panel"] == "main"]
    main_eligible = {(row["minute"], row["i"], row["j"]) for row in main if row["state"] != "excluded"}
    supporting_dates = 0
    for name, _, _ in PANELS:
        field = [row for row in rows if row["group"] == "field" and row["panel"] == name]
        print(f"Field {name}", end=" ")
        summary(field)
        if name != "main":
            print(f"Field {name} common", end=" ")
            summary([row for row in field if (row["minute"], row["i"], row["j"]) in main_eligible and row["state"] != "excluded"])
        rates = []
        deletion = []
        for date in EXPECTED_DATES:
            per_date = [row for row in field if row["date"] == date]
            print(f"Field {name} {date}", end=" ")
            summary(per_date)
            d = counts(per_date)
            if d["eligible"]:
                rates.append((d["incompatible"] / d["eligible"], (d["incompatible"] + d["unresolved"]) / d["eligible"]))
            other = counts([row for row in field if row["date"] != date])
            if other["eligible"]:
                deletion.append((other["incompatible"] / other["eligible"], (other["incompatible"] + other["unresolved"]) / other["eligible"]))
            incompatible_minutes = len({row["minute"] for row in per_date if row["state"] == "incompatible"})
            if name == "main" and d["resolved"] >= 20 and incompatible_minutes >= 5:
                supporting_dates += 1
        if rates:
            print(f"Field {name} equal-date bounded={fraction(sum(lo for lo, _ in rates), len(rates))}..{fraction(sum(hi for _, hi in rates), len(rates))}")
        if deletion:
            print(f"Field {name} leave-date-out bounded={fraction(min(lo for lo, _ in deletion), 1)}..{fraction(max(hi for _, hi in deletion), 1)}")
    print(f"Control nomination minutes={control_minutes}")
    gates = {}
    for name in ("plant_near", "plant_far", "donor"):
        control = [row for row in rows if row["group"] == name]
        print(f"Control {name} edge={sum(r['edge'] for r in control)} collisions={sum(r['collisions'] for r in control)}", end=" ")
        summary(control)
        for date in EXPECTED_DATES:
            print(f"Control {name} {date}", end=" ")
            summary([row for row in control if row["date"] == date])
        c = counts(control)
        key = "incompatible" if name == "donor" else "compatible"
        required = 20 if name == "donor" else 95
        gates[name] = c["eligible"] >= 20 and 100 * c[key] >= required * c["eligible"]
    print("Gates", f"supporting_dates={supporting_dates}", *(f"{k}={int(v)}" for k, v in gates.items()))
    verdict = "conditional field incompatibility" if supporting_dates >= 2 and all(gates.values()) else "indeterminate"
    print(f"VERDICT {verdict}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    rows, control_minutes = candidates_and_rows()
    report(rows, control_minutes)
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
