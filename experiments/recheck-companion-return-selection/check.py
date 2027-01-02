"""Recount issues by event stream and controls by independent rank counts."""
from bisect import bisect_left
from calendar import timegm
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import runpy
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path("experiments/recheck-companion-return-selection")
MANIFEST = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/up-together/dives.csv"
COHORTS = (
    ("March", "2007-03-27 21:50:00", "2007-03-30 00:00:00",
     (4400837, 4405841, 4405843, 4405963)),
    ("April", "2007-04-03 01:41:00", "2007-04-10 06:00:00",
     (4400829, 4405883, 4405910, 4405922)),
)


def seconds(text):
    return timegm(datetime.strptime(text.replace("T", " ").rstrip("Z"),
                                    "%Y-%m-%d %H:%M:%S").timetuple())


def source_rows():
    by_tag = defaultdict(list)
    raw = subprocess.run(["git", "show", MANIFEST], check=True, capture_output=True).stdout
    assert sha256(raw).hexdigest() == "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
    parsed = list(csv.reader(raw.decode("utf-8").splitlines()))
    assert parsed[0] == ["whale", "leaves", "turns", "back", "deepest_m"] and len(parsed) == 2107
    for tag, start, _, end, _ in parsed[1:]:
        by_tag[int(tag)].append((seconds(start), seconds(end)))
    return {tag: sorted(spans) for tag, spans in by_tag.items()}


def cases_from_events(data, cohort, omit=None, block=None, shift=None):
    _, low, high, tags = cohort
    low, high = seconds(low), seconds(high)
    rows = {}
    for tag in tags:
        if tag == omit:
            continue
        offset = shift[1] if shift and shift[0] == tag else 0
        for index, (begin, end) in enumerate(data[tag], 1):
            rows[tag, index] = (begin + offset, end + offset)
    events = sorted((moment, event_type, key)
                    for key, span in rows.items()
                    for moment, event_type in zip(span, (1, 0)))
    underway = {}
    finished = defaultdict(list)

    def loc(key):
        return f"{key[0]}:{key[1]}"

    def duration(key):
        a, z = rows[key]
        return z - a

    for t, category, key in events:
        b, idx = key
        b_prev = (b, idx - 1)
        if category == 0:
            finished[b].append(key)
            underway.pop(b)
            continue
        underway[b] = key
        if not low <= t < high or b_prev not in rows or rows[b_prev][1] >= t:
            continue
        order = sorted((a for a in underway.values()
                        if a[0] != b and (block is None or {b, a[0]} != block)
                        and t - rows[a][0] >= 300),
                       key=lambda a: (-rows[a][0], a[0]))
        if len(order) < 2:
            continue
        b_gap = t - rows[b_prev][1]
        options = []
        for h in reversed(finished[b]):
            h_prev = (b, h[1] - 1)
            h_start, h_end = rows[h]
            if h_start < t - 43200:
                break
            if h_prev in rows and h_end < t and rows[h_prev][1] < h_start:
                d = abs(h_start - rows[h_prev][1] - b_gap) + abs(duration(h_prev) - duration(b_prev))
                options.append((d, -h_start, h))
                if len(options) == 8:
                    break
        if len(options) < 3:
            continue
        b_hist = [x[2] for x in sorted(options)[:3]]
        own = t + median([duration(h) for h in b_hist])
        proxies, ends, peers = [], [], []
        for a in order:
            a_tag, a_idx = a
            s, end = rows[a]
            a_prev = (a_tag, a_idx - 1)
            if a_prev not in rows or rows[a_prev][1] >= s:
                continue
            a_lo, b_lo = rows[a_prev][1], rows[b_prev][1]
            if all(a_lo + d < t and s + d > b_lo for d in range(-120, 121)):
                category = "overlap"
            elif s <= b_lo - 120 or a_lo >= t + 120:
                category = "disjoint"
            else:
                continue
            earlier = sorted((h for h in finished[a_tag]
                              if rows[h][0] >= s - 43200 and rows[h][1] < s),
                             key=lambda h: rows[h][0])[-5:]
            a_hist = [h for h in earlier if duration(h) > t - s]
            if len(a_hist) < 2:
                continue
            values = [s + duration(h) for h in a_hist]
            f4 = int(2 * (own + median(values)))
            proxies.append(values)
            ends.append(end)
            peers.append([loc(a), s, category, f4, [loc(h) for h in a_hist]])
        if len(peers) < 2 or peers[0][0] != loc(order[0]):
            continue
        target = rows[key][1]
        ranked = sorted((abs(end - target), i) for i, end in enumerate(ends))
        q = ranked[0][1]
        tied = ranked[0][0] == ranked[1][0]
        choices = rank_counts(proxies, target)
        errors = [abs(4 * target - peer[3]) for peer in peers]
        prefix = [loc(key), t, 4 * own, [loc(h) for h in b_hist], peers]
        assert sum(choices) == prod(map(len, proxies))
        yield {
            "prefix": prefix, "B_return": target, "A_returns": ends, "P_index0": 0,
            "Q_index0": q, "Q_distance_tied": tied,
            "errors4": [4 * abs(target - own), errors[0], errors[q]],
            "control_error4_num": sum(n * error for n, error in zip(choices, errors)),
            "control_tuples": sum(choices), "control_candidate_wins": choices,
        }


def rank_counts(replacements, target):
    # Fix one candidate's endpoint, then multiply each rival's losing choices.
    ranks = [sorted((abs(end - target), i) for end in ends)
             for i, ends in enumerate(replacements)]
    return [
        sum(prod(len(other) - bisect_left(other, key) for j, other in enumerate(ranks) if i != j)
            for key in own)
        for i, own in enumerate(ranks)
    ]


def recount(data):
    for cohort in COHORTS:
        name, _, _, tags = cohort
        yield name, list(cases_from_events(data, cohort))
        if name == "March":
            yield "March_omit_4405963", list(cases_from_events(data, cohort, omit=4405963))
            yield "March_omit_pair", list(cases_from_events(data, cohort, block={4405841, 4405963}))
        for tag in tags:
            for delta in (-120, 120):
                yield f"{name}_shift_{tag}_{delta:+d}", list(cases_from_events(data, cohort,
                                                                             shift=(tag, delta)))


def tag(row):
    return int(row["prefix"][0].split(":")[0])


def confirm_rows(actual, data):
    count = 0
    for name, cases in recount(data):
        sizes = Counter(map(tag, cases))
        for row in cases:
            row["scenario"] = name
            row["case_weight_den"] = len(sizes) * sizes[tag(row)]
        expected = {row["prefix"][0]: row for row in actual.pop(name)}
        observed = {row["prefix"][0]: row for row in cases}
        assert len(observed) == len(cases) and observed == expected, f"case mismatch in {name}"
        count += 1
        if cases:
            observed = sum(Fraction(r["errors4"][1] - r["errors4"][2],
                                    240 * r["case_weight_den"]) for r in cases)
            control = sum(Fraction(r["errors4"][1] * r["control_tuples"] - r["control_error4_num"],
                                   240 * r["case_weight_den"] * r["control_tuples"]) for r in cases)
            print(f"{name} independently checked {len(cases)} cases D={float(observed):+.6f} "
                  f"control_D={float(control):+.6f}")
        else:
            print(f"{name} independently checked 0 cases D=undefined control_D=undefined")
    assert not actual
    return count


def cutoffs_and_examples():
    module = runpy.run_path(str(ROOT / "score.py"))
    records = module["read"]()
    dive = module["Dive"]
    replace = module["replace"]
    checked, changed = 0, 0
    for panel in module["PANELS"]:
        tags = panel[3]
        _, issues = module["collect"](records, panel, None, frozenset(), None)
        for issue in issues:
            b = issue.receiver
            t = b.start
            # Change only ends unavailable at issue, remove all future starts.
            prefix = {
                tag: tuple(replace(row, end=t + 1) if row.end > t else row
                           for row in records[tag] if row.start <= t)
                for tag in tags
            }
            starts = {tag: [row.start for row in rows] for tag, rows in prefix.items()}
            reissued = module["issue_at"](prefix, starts, tags, b, frozenset(), Counter())
            assert module["prefix_payload"](reissued) == module["prefix_payload"](issue)
            changed += module["score"](reissued)[0] != module["score"](issue)[0]
            checked += 1
    assert checked == 73 and changed > 0
    t = 2000
    first_a = dive(2, 3, 1700, 2800)
    second_a = dive(3, 3, 1670, 2500)
    first_history = (dive(2, 1, 0, 500), dive(2, 2, 600, 1300))
    second_history = (dive(3, 1, 0, 800), dive(3, 2, 850, 1580))
    first = module["Candidate"](first_a, first_history, "disjoint", 9200)
    second = module["Candidate"](second_a, second_history, "disjoint", 9470)
    b = dive(1, 4, t, 2500)
    example = module["Issue"](b, (), 9200, (first, second))
    assert module["score"](example) == (1, False, 800, 800, 530, 2390, 4, (1, 3))
    assert rank_counts([[2200, 2400], [2470, 2400]], 2500) == [1, 3]
    equal_history = (dive(3, 1, 0, 530), second_history[1])
    equal_peer = replace(second, forecast4=9200, history=equal_history)
    agreement = replace(example, candidates=(first, equal_peer))
    assert module["score"](agreement) == (1, False, 800, 800, 800, 3200, 4, (3, 1))
    print(f"Prefix invariance checked on {checked} issues; Q changed on {changed}. "
          "Two planned examples and exact four-tuple control passed.")


def main():
    with TemporaryDirectory() as tmp:
        destination = Path(tmp) / "candidate-cases.jsonl"
        scored = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "score.py"), "--cases",
                                 str(destination)], check=True, text=True, capture_output=True)
        actual = {line.split()[0]: [] for line in scored.stdout.splitlines()
                  if " signature=" in line}
        for line in destination.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            actual[row["scenario"]].append(row)

        checked = confirm_rows(actual, source_rows())
    assert checked == 20
    cutoffs_and_examples()
    print("PASS: 20 scenarios agree case by case.")


if __name__ == "__main__":
    main()
