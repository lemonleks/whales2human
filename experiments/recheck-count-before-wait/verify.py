"""Independently rebuild and compare scores on the same pinned annotations."""
import argparse
import csv
import subprocess
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from math import isclose, log2
from pathlib import Path
from statistics import mean

UNIT = 10**24
KEEP = dict(zip(("106a", "114b", "119a", "061b", "078a", "085a", "090b"),
                (30625, 23360, 33440, 26800, 35570, 34230, 32455)))
TAG_CODES = set("106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split())
REASONS = "tag stop link repair intervals acoustic keep".split()


def ticks(value):
    exact = Fraction(Decimal(value)) * UNIT
    assert exact.denominator == 1
    return exact.numerator


def clipped(value):
    return 3 if value < 3 else 8 if value > 8 else value


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(enumerate(csv.DictReader(source), 2))


def rebuild(folder):
    sections = defaultdict(set)
    faults = set()
    for line, row in table(folder / "sperm-whale-dialogues.csv"):
        if row["REC"].startswith("sw061b"):
            onset = ticks(row["TsTo"])
            sections[onset].add(row["REC"])
            if line in (52, 129):
                faults.add(onset)

    events = {}
    rec_sets = defaultdict(list)
    focal_by_tag = defaultdict(list)
    repair = {int(row["line"]) for _, row in table(folder / "rows.csv")}
    linked = {int(row[key]) for _, row in table(Path("tools/coda-pairs.csv"))
              if row["table"] == "S19A" for key in ("line", "other_line")}
    flags = {}
    for line, row in table(folder / "retag.csv"):
        tag = row["Tag"]
        code = tag[2:]
        if code not in TAG_CODES:
            continue
        onset = ticks(row["TsTo"])
        rec = row["REC"]
        if rec == "sw061b00":
            rec, = sections[onset]
        number = int(Decimal(row["nClicks"]))
        focal = row["Focal"] == "1.0"
        gaps = []
        for j in range(1, min(number, 41)):
            interval = ticks(row[f"ICI{j}"] or "0")
            if interval <= 0:
                break
            gaps.append(interval)
        markers = [onset]
        for gap in gaps:
            markers.append(markers[-1] + gap)
        events[line] = (tag, rec, focal, number, markers, gaps)
        rec_sets[tag, rec].append(line)
        if focal:
            focal_by_tag[tag].extend((mark, line) for mark in markers)
        flags[line] = next(flag for flag, failed in enumerate((
            code not in KEEP, markers[-1] >= KEEP.get(code, 0) * UNIT, line in linked,
            line in repair, len(markers) != number or any(gap < 15 * UNIT // 1000 for gap in gaps),
            line in (901, 902, 903, 904) or (code == "061b" and onset in faults), True,
        )) if failed)

    for marks in focal_by_tag.values():
        marks.sort()
    pad = UNIT // 1000
    for line, (tag, _rec, focal, _number, marks, _gaps) in events.items():
        if focal:
            continue
        other = focal_by_tag[tag]
        for mark in marks:
            first = bisect_left(other, (mark - pad, -1))
            end = bisect_right(other, (mark + pad, float("inf")))
            if first < end:
                flags[line] = min(flags[line], 5)
            for _time, earlier in other[first:end]:
                flags[earlier] = min(flags[earlier], 5)

    opportunities = {}
    for tag, rec in rec_sets:
        timeline = []
        for line in rec_sets[tag, rec]:
            _, _, focal, _, marks, _ = events[line]
            if focal:
                timeline.append((marks[0], 0, line, 0))
            timeline.extend((time, 1, line, index) for index, time in enumerate(marks, 1))
        history = []
        latest_b = {}
        latest_a = None
        for time, mark_flag, line, index in sorted(timeline):
            if mark_flag:
                if events[line][2]:
                    latest_b[line] = index, time
                else:
                    latest_a = time, line, index
                continue
            if history:
                previous = history[-1]
                previous_count, left = latest_b[previous]
                assert events[previous][4][0] < time
                if time - left <= 30 * UNIT:
                    stored = [row for row in history if events[row][4][0] >= time - 60 * UNIT]
                    hist = [clipped(latest_b[row][0]) for row in stored]
                    previous_count = clipped(previous_count)
                    cue = 0
                    age = k = 0
                    recent = False
                    if latest_a and latest_a[0] > left:
                        last, cue, k = latest_a
                        age = time - last
                        recent = age <= last - left
                    used = stored + [line, previous] + ([cue] if cue else [])
                    opportunities[line] = tag, rec, previous, hist, previous_count, cue, k, age, recent, min(flags[row] for row in used)
            history.append(line)
    return events, flags, opportunities


def day_values(data, key):
    groups = defaultdict(list)
    for row, val in data.items():
        groups[key(row)].append(val)
    return mean(mean(values) for values in groups.values())


def expected(events, flags, opportunities, guarded, omitted=None):
    candidates = {line: item for line, item in opportunities.items() if item[5]
                  and item[0][2:5] != omitted and (not guarded or item[-1] == 6)}
    donor_sets = defaultdict(list)
    cells = defaultdict(list)
    for line, item in candidates.items():
        tag, rec, _, _, previous, _, k, age, recent, _ = item
        donor_sets[tag[2:5]].append(line)
        cells[tag, rec, k, previous, recent].append((line, age))
    donors = [(tag[2:5], count, gaps) for line, (tag, _, focal, count, _, gaps) in events.items()
              if not focal and len(gaps) + 1 == count and tag[2:5] != omitted
              and (not guarded or flags[line] == 6)]

    by_k = {}
    for date in donor_sets:
        for k in {candidates[line][6] for line in donor_sets[date]}:
            by_count = [[] for _ in range(6)]
            for donor_date, final, gaps in donors:
                if donor_date != date and final >= k:
                    by_count[clipped(final) - 3].append(gaps[k - 1] if final > k else float("inf"))
            by_k[date, k] = [sorted(times) for times in by_count]

    def frequencies(date, k, age):
        counts = [len(gaps) - bisect_left(gaps, age) for gaps in by_k[date, k]]
        size = sum(counts)
        if not size:
            counts[clipped(k) - 3] = 1
        return tuple(Fraction(c, size or 1) for c in counts), size

    results = {}
    for line, item in candidates.items():
        tag, rec, previous, hist, prev_count, cue, k, age, recent, flag = item
        date = tag[2:5]
        y = clipped(events[line][3])
        a_final = clipped(events[cue][3])
        class_index = y - 3
        history = (Fraction(hist.count(y) + 1, len(hist) + 6) + int(y == prev_count)) / 2

        def log_gain(value):
            return log2(Fraction(9, 10) + value / (10 * history))

        count, n_count = frequencies(date, k, 0)
        actual, n_age = frequencies(date, k, age)
        wrong = [alternative for other, alternative in cells[tag, rec, k, prev_count, recent]
                 if other != line]
        control = mean(log_gain(frequencies(date, k, value)[0][class_index])
                       for value in (wrong or [age]))
        values = (log_gain(count[class_index]), log_gain(actual[class_index]),
                  log_gain(int(y == 5)), control)
        briers = tuple(float(sum((value - int(c == a_final))**2 for c, value in zip(range(3, 9), dist)))
                       for dist in (count, actual))
        age_label = Decimal(age) / UNIT
        fields = (tag, previous, cue, k, age_label, prev_count, y, REASONS[flag],
                  n_count, n_age, int(any(mark != age for mark in wrong)))
        results[line] = fields, values + briers
    return results


def compare(output, events, flags, opportunities):
    expected_counts = {"Inclusive": (991, 547), "Guarded": (311, 169)}
    for cohort, (n_total, n_cue) in expected_counts.items():
        guarded = cohort == "Guarded"
        all_rows = {line for line, values in opportunities.items() if not guarded or values[-1] == 6}
        assert len(all_rows) == n_total
        independent = expected(events, flags, opportunities, guarded)
        assert len(independent) == n_cue
        count = 0
        for row in output.splitlines():
            if not row.startswith(f"case {cohort} "):
                continue
            fields = row.split()
            _, _, tag, line, prior, cue, k, age, p_count, y, reason, c_size, a_size, movable = fields[:14]
            metadata, scores = independent.pop(int(line))
            assert metadata == (tag, int(prior), int(cue), int(k), Decimal(age), int(p_count), int(y),
                                reason, int(c_size), int(a_size), int(movable)), row
            assert all(isclose(got, float(want), abs_tol=5.1e-13, rel_tol=0)
                       for got, want in zip(scores, fields[14:], strict=True)), row
            count += 1
        assert not independent
        print(f"{cohort}: independently matched {count} cued cases, all six scores and cutoff fields")
    omissions = output.split("Omissions (refit, age-count bits)\n")[1].splitlines()
    for row, omitted in zip(omissions, KEEP, strict=True):
        _, estimate = row.split()
        results = expected(events, flags, opportunities, False, omitted[:3])
        mean_delta = day_values({line: values[1] - values[0]
                                 for line, (_, values) in results.items()}, lambda line: events[line][0][2:5])
        assert isclose(mean_delta, float(estimate), abs_tol=5.1e-9, rel_tol=0)
    print("All seven refitted omission comparisons match")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    command = [sys.executable, "-I", str(Path(__file__).with_name("check.py")), str(args.folder), "--cases"]
    output = subprocess.check_output(command, text=True, encoding="utf-8")
    compare(output, *rebuild(args.folder))


if __name__ == "__main__":
    main()
