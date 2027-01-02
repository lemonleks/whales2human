"""Recount S23 cases using indexed windows and first-passage times."""

import csv
import hashlib
import json
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import groupby
from pathlib import Path

ACTIVE = ("SON 05", "LFAS", "MFAS", "LFAS-DS")
SHAM = "Control approach"
SOUND = (*ACTIVE, SHAM, "Killer whale sound PB", "Noise control PB")


def first_passage(depths, start, first, last):
    deep = min((i for i in range(first, last + 1) if depths[i] >= start + 100),
               default=last + 1)
    return int(any(max(depths[i - 1], depths[i]) <= 100
                   for i in range(first + 1, deep)))


def features(depth):
    a, b, c = depth
    if all(d is not None for d in depth) and c > 100 and c - a >= 30 and a <= b <= c:
        return c, (c - a) / 2
    return None


def recount_tag(tag, data):
    minutes, labels, depths = zip(*data)
    minute_count = len(minutes)
    first_intervention = next((i for i, label in enumerate(labels) if label in SOUND), minute_count)
    windows = {}
    for i in range(4, minute_count - 20):
        if minutes[i + 20] - minutes[i - 4] == 24:
            windows[i] = features(depths[i - 4:i - 1])
    ends = {}
    pool = []
    for i, signature in windows.items():
        if signature is None or None in depths[i + 1:i + 21]:
            continue
        ends[i] = [first_passage(depths, signature[0], i + lo, i + hi)
                   for lo, hi in ((1, 20), (2, 19))]
        if i + 20 < first_intervention and set(labels[i - 4:i + 21]) == {"Baseline"}:
            pool.append(i)
    cases = []
    for i, label in enumerate(labels):
        if label not in (*ACTIVE, SHAM):
            continue
        adjacent = i > 0 and minutes[i] - minutes[i - 1] == 1
        if adjacent and labels[i - 1] == label:
            continue
        case = dict(tag=tag, minute=minutes[i], label=label, earlier_intervention=first_intervention < i)
        if not adjacent:
            case["status"] = "unobservable_start"
        elif (i < 4 or minutes[i] - minutes[i - 4] != 4
              or len(set(labels[i - 4:i])) != 1):
            case["status"] = "prehistory"
        elif (signature := features(depths[i - 4:i - 1])) is None:
            case["status"] = "descent"
        elif i not in ends or [label for label, _ in groupby(x.casefold() for x in labels[i:i + 21])] not in (
                [label.casefold()], [label.casefold(), "post " + label.casefold()]):
            case["status"] = "followup"
        else:
            candidates = [j for j in pool if abs(signature[0] - windows[j][0]) <= 50
                          and abs(signature[1] - windows[j][1]) <= 15]
            matches = []
            last_end = float("-inf")
            for j in candidates:
                if minutes[j] - 4 > last_end:
                    matches.append([minutes[j], ends[j]])
                    last_end = minutes[j] + 20
            case.update(status="scored" if len(matches) >= 3 else "reference",
                        outcomes=ends[i], references=matches)
        cases.append(case)
    return cases, len(pool)


def campaign_summary(scored):
    results = {}
    for year in sorted({case["tag"][2:4] for case in scored}):
        for arm, labels in (("active", ACTIVE), ("sham", (SHAM,))):
            this_arm = [c for c in scored if c["tag"][2:4] == year and c["label"] in labels]
            tags = {case["tag"] for case in this_arm}
            if not tags:
                continue
            values = [Fraction(0), Fraction(0)]
            for tag in tags:
                these = [c for c in this_arm if c["tag"] == tag]
                weight = Fraction(1, len(tags) * len(these))
                for case in these:
                    for k in range(2):
                        ref = case["references"]
                        values[k] += weight * (case["outcomes"][k] - Fraction(
                            sum(outcome[k] for _, outcome in ref), len(ref)))
            results[f"{year}-{arm}"] = [str(value) for value in values]
    return results


def main():
    raw = Path(sys.argv[1]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
    observed = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    grouped = {}
    for row in csv.DictReader(raw.decode("utf-8").splitlines()):
        time = Fraction(row["sfromtot"])
        minute = round(time / 60)
        assert abs(time - minute * 60) <= Fraction(1, 100)
        text = row["depth"].strip()
        value = Decimal(text) if text not in {"NA", ""} else None
        depth = value if value is not None and value.is_finite() and value >= 0 else None
        grouped.setdefault(row["tagid"].strip(), []).append((minute, row["experiment"].strip(), depth))
    cases, pools = [], {}
    for tag, data in sorted(grouped.items()):
        assert len({row[0] for row in data}) == len(data)
        tag_cases, pools[tag] = recount_tag(tag, sorted(data))
        cases += tag_cases
    assert cases == observed["cases"]
    assert pools == observed["pools"]
    scored = [case for case in cases if case["status"] == "scored"]
    means = campaign_summary(scored)
    assert means == observed["campaign_means"]
    paired = [key[:2] for key in sorted(means) if key.endswith("-active") and key[:2] + "-sham" in means]
    assert paired == observed["paired_years"]
    verdict = "contrast unavailable"
    if len(paired) >= 2:
        active, sham = ([tuple(map(Fraction, means[year + "-" + arm])) for year in paired]
                        for arm in ("active", "sham"))
        main = [a[0] - s[0] for a, s in zip(active, sham)]
        if (sum(a[0] for a in active) > 0 and 5 * sum(main) >= len(paired)
                and sum(main) > max(main) and sum(a[1] - s[1] for a, s in zip(active, sham)) > 0):
            verdict = "direction supported"
        else:
            verdict = "direction unsupported"
    assert verdict == observed["verdict"]
    for arm, labels in (("active", ACTIVE), ("sham", (SHAM,))):
        phase = [c for c in cases if c["label"] in labels]
        print(arm, len(phase), dict(sorted(Counter(c["status"] for c in phase).items())))
    print(f"Independent check agrees on {len(cases)} candidates, {len(scored)} scored, "
          f"{len(paired)} paired campaigns: {verdict}")


if __name__ == "__main__":
    main()
