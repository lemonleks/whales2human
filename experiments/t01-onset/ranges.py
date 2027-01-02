"""Exploratory upper limit if sound on BOTH original tags were recovered."""

import argparse
from collections import defaultdict
import csv
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402


def offsets():
    pairs = defaultdict(list)
    for r in s.rows(s.LINKS):
        if r["table"] != "dialogues":
            continue
        i, j = r["tag"][2:], r["other_tag"][2:]
        delta = s.D(r["other_tag_later_s"])
        delta += (int(i == "133a") - int(j == "133a")) * s.D("7446.3355")
        pairs[i, j].append(delta * 10)
        pairs[j, i].append(-delta * 10)
    return {k: (floor(min(v)), ceil(max(v))) for k, v in pairs.items()}


def screens(tr):
    # No preselection by whether a descent actually followed.
    valid = np.zeros(len(tr.d), bool)
    bad = np.cumsum(np.r_[0, ~np.isfinite(tr.pitch)])
    valid[604:] = (tr.bad[605:] == tr.bad[:-605]) & (bad[605:] == bad[544:-61])
    a = np.flatnonzero(valid)
    b = np.flatnonzero(valid & tr.scan(True)[0])
    pitch = sliding_window_view(tr.pitch, 10)
    return a, b[pitch[b - 9].mean(axis=1) > -5]


def intervals(ticks):
    if len(ticks):
        for run in np.split(ticks, np.flatnonzero(np.diff(ticks) > 1) + 1):
            yield run[0], run[-1]


def upper(traces, screens_by_tag, margin, writer):
    print(
        "margin_s",
        margin,
        "B ticks positive_ticks decisions positive_max pairs discordant_bound",
    )
    daily = defaultdict(lambda: np.zeros(6, dtype=int))
    count = 0
    bounds = offsets()
    for b, tr in traces.items():
        t = screens_by_tag[b][1]
        possible = np.zeros(len(tr.d), dtype=bool)
        for (i, a), (left, right) in bounds.items():
            if i != b:
                continue
            lo, hi = left - margin * 10, right + margin * 10
            a_ticks = screens_by_tag[a][0]
            use = t[
                a_ticks.searchsorted(t + lo) < a_ticks.searchsorted(t + hi, "right")
            ]
            possible[use] = True
            if writer is not None:
                for start, stop in intervals(use):
                    writer.writerow([b, a, start, stop, lo, hi])
                    count += 1
        positive = possible & tr.event
        n, p = s.pack(possible), s.pack(positive)
        v = [possible.sum(), positive.sum(), n, p, n // 2, min(n // 2, p)]
        daily[b[:3]] += v
        print(b, *v)
    total = sum(daily.values())
    print("total", *total)
    day = max(daily, key=lambda k: daily[k][4])
    print("without", day, *(total - daily[day]))
    if writer is not None:
        print("ordered pair ranges", count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--ranges", type=Path, required=True)
    args = parser.parse_args()
    s.check_tables()
    traces = {name: s.trace(args.root, name) for name in s.TAGS}
    valid = {name: screens(tr) for name, tr in traces.items()}
    # Check containment of the four original decisions.
    calls, _ = s.openings(args.root)
    for i, j in [(1350, 1501), (2157, 2442), (2180, 2468), (2210, 2498)]:
        a, _, x, _ = calls[i]
        b, _, y, _ = calls[j]
        assert x in valid[a][0] and y in valid[b][1]
        lo, hi = offsets()[b, a]
        assert lo - 10 <= x - y <= hi + 10
    with args.ranges.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["B", "A", "B_first_tick", "B_last_tick", "A_minus_B_lo", "A_minus_B_hi"]
        )
        upper(traces, valid, 1, writer)
    upper(traces, valid, 60, None)


if __name__ == "__main__":
    main()
