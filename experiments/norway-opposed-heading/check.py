"""Independent sweep and exact directional aggregation for the frozen comparison."""

import math
import runpy
from collections import Counter, defaultdict, deque
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


protocol = runpy.run_path(str(Path(__file__).with_name("score.py")))


def angle_to(a, b):
    raw = (Decimal(a) - Decimal(b)) % 360
    return min((raw - 360, raw, raw + 360), key=lambda x: (abs(x), x))


def vote(delta, low, high):
    if low <= abs(delta) <= high:
        return 1 if delta > 0 else -1
    return 0


def independent(data, group, shift, offset):
    date, voting, extra, start, guard = group
    begin = protocol["tick"](f"{date}T{start}")
    day_rows = [item for tag in voting + extra for item in data[tag].items()]
    end = min((t for t, r in day_rows if r["session"] != "Baseline"), default=math.inf)
    blocked = [(t - 600, t + 36_600) for t, r in day_rows if r["sonar"] == "yes"]
    def complete(rows, clock):
        result = {}
        for t, row in rows.items():
            when = t + clock
            if when < begin or when + 600 > end or any(a < when < b for a, b in blocked):
                continue
            values = [Decimal(row[field] or "NaN") for field in
                      ("heading_deg", "pitch_deg", "least_depth_m")]
            if row["usable"] in ("yes", "care") and all(v.is_finite() for v in values):
                if -60 <= values[1] <= 60 and values[2] > 100:
                    result[t] = values[0]
        return result

    cases = {}
    adjustment = Decimal(offset) / 10
    for recipient in voting:
        own = complete(data[recipient], 0)
        for donor in (tag for tag in voting if tag != recipient):
            other = complete(data[donor], shift or 0)
            queue = deque(sorted(data[donor]))
            anchor = None
            for t in sorted(data[recipient]):
                key = (donor, recipient, t)
                limit = t - (guard if shift is None else shift)
                while queue and queue[0] + 600 <= limit:
                    anchor = queue.popleft()
                history = range(t - 2400, t + 1, 600)
                if not set(history) <= own.keys():
                    cases[key] = ("recipient",)
                elif (anchor is None or anchor + 1200 <= limit or
                      not set(range(anchor - 1800, anchor + 1, 600)) <= other.keys()):
                    cases[key] = ("donor",)
                else:
                    current = own[t - 600]
                    earlier = vote(angle_to(own[t - 2400], current), 15, 150)
                    teammate = vote(angle_to(other[anchor] + adjustment, current), 15, 150)
                    if earlier * teammate != -1:
                        cases[key] = ("no_opposition",)
                        continue
                    old = vote(angle_to(other[anchor - 1800] + adjustment, current), 15, 150)
                    actual = vote(angle_to(own[t], current), Decimal("0.2"), Decimal("179.7"))
                    cases[key] = ("scored", anchor, actual * teammate, actual * old)
    return cases


def independent_means(cases):
    values = defaultdict(Counter)
    for key, value in cases.items():
        if value[0] == "scored":
            values[key[:2]][value[2:]] += 1
    if not values:
        return None, None
    return tuple(sum(Fraction(sum(pair[i] * n for pair, n in counts.items()),
                              sum(counts.values())) for counts in values.values()) /
                 len(values) for i in range(2))


def main():
    data = protocol["load"]()
    first_two = []
    for group in protocol["GROUPS"]:
        date, _, _, _, guard = group
        diagnostic = date == "2019-09-16"
        for shift, offset in protocol["scenarios"](guard, diagnostic):
            first = protocol["score_group"](data, group, shift, offset)
            second = independent(data, group, shift, offset)
            if first != second:
                raise ValueError(f"case disagreement for {date}, {shift}, {offset}")
            counts, _, _, real, placebo = protocol["summarize"](first)
            independent_real, independent_placebo = independent_means(second)
            if real is not None:
                if not (math.isclose(real, independent_real, abs_tol=1e-15) and
                        math.isclose(placebo, independent_placebo, abs_tol=1e-15)):
                    raise ValueError(f"mean disagreement for {date}, {shift}, {offset}")
            for (_, _, t), case in second.items():
                if case[0] == "scored":
                    latest_end = case[1] + 600 + (guard if shift is None else shift)
                    if latest_end > t:
                        raise ValueError("donor interval reaches into the outcome")
            if shift is None and offset == 0:
                print(f"{date}: {counts['scored']} disagreements")
                if not diagnostic and independent_real is not None:
                    first_two.append((independent_real, independent_placebo))
    if len(first_two) == 2:
        real, placebo = (float(sum(values) / 2) for values in zip(*first_two))
        print(f"Equal-day nominal {real:+.6f} vs {placebo:+.6f}, difference {real-placebo:+.6f}")
    print("Independent sweep agrees on every case and score")


if __name__ == "__main__":
    main()
