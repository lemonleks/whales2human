"""Score detection recurrence using the frozen T-2757 offset comparison."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from random import Random
from statistics import mean, quantiles
from xml.etree import ElementTree as ET
from zipfile import ZipFile


DIGEST = "e933862e580d64c93ee85c03e9345f8deb6c6476344a77d724fe7b888a0be0a8"
NAMESPACE = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = datetime(1899, 12, 30)
DAY_SHIFTS = [24 * d for d in range(-30, 31) if 2 <= abs(d) <= 30]


@dataclass(frozen=True)
class Hour:
    whale: float
    vessel: float
    echo: float
    hull: float

    @property
    def noise(self):
        return self.vessel > 0, self.echo > 0

    @property
    def boat(self):
        return any(self.noise)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Workbook SHA-256 mismatch")
    with ZipFile(path) as workbook:
        xml = workbook.read("xl/worksheets/sheet1.xml")
    rows, timestamps = {}, set()
    invalid = []
    for row in ET.fromstring(xml).iter(NAMESPACE + "row"):
        cells = {}
        for cell in row.iter(NAMESPACE + "c"):
            column = cell.attrib["r"].rstrip("0123456789")
            value = cell.find(NAMESPACE + "v")
            if value is not None and cell.get("t", "n") == "n":
                cells[column] = float(value.text)
        if "A" not in cells:
            if row.get("r") != "1":
                invalid.append({"source_row": row.get("r"), "hour": None})
            continue
        raw_hour = cells["A"] * 24
        hour = round(raw_hour)
        if abs(raw_hour - hour) * 3600 > 1 or hour in timestamps:
            raise ValueError(f"Duplicate or off-grid clock at row {row.get('r')}")
        timestamps.add(hour)
        marks = [cells.get(col, float("nan")) for col in "BCDE"]
        if any(not isfinite(x) or not 0 <= x <= 60 for x in marks):
            invalid.append({"source_row": row.get("r"), "hour": hour})
            continue
        rows[hour] = Hour(*marks)
    return rows, invalid


def clock(hour):
    return EPOCH + timedelta(hours=hour)


def iso_week(hour):
    stamp = clock(hour).isocalendar()
    return f"{stamp.year:04d}-W{stamp.week:02d}"


def recording_blocks(rows):
    membership, gaps = {}, []
    first = previous = None
    for hour in sorted(rows):
        if previous is None or hour != previous + 1:
            first = hour
            if previous is not None:
                gaps.append((previous + 1, hour - 1))
        membership[hour] = first
        previous = hour
    return membership, gaps


def eligible_window(rows, hour):
    return all(k in rows and rows[k].hull == 0 for k in range(hour - 3, hour + 2))


def history(rows, hour):
    previous = [rows[hour - age].whale for age in (1, 2, 3)]
    ages = [age for age, minutes in enumerate(previous, 1) if minutes > 0]
    if not ages:
        return 0, 4, 0
    age = ages[0]
    minutes = previous[age - 1]
    return len(ages), age, 1 + (minutes > 15) + (minutes > 30)


def donor_pool(rows):
    donors = {}
    for hour in sorted(rows):
        if not eligible_window(rows, hour) or rows[hour].whale or rows[hour + 1].boat:
            continue
        state = history(rows, hour)
        if not any(rows[k].boat for k in range(hour - 3, hour + 1)):
            donors[hour] = ("quiet", state, None)
        elif rows[hour - 1].boat and rows[hour].boat:
            donors[hour] = ("ongoing", state, rows[hour - 1].noise)
    return donors


def compare(rows):
    membership, gaps = recording_blocks(rows)
    donors = donor_pool(rows)
    cases = []
    episode_start = None
    for hour in sorted(rows):
        row = rows[hour]
        if row.boat:
            if hour - 1 not in rows or not rows[hour - 1].boat:
                episode_start = hour
            continue
        if hour - 1 not in rows or not rows[hour - 1].boat:
            continue

        case = {"offset": hour, "episode_start": episode_start, "iso_week": iso_week(hour)}
        cases.append(case)
        before = episode_start - 1
        if before not in rows:
            case["status"] = "no recorded pre-episode quiet"
            continue
        if not eligible_window(rows, hour):
            case["status"] = "incomplete or hull ultrasound in comparison window"
            continue
        if any(rows[k].hull for k in range(before, hour + 1)):
            case["status"] = "hull ultrasound in episode"
            continue
        if row.whale:
            case["status"] = "anchor already positive"
            continue
        if rows[hour + 1].boat:
            case["status"] = "boat noise at target"
            continue

        state = history(rows, hour)
        use, diagnostic = [], []
        for shift in DAY_SHIFTS:
            candidate = hour + shift
            if membership.get(candidate) != membership[hour]:
                continue
            donor = donors.get(candidate)
            if donor == ("quiet", state, None):
                use.append(candidate)
            elif donor == ("ongoing", state, rows[hour - 1].noise):
                diagnostic.append(candidate)
        case.update(
            history=state, outcome=int(rows[hour + 1].whale > 0),
            donors=use, diagnostic_donors=diagnostic,
            status="matched" if len(use) >= 3 else "fewer than three donor days",
        )
    return cases, gaps


def rates(rows, cases, donor_key):
    weekly = defaultdict(list)
    scored = []
    for case in cases:
        donors = case[donor_key]
        hits = [int(rows[hour + 1].whale > 0) for hour in donors]
        expected = mean(hits)
        observed = case["outcome"]
        weekly[case["iso_week"]].append((observed, expected))
        scored.append({"offset": case["offset"], "donor_outcomes": hits, "expected": expected})
    pairs = [tuple(map(mean, zip(*values))) for values in weekly.values()]
    return pairs, scored


def point(pairs):
    observed, comparison = map(mean, zip(*pairs))
    return observed, comparison


def summarize(rows, cases, donor_key):
    if not cases:
        return None, []
    pairs, scored = rates(rows, cases, donor_key)
    observed, comparison = point(pairs)
    delta = observed - comparison
    effects = [a - b for a, b in pairs]
    rng = Random(2757)
    boot = sorted(mean(rng.choices(effects, k=len(effects))) for _ in range(10000))
    cuts = quantiles(boot, n=40, method="inclusive")
    low, high = cuts[0], cuts[-1]
    dropped = [mean(effects[:i] + effects[i + 1:]) for i in range(len(effects))] if len(effects) > 1 else []
    influence = (min(dropped), max(dropped)) if dropped else None
    support = len(cases) >= 30 and len(effects) >= 12
    stable = influence is not None and (influence[0] > 0 or influence[1] < 0)
    directional = support and abs(delta) >= .10 and (low > 0 or high < 0) and stable
    reuse = Counter(hour for case in cases for hour in case[donor_key])
    result = {
        "anchors": len(cases), "weeks": len(weekly_weeks(cases)), "hits": sum(c["outcome"] for c in cases),
        "observed": observed, "comparison": comparison, "delta": delta, "interval": [low, high],
        "leave_one_week": influence, "donor_hours": len(reuse), "donor_uses": sum(reuse.values()),
        "max_reuse": max(reuse.values()), "support": support, "directional": directional,
        "week_rows": [
            {"week": week, "anchors": size, "observed": values[0], "comparison": values[1]}
            for (week, size), values in zip(weekly_weeks(cases).items(), pairs)
        ],
    }
    return result, scored


def weekly_weeks(cases):
    return Counter(case["iso_week"] for case in cases)


def show(label, result):
    if result is None:
        print(f"{label}: no supported anchors")
        return
    print(f"{label}: {result['hits']}/{result['anchors']} anchors positive across {result['weeks']} weeks")
    print(
        f"{label}: {result['observed']:.4%} observed vs {result['comparison']:.4%} matched, "
        f"delta {100 * result['delta']:+.4f} pp "
        f"[{100 * result['interval'][0]:+.4f}, {100 * result['interval'][1]:+.4f}]"
    )
    print(
        f"{label}: {result['donor_hours']} unique donors, {result['donor_uses']} donor uses, "
        f"maximum reuse {result['max_reuse']}"
    )
    if result["leave_one_week"] is not None:
        low, high = result["leave_one_week"]
        print(f"{label}: leave-one-week range [{100 * low:+.4f}, {100 * high:+.4f}] pp")


def self_test():
    base = 1_050_000
    rows = {k: Hour(0, 0, 0, 0) for k in range(base - 200, base + 200)}
    rows[base - 1] = Hour(0, 10, 0, 0)
    for shift in DAY_SHIFTS:
        if abs(shift) > 200:
            continue
        rows[base + shift - 3] = Hour(10, 0, 0, 0)
    for shift in (48, 72, 96):
        rows[base + shift - 3] = Hour(0, 0, 0, 0)
    rows[base - 48 - 3] = Hour(0, 0, 0, 0)
    del rows[base - 48 + 1]
    row, = compare(rows)[0]
    assert row["donors"] == [base + 48, base + 72, base + 96]
    pairs, _ = rates(rows, [row], "donors")
    assert pairs == [(0, 0)]
    rows[base + 1] = Hour(10, 0, 0, 0)
    changed, = compare(rows)[0]
    assert changed["donors"] == row["donors"]
    pairs, _ = rates(rows, [changed], "donors")
    assert pairs == [(1, 0)]
    print("Synthetic checks passed: gap, history, stable matching, equal and unequal recurrence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return

    rows, invalid = load(args.workbook)
    cases, gaps = compare(rows)
    counts = Counter(case["status"] for case in cases)
    print(f"Coverage: {len(rows)} complete hours, {len(invalid)} invalid rows, {len(gaps)} gaps")
    print(f"Observed boat-positive to boat-negative boundaries: {len(cases)}")
    for status, count in sorted(counts.items()):
        print(f"  {status}: {count}")
    matched = [case for case in cases if case["status"] == "matched"]
    both = [case for case in matched if len(case["diagnostic_donors"]) >= 3]
    summaries, details = {}, {}
    for label, sample, donor_key in (
        ("Primary", matched, "donors"),
        ("Common support quiet donors", both, "donors"),
        ("Common support ongoing donors", both, "diagnostic_donors"),
    ):
        summaries[label], details[label] = summarize(rows, sample, donor_key)
        show(label, summaries[label])

    october = [start for start, end in gaps if end - start == 26 and clock(start).strftime("%Y-%m") == "2019-10"]
    if len(october) == 1:
        gap, = october
        for label, side in (("Before October gap", True), ("After October gap", False)):
            sample = [case for case in matched if (case["offset"] < gap) == side]
            summaries[label], details[label] = summarize(rows, sample, "donors")
            show(label, summaries[label])
    result = summaries["Primary"]
    if result is None or not result["support"]:
        verdict = "insufficient matched support"
    elif result["directional"]:
        verdict = "directional recurrence difference"
    else:
        verdict = "planned recurrence contrast unresolved"
    print(f"Verdict: {verdict}")

    if args.cases:
        report = {
            "clock": "Integer hours since 1899-12-30 00:00 in the workbook clock",
            "invalid_rows": invalid, "gaps_inclusive": gaps, "candidate_offsets": cases,
            "summaries": summaries, "matched_details": details,
        }
        args.cases.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
