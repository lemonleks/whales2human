"""Recount stored-sample extrema and issue classes without the scorer's detector."""

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location("trough_score", Path(__file__).with_name("score.py"))
replay = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(replay)


def extrema(values, sign):
    signed = (sign * values).tolist()
    detected = []
    for index in range(15, len(signed) - 5):
        value = signed[index]
        if not (signed[index - 1] < value >= signed[index + 1]):
            continue
        if (
            all(value > other for other in signed[index - 5 : index - 1])
            and all(value >= other for other in signed[index + 2 : index + 6])
            and value - min(signed[index - 15 : index]) >= 0.5
        ):
            detected.append(index)
    return np.asarray(detected, dtype=int)


def recount(pitch, lo, hi, opportunities):
    positive = extrema(pitch, 1)
    negative = extrema(pitch, -1)
    results = {}
    for key, issue, eligible_role in opportunities:
        if not eligible_role:
            results[key] = "role"
            continue
        if issue < lo or issue > hi:
            results[key] = "wear"
            continue
        confirmed = positive[(positive + 5 < issue) & (positive >= issue - 300)]
        if confirmed.size < 4:
            results[key] = "short"
            continue
        recent = confirmed[-4:]
        gaps = np.diff(recent)
        minimum, period, maximum = sorted(gaps)
        if minimum < 30 or maximum > 80 or max(period - minimum, maximum - period) * 5 > period:
            results[key] = "irregular"
            continue
        age = issue - recent[-1]
        if not period / 5 <= age <= 4 * period / 5:
            results[key] = "phase"
            continue
        history = tuple(recent.tolist())
        deadline = issue + 200
        next_crests = positive[(positive >= issue) & (positive <= deadline)]
        if not next_crests.size:
            results[key] = replay.Case(issue, history, None, None, (), "missing")
            continue
        crest = int(next_crests.min())
        previous = int(positive[positive < crest].max())
        troughs = tuple(negative[(negative > previous) & (negative < crest)].tolist())
        if len(troughs) == 1:
            sample = troughs[0]
            if issue <= sample + 5:
                kind = "after" if issue < sample else "boundary"
            else:
                kind = "underway"
        else:
            kind = "ambiguous"
        results[key] = replay.Case(issue, history, previous, crest, troughs, kind)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    if args.compare is not None and args.cases is None:
        parser.error("--compare requires --cases")
    calls = replay.verified(args.data, replay.CALLS)
    results = {}
    for tag in replay.VIEWS:
        pitch, lo, hi = replay.acq(args.data, tag)
        results[tag] = replay.tag_cases(pitch, lo, hi, replay.call_starts(calls, tag), recount)
        replay.summarize(tag, results[tag])
    if args.cases is not None:
        replay.write_cases(args.cases, results)
    if args.compare is not None:
        actual = json.loads(args.cases.read_text(encoding="utf-8"))
        expected = json.loads(args.compare.read_text(encoding="utf-8"))
        if actual != expected:
            for tag in actual:
                for panel, shifts in actual[tag].items():
                    for shift, rows in shifts.items():
                        for key, row in rows.items():
                            if expected[tag][panel][shift].get(key) != row:
                                raise AssertionError(f"Case differs: {tag} {panel} {shift} {key}")
            raise AssertionError("Case ledgers differ")
        comparisons = sum(
            len(rows) for panels in actual.values() for shifts in panels.values() for rows in shifts.values()
        )
        print(f"Direct sample recount agrees on all {comparisons} decisions and exclusions.")


if __name__ == "__main__":
    main()
