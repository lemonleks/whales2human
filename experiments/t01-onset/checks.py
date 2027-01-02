"""Post hoc limits and preplanned positive/negative pipeline checks."""

import sys
from collections import defaultdict
from pathlib import Path
from math import floor, ceil

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402
import numpy as np  # noqa: E402


def examples():
    # The five-sample median lags a ramp by two ticks. The first
    # positive 1 s increment can begin nine ticks before the ramp.
    t = 900
    k = np.arange(3000)
    for lag, expected in ((30, True), (60.7, True), (60.8, False), (250, False)):
        tr = s.Trace(2 + np.maximum(k - t - round(lag * 10), 0) / 10, np.zeros(len(k)))
        assert tr.status(t - 4, t, True, True) is None
        assert tr.event[t] == expected
    descending = 2 + np.maximum(k - t + 50, 0) / 10
    assert s.Trace(descending, np.zeros(len(k))).status(t - 4, t, True, True) == "speed"
    broken = np.full(len(k), 2.0)
    broken[t + 1800] = np.nan
    assert s.Trace(broken, np.zeros(len(k))).status(t - 4, t, True, True) == "followup"
    broken[t + 1800 :] = 2
    broken[t + 1801] = np.nan
    assert s.Trace(broken, np.zeros(len(k))).status(t - 4, t, True, True) is None
    # A target that hits 30 m exactly at the end of follow-up.
    for offset in (0, 1):
        depth = np.full(len(k), 2.0)
        depth[t + 600 : t + 701] = 2 + np.arange(101) / 10
        depth[t + 701 :] = 12.0
        depth[t + 1800 + offset :] = 30.0
        assert s.after(depth)[t] == (offset == 0)
    print("synthetic: start, flat, 60 s and 120 s limits, motion, coverage passed")


def listed(root, traces):
    # Drop every acoustic check but B's four gaps. A restored call on A
    # alone cannot change this list of possible local B decision times.
    masks = {b: np.zeros((2, len(tr.d)), bool) for b, tr in traces.items()}
    prefixes = fast_rows = slow_rows = 0
    for r in s.rows(root / "S01/sperm-whale-dialogues.csv"):
        b = r["REC"][2:6]
        if b not in masks or int(r["nClicks"]) < 5:
            continue
        gaps = [s.D(r[f"ICI{i}"]) for i in range(1, 5)]
        if min(gaps) < s.D(".015"):
            continue
        prefixes += 1
        fifth = s.D(r["TsTo"]) + sum(gaps) - (s.D("7446.3355") if b == "133a" else 0)
        tick = floor(10 * fifth)
        if 0 <= tick < masks[b].shape[1]:
            slow = sum(gaps) >= s.D(".5")
            masks[b][int(slow), tick] = True
            tr = traces[b]
            if (
                tr.complete(tick - 604, tick + 1800)
                and tr.d[tick - 50 : tick + 1].max() <= 10
                and tr.speed[tick] < 0.2
            ):
                slow_rows += int(slow)
                fast_rows += int(not slow)
    print("prefixes", prefixes, "eligible rows F/S", fast_rows, slow_rows)
    print("listed B: tag ticks positive_ticks fast_max slow_max union_max pair_bound")
    total = np.zeros(6, dtype=int)
    for b, tr in traces.items():
        valid, yes = tr.scan(True)
        fast, slow = masks[b] & valid
        both = fast | slow
        f, g, u = map(s.pack, (fast, slow, both))
        result = [both.sum(), (both & yes).sum(), f, g, u, min(f, g, u // 2)]
        print(b, *result)
        total += result
    print("total", *total)


def overlap(traces, extra):
    offsets = defaultdict(list)
    for r in s.rows(s.LINKS):
        if r["table"] != "dialogues":
            continue
        i, j = r["tag"][2:], r["other_tag"][2:]
        delta = s.D(r["other_tag_later_s"])
        delta += (int(i == "133a") - int(j == "133a")) * s.D("7446.3355")
        offsets[i, j].append(delta * 10)
        offsets[j, i].append(-delta * 10)
    print("margin_s", extra, "B ticks positives decisions positive_max pairs discordant_bound")
    total = np.zeros(6, dtype=int)
    for b, tr in traces.items():
        valid, yes = tr.scan(True)
        t = np.flatnonzero(valid)
        permitted = np.zeros(len(t), bool)
        for (i, j), delta in offsets.items():
            if i != b:
                continue
            bad = traces[j].bad
            allowed = np.flatnonzero(bad[605:] == bad[:-605]) + 604
            lo, hi = floor(min(delta)) - 10 * extra, ceil(max(delta)) + 10 * extra
            permitted |= allowed.searchsorted(t + lo) < allowed.searchsorted(t + hi, "right")
        valid[t[~permitted]] = False
        m, p = s.pack(valid), s.pack(valid & yes)
        values = [valid.sum(), (valid & yes).sum(), m, p, m // 2, min(m // 2, p)]
        total += values
        print(b, *values)
    print("total", *total)


def plant(calls, traces):
    for i, j in [(1350, 1501), (2157, 2442), (2180, 2468), (2210, 2498)]:
        b, u, t, fast = calls[j]
        tr = traces[b]
        assert tr.status(u, t, True, True) is None
        flags = []
        for slope in (0.0, 1.0):
            p = tr.raw.copy()
            p[t + 1 : t + 1801] = p[t] + slope * np.maximum(np.arange(1, 1801) - 300, 0) / 10
            copy = s.Trace(p, tr.pitch)
            assert copy.status(u, t, True, True) is None
            assert np.array_equal(tr.d[: t + 1], copy.d[: t + 1])
            flags.append(int(copy.event[t]))
        assert flags == [0, 1]
        print("flat/planted", i, j, *flags)


if __name__ == "__main__":
    s.check_tables()
    examples()
    root = Path(sys.argv[1])
    traces = {tag: s.trace(root, tag) for tag in s.TAGS}
    calls, _ = s.openings(root)
    plant(calls, traces)
    listed(root, traces)
    for margin in (1, 60):
        overlap(traces, margin)
