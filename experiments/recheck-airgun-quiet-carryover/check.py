"""Independent sliding-window and block-weighted recount of the frozen plan."""
import csv
from collections import Counter, defaultdict, deque
from datetime import date, datetime
from fractions import Fraction
import gzip
import hashlib
import io
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys

SOURCE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/day-pace-canada/recordings.csv.gz"
SHA = "fa9b1b830b848f366daf917d7dc74b89fd314d15a28ec38677b59ed805399e1a"
REFERENCE_DAY = date(2015, 1, 5).toordinal()
SCORE = Path(__file__).with_name("score.py")


def build_windows():
    compressed = subprocess.check_output(["git", "show", SOURCE])
    assert hashlib.sha256(compressed).hexdigest() == SHA
    devices = defaultdict(list)
    for row in csv.DictReader(io.StringIO(gzip.decompress(compressed).decode("utf-8"))):
        clock = datetime.strptime(row["recording"].split(".")[2], "%Y%m%dT%H%M%SZ")
        devices[row["deployment"]].append((clock, int(row["unreadable"]), int(row["shots"]), int(row["whale_minutes"])))
    assert sum(map(len, devices.values())) == 104_063

    registers = [defaultdict(list), defaultdict(list)]
    for device, entries in devices.items():
        history = deque(maxlen=5)
        for clock, damaged, shots, marks in sorted(entries):
            if damaged or (history and (clock.date() != history[-1][0].date()
                                       or (clock - history[-1][0]).total_seconds() != 1200)):
                history.clear()
            if damaged:
                continue
            history.append((clock, shots, marks))
            block = (clock.date().toordinal() - REFERENCE_DAY) // 14
            for register, needed in zip(registers, (4, 5)):
                if len(history) < needed:
                    continue
                window = list(history)[-needed:]
                outside = [row[1] for row in window[:-2]] + [shots]
                gun = window[-2][1]
                if not all(number < 8 for number in outside) or 8 <= gun < 20:
                    continue
                context = tuple((marks > 0) + (marks >= 3) for _, _, marks in window[:2])
                key = device, clock.time(), block, context
                register[key].append((gun >= 20, clock.date(), tuple(mark >= 3 for _, _, mark in window[-3:])))
    return registers


def assign(register):
    matched = defaultdict(list)
    for (_, _, block, _), opportunities in register.items():
        references = {day: values for exposed, day, values in opportunities if not exposed}
        for _, day, values in sorted(row for row in opportunities if row[0]):
            # Exact stratum dates are unique. Search by increasing distance, earlier first.
            for delta in sorted(references, key=lambda candidate: (abs((candidate - day).days), candidate)):
                if delta != day:
                    matched[block].append((values, references.pop(delta)))
                    break
    return matched


def recalculate(matched, index, adjust_lead=False):
    cells = Counter()
    outcomes = {}
    for block, pairs in matched.items():
        for left, right in pairs:
            cells["%d%d" % (left[index], right[index])] += 1
        treated = sum(left[index] for left, _ in pairs)
        control = sum(right[index] for _, right in pairs)
        lead = sum(int(left[0]) - int(right[0]) for left, right in pairs) if adjust_lead else 0
        outcomes[block] = tuple(float(Fraction(value, len(pairs))) for value in (treated, control, treated - control - lead))
    return outcomes, dict(cells)


def compare(outcomes, cells, result, span):
    assert cells == result["cells"]
    point = [sum(values) / len(outcomes) for values in zip(*outcomes.values())]
    assert all(abs(a - b) < 1e-12 for a, b in zip(point, result["point"]))
    grouped = [tuple(blocks) for _, blocks in itertools.groupby(sorted(outcomes), key=lambda block: block // span)]
    stream = random.Random(2565)
    draws = []
    for _ in range(20_000):
        sampled = itertools.chain.from_iterable(grouped[stream.randrange(len(grouped))] for _ in grouped)
        values = [outcomes[block] for block in sampled]
        draws.append(tuple(sum(component) / len(values) for component in zip(*values)))
    field = "ci14" if span == 1 else "ci28"
    for actual, expected in zip(zip(*draws), result[field]):
        result_order = sorted(actual)
        endpoints = []
        for probability in (Fraction(1, 40), Fraction(39, 40)):
            low, remainder = divmod(probability * (len(result_order) - 1), 1)
            endpoints.append((1 - remainder) * result_order[low] + remainder * result_order[low + 1])
        assert all(abs(a - b) < 1e-12 for a, b in zip(endpoints, expected)), (span, endpoints, expected)


def main():
    reference = json.loads(subprocess.check_output([sys.executable, "-I", "-B", str(SCORE)]))
    main_windows, lead_windows = build_windows()
    main_pairs, lead_pairs = assign(main_windows), assign(lead_windows)
    for name, raw, pairs in (("primary", main_windows, main_pairs), ("lead", lead_windows, lead_pairs)):
        profile = Counter(exposed for cases in raw.values() for exposed, _, _ in cases)
        assert profile[True] == reference[f"{name}_counts"]["exposed"]
        assert profile[False] == reference[f"{name}_counts"]["quiet"]
        assert sum(map(len, pairs.values())) == reference[f"{name}_roster"]["pairs"]
        assert len(pairs) == reference[f"{name}_roster"]["blocks14"]
    for name, pairs, index, adjust_lead in [
        ("target", main_pairs, 2, False), ("concurrent", main_pairs, 1, False),
        ("lead", lead_pairs, 0, False), ("lead_roster_target", lead_pairs, 2, False),
        ("target_minus_lead", lead_pairs, 2, True),
    ]:
        outcomes, cells = recalculate(pairs, index, adjust_lead)
        compare(outcomes, cells, reference[name], 1)
        if name == "target":
            compare(outcomes, cells, reference[name], 2)
    print("CHECK PASS: independent windows, matching, paired cells and intervals")
    print(f"primary pairs {reference['primary_roster']['pairs']}; lead pairs {reference['lead_roster']['pairs']}")
    print(f"14- and 28-day target intervals verified; verdict {reference['verdict']}")


if __name__ == "__main__":
    main()
