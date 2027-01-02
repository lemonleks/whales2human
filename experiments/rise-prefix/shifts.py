"""Reapply eligibility at displaced times, including the nominal first-click grid."""
from collections import defaultdict
from fractions import Fraction
from math import ceil
from pathlib import Path
from statistics import mean, median
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rise


def grid(tr, slots, shift):
    tick = np.array([i+600*shift for i, _ in slots])
    valid = (tick-300 >= tr.on*10) & (tick+300 < len(tr.z))
    times = tick[valid]
    past = tr.z[times[:, None]-np.arange(0, 301, 10)]
    mask = (past.min(1) >= 10) & (past.max(1) <= 400) & (np.ptp(past, axis=1) <= 2)
    last = -600
    for pos in np.flatnonzero(valid)[mask]:
        j = int(tick[pos])
        if j-last < 600 or not tr.covered((j-300)/10, j/10):
            continue
        last = j
        if not tr.covered(j/10, (j+300)/10):
            continue
        side, _ = rise.crossing(tr.z, j)
        pred = rise.prefix(tr.z, j) >= .5
        yield slots[pos][1], side, int(pred)


def metrics(events):
    days = defaultdict(list)
    for tag, cases in events.items():
        n = len(cases)
        hits = sum(int(pred == (side == 1)) for _, side, pred in cases)
        rises = sum(side == 1 for _, side, _ in cases)
        days[tag[:-1]].append((Fraction(hits, n), Fraction(rises, n)))
    avg = [mean(mean(row[k] for row in v) for v in days.values()) for k in range(2)]
    return len(days), len(events), sum(map(len, events.values())), avg[0]+avg[1]-1, avg[1]


def main(root):
    data = defaultdict(dict)
    for full, tag, tr, calls, bad, _ in rise.inputs(root):
        slots = sorted((ceil(float(m["TsTo"])*10)-1, line) for line, m in calls.items()
                       if m["Tag"] == tag and line not in bad and m["Focal"]
                       and float(m["Focal"]) == 0 and float(m["nClicks"]) >= 3)
        # Start spacing before follow-up. All positions beyond the pressure
        # array's last possible follow-up can never displace a usable row.
        for offset in range(-60, 61):
            chosen = list(grid(tr, slots, offset))
            if chosen:
                data[offset][full] = chosen
    expected = [line.split() for line in Path(__file__).with_name("reissue.txt").read_text().splitlines()
                if line.startswith("start ")]
    assert sorted((r[1], int(r[2]), int(r[4]), int(r[6])) for r in expected) == sorted(
        (tag, *item) for tag, group in data[0].items() for item in group)
    scores = {k: metrics(v) for k, v in data.items()}
    assert len(scores) == 121
    _, _, _, gain, rate = scores[0]
    for offset, (dates, tags, size, g, r) in sorted(scores.items()):
        print("shift", offset, dates, tags, size, rise.fmt([g, r]))
    for full in (False, True):
        for sign in (-1, 1, 0):
            selected = [(n, g, r) for k, (d, t, n, g, r) in scores.items()
                        if k and (not sign or sign*k > 0) and d == 6 and (not full or t == 10)]
            print("ten-tags", full, "direction", sign, "schedules", len(selected))
            if selected:
                sizes, gains, rates = zip(*selected)
                print("size", min(sizes), max(sizes), "median gain, rise",
                      rise.fmt([median(gains), median(rates)]), "at least observed",
                      sum(g >= gain for g in gains), sum(r >= rate for r in rates))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
