"""Private, offline pre-check of simultaneous coverage. Python 3.10+."""
import csv
from itertools import combinations
import json
import re
import sys

HEADER = "group,deployment,device,wearer,stream,start_ms,end_ms,error_ms"
STREAMS = ("attached", "audio", "motion")


def union(runs):
    spans = []
    for a, b in sorted(runs):
        if a >= b:
            continue
        if spans and a <= spans[-1][1]:
            spans[-1] = (spans[-1][0], max(spans[-1][1], b))
        else:
            spans.append((a, b))
    return spans


def intersect(left, right):
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = left[i]
        c, d = right[j]
        if max(a, c) < min(b, d):
            yield max(a, c), min(b, d)
        if b <= d:
            i += 1
        if d <= b:
            j += 1


def summarize(source):
    reader = csv.reader(source, strict=True)
    if next(reader, None) != HEADER.split(","):
        raise ValueError
    groups = {}
    unknown = trimmed = 0
    for group, dep, device, wearer, stream, start, end, error in reader:
        if not all(re.fullmatch(r"[A-Za-z0-9_-]+", k) for k in (group, dep)):
            raise ValueError
        if not all(k == "?" or re.fullmatch(r"[A-Za-z0-9_-]+", k)
                   for k in (device, wearer)) or stream not in STREAMS:
            raise ValueError
        a, b = int(start), int(end)
        if a >= b or (error != "?" and int(error) < 0):
            raise ValueError
        deployments = groups.setdefault(group, {})
        key, runs = deployments.setdefault(dep, ((device, wearer), {s: [] for s in STREAMS}))
        if key != (device, wearer):
            raise ValueError
        if "?" in (device, wearer, error):
            unknown += 1
            continue
        pad = int(error)
        if a + pad >= b - pad:
            trimmed += 1
            continue
        runs[stream].append((a + pad, b - pad))
    if not groups:
        raise ValueError

    total = pair_sum = longest = supported = incomplete = 0
    for deployments in groups.values():
        ready = []
        for key, runs in deployments.values():
            if not all(runs.values()):
                incomplete += 1
                continue
            usable = union(runs["attached"])
            for stream in ("audio", "motion"):
                usable = list(intersect(usable, union(runs[stream])))
            if usable:
                ready.append((key, usable))
        overlaps = []
        for ((dev1, w1), first), ((dev2, w2), second) in combinations(ready, 2):
            if dev1 == dev2 or w1 == w2:
                continue
            for a, b in intersect(first, second):
                overlaps.append((a, b))
                longest = max(longest, b - a)
                pair_sum += b - a
        supported += bool(overlaps)
        total += sum(b - a for a, b in union(overlaps))
    return dict(groups=len(groups), groups_with_overlap=supported,
                unknown_rows=unknown, eroded_rows=trimmed, incomplete_deployments=incomplete,
                summed_pair_ms=pair_sum, any_pair_ms=total, longest_fixed_pair_ms=longest)


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            sys.exit("Usage: python3 -I coverage.py private.csv")
        with open(sys.argv[1], encoding="utf-8-sig", newline="") as src:
            print(json.dumps(summarize(src), sort_keys=True))
    except (ValueError, OSError, csv.Error):
        sys.exit("Input rejected. Check header, keys, stream, intervals and clock bounds.")
