"""Reconstruct T-426 issue windows and compare crest and trough timing."""

import argparse
import csv
import hashlib
import json
import subprocess
from bisect import bisect_left, bisect_right
from collections import Counter
from math import ceil
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

VIEWS = {"sw14_119a": (697, 33363), "sw15_085a": (0, 34153)}
EXPECTED = {"sw14_119a": (100, 0), "sw15_085a": (111, 5)}
MANIFEST = "experiments/coda-in-progress/inputs.tsv"
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
CALLS = "S01/sperm-whale-dialogues.csv"
SHIFTS = (0, -5, 5)
CLASSES = ("underway", "after", "boundary", "ambiguous", "missing")


class Case(NamedTuple):
    issue: float
    history: tuple
    previous: int | None
    crest: int | None
    troughs: tuple
    kind: str


def verified(root, key):
    checkout = Path(__file__).resolve().parents[2]
    manifest = checkout / MANIFEST
    raw = (
        manifest.read_text(encoding="utf-8") if manifest.is_file()
        else subprocess.check_output(["git", "show", f"{BASE}:{MANIFEST}"], cwd=checkout, text=True)
    )
    pin = next(row for row in csv.DictReader(raw.splitlines(), delimiter="\t") if row["path"] == key)
    path = root / key
    if path.stat().st_size != int(pin["bytes"]):
        raise ValueError(f"Unexpected size for {key}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != pin["sha256"]:
            raise ValueError(f"Unexpected digest for {key}")
    return path


def acq(root, tag):
    path = verified(root, f"S06/{tag}prh10.mat")
    mat = loadmat(path, variable_names=("pitch", "p", "fs"), squeeze_me=True)
    if mat["fs"] != 10:
        raise ValueError(f"Unexpected sample rate for {tag}")
    pitch, depth = np.degrees(mat["pitch"]), mat["p"]
    start, stop = VIEWS[tag]
    lo, hi = (start + 65) * 10, (stop - 51) * 10
    for values in (pitch, depth):
        if len(values) <= hi + 210 or not np.isfinite(values[lo - 350 : hi + 211]).all():
            raise ValueError(f"Incomplete finite sensor coverage for {tag}")
    return pitch, lo, hi


def call_starts(path, tag):
    with path.open(encoding="utf-8", newline="") as stream:
        return [
            (line, round(float(row["TsTo"]) * 10, 7), int(row["Whale"]) > 1)
            for line, row in enumerate(csv.DictReader(stream), 2)
            if row["REC"].startswith("sw" + tag[-4:])
        ]


def peaks(pitch):
    windows = np.lib.stride_tricks.sliding_window_view(pitch, 21)
    center = windows[:, 15]
    qualifies = (
        (center > windows[:, 10:15].max(axis=1))
        & (center >= windows[:, 16:].max(axis=1))
        & (center - windows[:, :15].min(axis=1) >= 0.5)
    )
    return (np.flatnonzero(qualifies) + 15).tolist()


def history(crests, issue):
    stop = bisect_left(crests, issue - 5)
    past = crests[max(0, stop - 4) : stop]
    if len(past) < 4 or past[0] < issue - 300:
        return "short"
    gaps = [right - left for left, right in zip(past, past[1:])]
    period = median(gaps)
    if any(gap < 30 or gap > 80 or abs(period - gap) * 5 > period for gap in gaps):
        return "irregular"
    if not period / 5 <= issue - past[-1] <= 4 * period / 5:
        return "phase"
    return tuple(past)


def bracket(crests, troughs, issue, past):
    index = bisect_left(crests, issue)
    if index == len(crests) or crests[index] > issue + 200:
        return Case(issue, past, None, None, (), "missing")
    previous, crest = crests[index - 1 : index + 1]
    enclosed = tuple(troughs[bisect_right(troughs, previous) : bisect_left(troughs, crest)])
    if len(enclosed) != 1:
        return Case(issue, past, previous, crest, enclosed, "ambiguous")
    trough = enclosed[0]
    if trough + 5 < issue:
        kind = "underway"
    elif trough > issue:
        kind = "after"
    else:
        kind = "boundary"
    return Case(issue, past, previous, crest, enclosed, kind)


def prefix_check(pitch, issue, past, troughs):
    end = ceil(issue)
    start = end - 350
    prefix = pitch[start:end]
    available = [start + i for i in peaks(prefix)]
    if history(available, issue) != past:
        raise AssertionError(f"History changed after cutting samples at {issue}")
    confirmed = [start + i for i in peaks(-prefix) if start + i >= issue - 300]
    expected = troughs[bisect_left(troughs, issue - 300) : bisect_left(troughs, issue - 5)]
    if confirmed != expected:
        raise AssertionError(f"Confirmed troughs changed after the cut at {issue}")


def measure(pitch, lo, hi, opportunities):
    crests, troughs = peaks(pitch), peaks(-pitch)
    output = {}
    for identity, issue, outside_call in opportunities:
        if not outside_call:
            result = "role"
        elif not lo <= issue <= hi:
            result = "wear"
        else:
            result = history(crests, issue)
            if isinstance(result, tuple):
                prefix_check(pitch, issue, result, troughs)
                result = bracket(crests, troughs, issue, result)
        output[identity] = result
    return output


def tag_cases(pitch, lo, hi, starts, measure_cases):
    grid = range(0, len(pitch), 100)
    return {
        panel: {
            str(shift): measure_cases(
                pitch, lo, hi, ((identity, issue + shift, valid) for identity, issue, valid in base)
            )
            for shift in SHIFTS
        }
        for panel, base in (
            ("grid", [(issue, issue, True) for issue in grid]),
            ("calls", starts),
        )
    }


def counts(cases):
    tags = Counter(case.kind if isinstance(case, Case) else case for case in cases)
    return " ".join(f"{label}={tags[label]}" for label in CLASSES)


def summarize(tag, by_panel):
    issue_totals = []
    for panel, by_shift in by_panel.items():
        nominal = by_shift["0"]
        issued = {
            shift: {key for key, result in cases.items() if isinstance(result, Case)}
            for shift, cases in by_shift.items()
        }
        common = set.intersection(*issued.values())
        issue_totals.append(len(issued["0"]))
        for shift, cases in by_shift.items():
            exclusions = Counter(result for result in cases.values() if isinstance(result, str))
            print(
                f"{tag} {panel} shift={int(shift) / 10:+.1f}s issued={len(issued[shift])} "
                f"{counts(cases.values())} excluded={dict(sorted(exclusions.items()))}"
            )
            print(f"{tag} {panel} common shift={int(shift) / 10:+.1f}s n={len(common)} "
                  f"{counts(cases[key] for key in common)}")
        later = [case for case in nominal.values() if isinstance(case, Case) and case.crest is not None]
        known_before = sum(case.kind == "underway" for case in later)
        possible_before = known_before + sum(
            case.kind == "ambiguous"
            or (case.kind == "boundary" and case.troughs[0] < case.issue)
            for case in later
        )
        stable = [
            key for key in sorted(common)
            if nominal[key].kind == "underway" and all(
                cases[key].kind == "underway"
                and (cases[key].crest, cases[key].troughs) == (nominal[key].crest, nominal[key].troughs)
                for cases in by_shift.values()
            )
        ]
        pending = sum(case.previous is not None and case.previous + 5 >= case.issue for case in later)
        print(f"{tag} {panel} comparison later={len(later)}/{len(issued['0'])} "
              f"underway={known_before}/{len(issued['0'])} "
              f"before_bounds={known_before}..{possible_before}/{len(later)} "
              f"stable={len(stable)}/{len(common)} pending_previous={pending}")
        if panel == "calls":
            for key in sorted(issued["0"]):
                case = nominal[key]
                trough = case.troughs[0] if len(case.troughs) == 1 else None
                print(f"  S01 line={key} class={case.kind} stable={key in stable} "
                      f"offsets_s={offsets(case.issue, case.crest, trough)}")
        elif stable:
            case = nominal[stable[0]]
            print(f"  first stable grid_s={case.issue / 10:g} "
                  f"offsets_s={offsets(case.issue, case.crest, case.troughs[0])}")
    if tuple(issue_totals) != EXPECTED[tag]:
        raise AssertionError(f"Parent issue count did not reproduce for {tag}: {issue_totals}")


def offsets(issue, crest, trough):
    samples = (crest, trough, None if trough is None else trough + 5)
    return tuple(None if sample is None else round((sample - issue) / 10, 7) for sample in samples)


def write_cases(path, cases):
    def record(value):
        if isinstance(value, Case):
            return {
                **value._asdict(),
                "confirmation": [trough + 5 for trough in value.troughs],
                "offsets_s": offsets(value.issue, value.crest,
                                     value.troughs[0] if len(value.troughs) == 1 else None),
            }
        return {"exclusion": value}

    payload = {
        tag: {
            panel: {shift: {key: record(value) for key, value in rows.items()}
                    for shift, rows in by_shift.items()}
            for panel, by_shift in panels.items()
        }
        for tag, panels in cases.items()
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    calls = verified(args.data, CALLS)
    all_cases = {}
    for tag in VIEWS:
        pitch, lo, hi = acq(args.data, tag)
        all_cases[tag] = tag_cases(pitch, lo, hi, call_starts(calls, tag), measure)
        summarize(tag, all_cases[tag])
    if args.cases is not None:
        write_cases(args.cases, all_cases)


if __name__ == "__main__":
    main()
