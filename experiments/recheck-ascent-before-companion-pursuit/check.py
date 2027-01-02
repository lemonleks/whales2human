"""Rebuild nominal opportunities from separate joins and independently refit."""

import argparse
import calendar
import csv
import gzip
import hashlib
import io
import json
import math
import runpy
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PREFIX = "experiments/"
INPUTS = (
    ("tagged-course/norway/headings.csv.gz",
     "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"),
    ("dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
     "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
)
PAIRS = (
    ("2005-07-18", "sw05_199a", "sw05_199b"),
    ("2005-07-18", "sw05_199b", "sw05_199c"),
    ("2005-07-18", "sw05_199c", "sw05_199a"),
    ("2017-07-01", "sw17_182a", "sw17_182b"),
    ("2017-07-01", "sw17_182b", "sw17_182a"),
    ("2017-07-05", "sw17_186a", "sw17_186b"),
    ("2017-07-05", "sw17_186b", "sw17_186a"),
    ("2019-09-01", "sw19_244a", "sw19_245a"),
    ("2019-09-01", "sw19_245a", "sw19_244a"),
    ("2019-09-12", "sw19_255b", "sw19_255c"),
    ("2019-09-12", "sw19_255c", "sw19_255b"),
    ("2019-09-16", "sw19_259a", "sw19_259b"),
    ("2019-09-16", "sw19_259b", "sw19_259a"),
)
TAGS = {tag for _, a, b in PAIRS for tag in (a, b)}
M = 60_000


def read(index):
    name, digest = INPUTS[index]
    file = Path(PREFIX + name)
    data = file.read_bytes() if file.exists() else subprocess.run(
        ["git", "cat-file", "blob", f"{ROOT}:{file.as_posix()}"], check=True, capture_output=True
    ).stdout
    assert hashlib.sha256(data).hexdigest() == digest
    return csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8")))


def parse():
    minutes, raw = defaultdict(dict), defaultdict(list)
    for number, row in enumerate(read(0), 1):
        tag = row["tag"]
        if tag in TAGS:
            dt = datetime.fromisoformat(row["start_utc"])
            ms = 1000 * calendar.timegm(dt.timetuple()) + dt.microsecond // 1000
            assert ms not in minutes[tag]
            minutes[tag][ms] = (float(row["least_depth_m"] or "nan"),
                                row["session"] == "Baseline", row["sonar"] == "yes", number)
    for number, row in enumerate(read(1), 1):
        tag = row["ind"]
        if tag in TAGS:
            try:
                start = round(1000 * float(row["GMTtime"]))
                length = round(1000 * float(row["duration"]))
            except (OverflowError, ValueError):
                continue
            if length > 0:
                raw[tag, row["label"]].append((start, start + length, number))
    tracks = {}
    for key, pending in raw.items():
        merged = []
        current_start = current_end = -1
        components = []
        for start, end, number in sorted(pending):
            if start > current_end and components:
                merged.append((current_start, current_end, components))
                components = []
            if components:
                current_end = max(current_end, end)
            else:
                current_start, current_end = start, end
            components.append(number)
        if components:
            merged.append((current_start, current_end, components))
        tracks[key] = merged
    return minutes, tracks


def grid_start(origin, time):
    return origin + ((time - origin) // M) * M


def series(table, origin, lo, hi):
    return [table.get(time) for time in range(grid_start(origin, lo), hi, M)]


def dfeatures(depth):
    differences = [depth[i] - depth[i - 1] for i in (1, 2, 3)]
    return [depth[3], *differences, math.fsum(abs(v) for v in differences) / 3]


def acoustic_at(tracks, tag, cutoff):
    limit = cutoff - 480_000
    calls = [(s, e) for s, e, _ in tracks[tag, "BUZZ"] if s < cutoff and e >= limit]
    starts = [s for s, _ in calls if s >= limit]
    ends = [min(e, cutoff) for _, e in calls]
    elapsed = (cutoff - max(starts, default=limit)) / 1000

    def work(start):
        return sum(min(cutoff, e) - max(start, s) for s, e, _ in tracks[tag, "RC"]
                   if s < cutoff and e > start) / 1000

    return [sum(s >= cutoff - 120_000 for s in starts), len(starts), int(bool(starts)),
            elapsed, work(limit), work(max(ends, default=limit))]


def rebuild(minutes, tracks):
    rows, rejected = [], []
    for date, a, b in PAIRS:
        m_a, m_b = minutes[a], minutes[b]
        a_origin, b_origin = min(m_a), min(m_b)
        a_times = sorted(m_a)
        for t in sorted(m_b):
            key = [date, a, b, t]
            possible = [s + M for s in a_times if s + M <= t - 20_000]
            if not possible:
                rejected.append([*key, "no_completed_A"])
                continue
            c = possible[-1]
            if c <= t - 80_000:
                rejected.append([*key, "stale_A"])
                continue
            a_rows = series(m_a, a_origin, c - 4*M, c)
            b_rows = series(m_b, b_origin, t - 4*M, t)
            if (len(a_rows) != 4 or len(b_rows) != 4 or
                    any(r is None or not r[1] or r[2] or not math.isfinite(r[0]) or r[0] < 100
                        for r in a_rows + b_rows)):
                rejected.append([*key, "past_depth_or_session"])
                continue
            search = next((r for r in reversed(tracks[b, "RC"]) if r[0] < t), None)
            if search is None or t - search[0] < 15_000 or search[1] < t:
                rejected.append([*key, "not_in_search"])
                continue
            if any(s < t and e > search[0] for s, e, _ in tracks[b, "BUZZ"]):
                rejected.append([*key, "prior_B_buzz_during_search"])
                continue
            for table, origin in ((m_a, a_origin), (m_b, b_origin)):
                history = series(table, origin, t - 1_200_000, t)
                local = series(table, origin, t - 620_000, t + 120_000)
                if None in history or None in local:
                    rejected.append([*key, "minute_coverage"])
                    break
                if any(r[2] for r in history) or any(not r[1] or r[2] for r in local):
                    rejected.append([*key, "session_or_sonar"])
                    break
            else:
                follow = next((r for r in tracks[b, "BUZZ"] if t <= r[0] < t + 120_000), None)
                if search[1] >= t + 120_000:
                    category = "continues"
                    follow = None
                elif follow is None:
                    category = "other_end"
                else:
                    category = "pursuit" if -1000 <= follow[0] - search[1] <= 1000 else "other_buzz"
                d_a, d_b = [[r[0] for r in seq] for seq in (a_rows, b_rows)]
                f_a, f_b = dfeatures(d_a), dfeatures(d_b)
                gap = d_a[-1] - d_b[-1]
                phase = 2 * math.pi * ((c / 1000) % 86400) / 86400
                rising = f_a[2] <= -30 and f_a[3] <= -30
                rows.append({
                    "key": key, "a_end": c, "a_minute_rows": [r[3] for r in a_rows],
                    "b_minute_rows": [r[3] for r in b_rows], "rc_start": search[0],
                    "rc_end": search[1], "rc_rows": search[2],
                    "buzz_rows": None if follow is None else follow[2],
                    "buzz_start": None if follow is None else follow[0],
                    "category": category, "y": int(category == "pursuit"),
                    "cue": int(rising and f_a[1] > -30),
                    "x": [*f_a, *f_b, gap, abs(gap), (t-c)/1000,
                          *acoustic_at(tracks, a, c), *acoustic_at(tracks, b, t),
                          (t-search[0])/1000, math.sin(phase), math.cos(phase), int(rising)],
                })
    return rows, rejected


def row_weights(rows):
    dates = defaultdict(lambda: defaultdict(list))
    for index, r in enumerate(rows):
        date, a, b, _ = r["key"]
        dates[date][a, b].append(index)
    w = np.zeros(len(rows))
    for directions in dates.values():
        for indices in directions.values():
            w[indices] = 1 / len(dates) / len(directions) / len(indices)
    return w


def matrices(train, test, augmented):
    w = row_weights(train)
    train_x = np.array([r["x"] for r in train])
    test_x = np.array([r["x"] for r in test])

    def standardized(x, y):
        means = np.average(x, axis=0, weights=w)
        stdev = np.sqrt(np.average((x - means) ** 2, axis=0, weights=w))
        constant = np.max(x, axis=0) == np.min(x, axis=0)
        stdev[constant] = 1
        return np.where(constant, 0, (x - means) / stdev), np.where(constant, 0, (y - means) / stdev)

    x, z = standardized(train_x, test_x)
    square_cols = [1, 2, 3, 6, 7, 8, 25]
    a, b = standardized(x[:, square_cols] ** 2, z[:, square_cols] ** 2)
    x = np.column_stack((np.ones(len(x)), x, a))
    z = np.column_stack((np.ones(len(z)), z, b))
    if augmented:
        a, b = standardized(np.array([[r["cue"]] for r in train]), np.array([[r["cue"]] for r in test]))
        x, z = np.column_stack((x, a)), np.column_stack((z, b))
    return x, z, w


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -700, 700)))


def newton_fit(train, test, augmented):
    x, z, w = matrices(train, test, augmented)
    y = np.array([r["y"] for r in train])
    beta = np.zeros(x.shape[1])
    ridge = np.full(x.shape[1], .1)
    ridge[0] = 0
    for _ in range(100):
        p = sigmoid(x @ beta)
        score = x.T @ (w * (p - y)) + ridge * beta
        if max(abs(score)) < 1e-11:
            return np.clip(sigmoid(z @ beta), .01, .99)
        information = (x.T * (w * p * (1-p))) @ x + np.diag(ridge)
        step = np.linalg.solve(information, score)
        base = x @ beta
        old = w @ (np.logaddexp(0, base) - y * base) + np.dot(ridge, beta**2)/2
        for halve in range(24):
            proposal = beta - step / (2**halve)
            eta = x @ proposal
            new = w @ (np.logaddexp(0, eta) - y * eta) + np.dot(ridge, proposal**2)/2
            if new <= old + 1e-15:
                beta = proposal
                break
        else:
            raise AssertionError("Newton step failed")
    raise AssertionError("Newton optimization failed")


def synthetic():
    """Exercise scorer risk preservation and agreement/disagreement in planted prefixes."""
    api = runpy.run_path(str(Path(__file__).with_name("score.py")))
    m = api["MINUTE"]
    t = 1_800_000
    a, b = "sw05_199a", "sw05_199b"
    # Give both animals the same minute grid, then A's cue ends one minute before t.
    def track(depths, transform=None):
        values = {i*m: api["Minute"](800, True, False, i) for i in range(40)}
        for i, depth in zip(range(25, 29), depths):
            values[i*m] = api["Minute"](depth, True, False, i)
        events = {"RC": [api["Mark"](t-30_000, t+40_000, (1,))],
                  "BUZZ": [api["Mark"](t+40_000, t+42_000, (2,))]}
        if transform:
            transform(values, events)
        return api["Track"](values, events)
    fn = api["cases"]
    fn.__globals__["GROUPS"] = {"2005-07-18": ((a, b),)}

    def select(source_dep, mutation=None):
        rows, _ = fn({a: track(source_dep), b: track([800]*4, mutation)})
        return next(r for r in rows if r["key"][-1] == t)

    def modify_future_marks(_, events):
        events["RC"] = [api["Mark"](t-30_000, t+100_000, (1,))]
        events["BUZZ"] = [api["Mark"](t, t+2000, (3,))]

    def modify_future_depth(values, _):
        values[t] = api["Minute"](0, True, False, 30)
        values[t+m] = api["Minute"](1000, True, False, 31)

    rise = select([800, 800, 760, 720])
    altered = select([800, 800, 760, 720], modify_future_marks)
    depth = select([800, 800, 760, 720], modify_future_depth)
    continuing = select([840, 800, 760, 720])
    assert (rise["cue"], continuing["cue"]) == (1, 0)
    assert rise["x"] == altered["x"] == depth["x"]
    assert rise["y"] == depth["y"] == 1 and altered["y"] == 0
    # A negative additive onset adjustment changes a rising prediction and cannot
    # change any prediction if the case's rise flag is zero.
    p = .4
    modified = lambda case: 1 / (1 + math.exp(-(math.log(p/(1-p)) - case["cue"])))
    assert modified(rise) < p and abs(modified(continuing) - p) < 1e-12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    booked = json.loads(args.cases.read_text(encoding="utf-8"))
    rows, rejected = rebuild(*parse())
    expected = booked["primary"]
    assert rejected == expected["rejected"], Counter(r[-1] for r in rejected)
    assert len(rows) == len(expected["eligible"])
    for row, match in zip(rows, expected["eligible"]):
        assert all(match[k] == v for k, v in row.items() if k != "x"), row["key"]
        assert np.max(np.abs(np.array(row["x"]) - match["x"])) < 1e-9, row["key"]

    dates = sorted({r["key"][0] for r in rows})
    saved = {tuple(row["key"]): row for row in expected["predictions"]}
    independent = {}
    maximum = 0
    for day in dates:
        train = [r for r in rows if r["key"][0] != day]
        test = [r for r in rows if r["key"][0] == day]
        w = row_weights(test)
        models = [newton_fit(train, test, flag) for flag in (False, True)]
        for i, r in enumerate(test):
            match = saved[tuple(r["key"])]
            assert abs(w[i] - match["w"]) < 1e-12
            maximum = max(maximum, *(abs(p[i] - q) for p, q in zip(models, match["p"])))
        independent[day] = [
            math.fsum(-weight*math.log(p if row["y"] else 1-p) for weight, row, p in zip(w, test, model))
            for model in models
        ]
        np.testing.assert_allclose(independent[day], booked["summary"]["groups"][day]["log"], atol=1e-8, rtol=0)
    assert maximum < 1e-7
    output = np.mean(list(independent.values()), axis=0)
    synthetic()
    print(f"CHECK PASS cases={len(rows)} rejected={len(rejected)} dates={len(dates)}")
    print(f"independent log rival={output[0]:.8f} ascent={output[1]:.8f} max_prediction_diff={maximum:.3g}")
    print("synthetic rising/still and future-mutation guards PASS")


if __name__ == "__main__":
    main()
