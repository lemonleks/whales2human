"""Replay the frozen opposing-heading comparison using integer tenths."""

import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import subprocess
from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from statistics import mean


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
TABLE = "experiments/tagged-course/norway/headings.csv.gz"
DIGEST = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
MINUTE = 600
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
GROUPS = (
    ("2005-07-18", ("sw05_199a", "sw05_199b", "sw05_199c"), (), "20:14:00", 130),
    ("2019-09-12", ("sw19_255b", "sw19_255c"), ("sw19_255d",), "09:04:18", 130),
    ("2019-09-16", ("sw19_259a", "sw19_259b"), (), "10:58:47", 1500),
)


def tick(value):
    stamp = datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    if stamp.microsecond % 100_000:
        raise ValueError("timestamp is finer than one tenth of a second")
    elapsed = stamp - EPOCH
    return (elapsed.days * 86_400 + elapsed.seconds) * 10 + elapsed.microseconds // 100_000


def number(value):
    return float(value) if value else math.nan


def load():
    raw = subprocess.check_output(["git", "show", f"{BASE}:{TABLE}"])
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("input hash mismatch")
    tags = {}
    for row in csv.DictReader(gzip.decompress(raw).decode("utf-8").splitlines()):
        seconds = tick(row["start_utc"])
        tag = tags.setdefault(row["tag"], {})
        if seconds in tag:
            raise ValueError("duplicate tag timestamp")
        tag[seconds] = row
    return tags


def prepare(tags, group, donor, shift):
    date, voting, extra, start, _ = group
    begin = tick(f"{date}T{start}")
    records = [(t, r) for tag in voting + extra for t, r in tags[tag].items()]
    first_trial = min((t for t, r in records if r["session"] != "Baseline"),
                      default=math.inf)
    sonar = sorted(t for t, r in records if r["sonar"] == "yes")
    usable = {}
    for tag in voting:
        usable[tag] = {}
        for t, row in tags[tag].items():
            checked_time = t + shift if tag == donor else t
            if checked_time < begin or checked_time + MINUTE > first_trial:
                continue
            # A mark blocks its minute and the following sixty minutes.
            previous_mark = bisect_left(sonar, checked_time + MINUTE) - 1
            if previous_mark >= 0 and checked_time < sonar[previous_mark] + 61 * MINUTE:
                continue
            heading, pitch, depth = map(number, (row["heading_deg"],
                                                  row["pitch_deg"],
                                                  row["least_depth_m"]))
            if (row["usable"] in {"yes", "care"} and
                    all(map(math.isfinite, (heading, pitch, depth))) and
                    depth > 100 and abs(pitch) <= 60):
                usable[tag][t] = int(Decimal(row["heading_deg"]) * 10)
    return usable


def difference(target, current):
    return (target - current + 1800) % 3600 - 1800


def sign(value):
    return (value > 0) - (value < 0)


def target_sign(target, current):
    delta = difference(target, current)
    return sign(delta) if 150 <= abs(delta) <= 1500 else 0


def score_group(tags, group, shift, offset=0):
    _, voting, _, _, guard = group
    cases = {}
    for donor, recipient in itertools.permutations(voting, 2):
        usable = prepare(tags, group, donor, shift or 0)
        a, b = usable[donor], usable[recipient]
        times = sorted(tags[donor])
        for t in sorted(tags[recipient]):
            key = (donor, recipient, t)
            if any(t - n * MINUTE not in b for n in range(5)):
                cases[key] = ("recipient",)
                continue
            limit = t - guard if shift is None else t - shift
            index = bisect_right(times, limit - MINUTE) - 1
            if (index < 0 or limit - times[index] - MINUTE >= MINUTE or
                    any(times[index] - n * MINUTE not in a for n in range(4))):
                cases[key] = ("donor",)
                continue
            anchor = times[index]
            latest = b[t - MINUTE]
            own = target_sign(b[t - 4 * MINUTE], latest)
            real = target_sign(a[anchor] + offset, latest)
            if not real or real != -own:
                cases[key] = ("no_opposition",)
                continue
            old = target_sign(a[anchor - 3 * MINUTE] + offset, latest)
            turn = difference(b[t], latest)
            outcome = sign(turn) if 2 <= abs(turn) < 1798 else 0
            cases[key] = ("scored", anchor, real * outcome, old * outcome)
    return cases


def summarize(cases):
    counts = Counter(case[0] for case in cases.values())
    scored = [case for case in cases.values() if case[0] == "scored"]
    directed = {}
    for (donor, recipient, _), case in cases.items():
        if case[0] == "scored":
            directed.setdefault((donor, recipient), []).append(case[2:])
    means = [tuple(map(mean, zip(*items))) for items in directed.values()]
    real, control = tuple(map(mean, zip(*means))) if means else (None, None)
    return counts, Counter(case[2] for case in scored), Counter(case[3] for case in scored), real, control


def scenarios(guard, diagnostic):
    offsets = (0, -80, 80) if diagnostic else (0,)
    for shift in (None, -guard, 0, guard):
        for offset in offsets:
            yield shift, offset


def render(tags, cases_out=False):
    primary = []
    for group in GROUPS:
        day, _, _, _, guard = group
        print(day)
        nominal = None
        for shift, offset in scenarios(guard, day == "2019-09-16"):
            cases = score_group(tags, group, shift, offset)
            counts, real_outcomes, placebo_outcomes, real, control = summarize(cases)
            keys = {key for key, val in cases.items() if val[0] == "scored"}
            if shift is None and offset == 0:
                nominal = keys
            switched = len(keys ^ nominal) if nominal is not None else None
            label = f"  shift={shift} offset={offset} counts={dict(counts)} keys_changed={switched}"
            print(label)
            if real is not None:
                print(f"  real (+/-/0) {real_outcomes[1]}/{real_outcomes[-1]}/{real_outcomes[0]}"
                      f" placebo (+/-/0) {placebo_outcomes[1]}/{placebo_outcomes[-1]}/{placebo_outcomes[0]}"
                      f" score {real:+.6f} vs {control:+.6f} difference {real-control:+.6f}")
            if shift is None and offset == 0:
                for donor, recipient in sorted({key[:2] for key in keys}):
                    arm = {key: cases[key] for key in keys if key[:2] == (donor, recipient)}
                    _, _, _, arm_real, arm_control = summarize(arm)
                    print(f"  {donor}>{recipient}: {len(arm)}, {arm_real:+.6f} vs {arm_control:+.6f}")
            if cases_out and shift is None and offset == 0:
                for key, case in sorted(cases.items()):
                    if case[0] != "scored" or case[2] <= 0 or case[3] >= case[2]:
                        print(json.dumps([key, case]))
            if day != "2019-09-16":
                primary.append((shift, counts["scored"], real, control))
    for shift, count, real, control in primary:
        if count < 10:
            print("VERDICT insufficient support")
            break
        if real is None or control is None:
            raise ValueError("scores unavailable despite support")
    else:
        passes = all(real >= 0.20 and real > control for _, _, real, control in primary)
        print("VERDICT local candidate" if passes else "VERDICT failed benchmark")
    base = [(real, control) for shift, _, real, control in primary
            if shift is None and real is not None]
    if len(base) == 2:
        real, control = map(mean, zip(*base))
        print(f"Equal-day nominal {real:+.6f} vs {control:+.6f}, difference {real-control:+.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true", help="print nominal exclusions and misses")
    render(load(), parser.parse_args().cases)
