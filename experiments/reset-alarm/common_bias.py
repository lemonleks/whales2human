"""T-5391. Post hoc common error stress, outside the original protocol."""

import argparse
import csv
import io
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from statistics import median

LIMIT, RADIUS, TARGET = F(3, 2), F(1, 4), F(9, 4)
STEPS = (-TARGET, -LIMIT, LIMIT, TARGET)
OUTCOMES = ("true_clear", "false_alarm", "defer_in",
            "true_alarm", "false_clear", "defer_out")


def classify(readings, radius):
    """Return the closed interval and the action, without access to truth."""
    m = median(readings)
    lo, hi = m - radius, m + radius
    if -LIMIT <= lo and hi <= LIMIT:
        action = "clear"
    elif hi < -LIMIT or lo > LIMIT:
        action = "alarm"
    else:
        action = "defer"
    return lo, hi, action


def outcome(a, action):
    if action == "defer":
        return "defer_in" if abs(a) <= LIMIT else "defer_out"
    correct = (abs(a) <= LIMIT) == (action == "clear")
    return ("true_" if correct else "false_") + action


def grid(denominator, bound=F(2)):
    for a, k in product(STEPS, range(-2 * denominator, 2 * denominator + 1)):
        b = F(k, denominator)
        if abs(b) <= bound:
            yield a, b


def stress(a, b, extra):
    w = a + b
    lo, hi, action = classify((w, w, w), RADIUS + extra)
    return dict(A=a, b=b, w=w, radius=RADIUS + extra, lo=lo, hi=hi,
                decision=action, outcome=outcome(a, action))


def contract():
    """Published §3 complete triples. Preserve multiplicity by construction."""
    errors = (-RADIUS, F(0), RADIUS)
    for n in (0, 5, 6, 7, 8, 9, 10):
        for sign in ((1, -1) if n else (1,)):
            a = F(sign * n, 4)
            for idx, e1, e2, bad in product(range(3), errors, errors,
                                            (F(0), a, -a, a - 1, a + 1)):
                readings = [a + e1, a + e2]
                readings.insert(idx, bad)
                action = classify(readings, RADIUS)[2]
                yield a, outcome(a, action)


def summary(scope, rule, observations):
    counts = Counter()
    targets = hits = 0
    for a, label in observations:
        counts[label] += 1
        if abs(a) == TARGET:
            targets += 1
            hits += label == "true_alarm"
    total = sum(counts.values())
    return dict(scope=scope, rule=rule, total=total,
                **{name: counts[name] for name in OUTCOMES},
                decisions=total - counts["defer_in"] - counts["defer_out"],
                errors=counts["false_clear"] + counts["false_alarm"],
                hits=hits, targets=targets)


def runs():
    for scope, den, bound in (("grid", 16, F(2)), ("contract_slice", 16, RADIUS),
                              ("bounded_half", 16, F(1, 2)), ("fine", 32, F(2))):
        for rule in ("base", "expanded", "fixed"):
            if rule == "fixed" and scope not in ("bounded_half", "grid"):
                continue
            rows = []
            for a, b in grid(den, bound):
                extra = {"base": F(0), "expanded": abs(b), "fixed": bound}[rule]
                rows.append(dict(rule=rule, **stress(a, b, extra)))
            yield scope, rule, rows


def minima(rows, denominator=16):
    """Keep ties and the previous point approaching each error from zero."""
    lookup = {(r["rule"], r["A"], r["b"]): r for r in rows}
    for rule in ("base", "expanded"):
        for a in STEPS:
            for error in ("false_clear", "false_alarm"):
                bad = [r for r in rows if r["rule"] == rule and r["A"] == a
                       and r["outcome"] == error]
                if not bad:
                    continue
                first = min(abs(r["b"]) for r in bad)
                for r in bad:
                    if abs(r["b"]) == first:
                        sign = 1 if r["b"] > 0 else -1
                        prev = lookup[rule, a, r["b"] - sign * F(1, denominator)]
                        yield dict(rule=rule, A=a, error=error, min_abs_b=first,
                                   sign_b="+" if sign > 0 else "-", b=r["b"],
                                   w=r["w"], lo=r["lo"], hi=r["hi"],
                                   decision=r["decision"], previous_b=prev["b"],
                                   previous_lo=prev["lo"], previous_hi=prev["hi"],
                                   previous_decision=prev["decision"])


def calculate():
    totals = [summary("section3", "base", contract())]
    primary = []
    for scope, rule, rows in runs():
        totals.append(summary(scope, rule, ((r["A"], r["outcome"]) for r in rows)))
        if scope == "grid" and rule != "fixed":
            primary.extend(rows)
    return primary, list(minima(primary)), totals


def csv_bytes(rows):
    """Emit canonical ASCII, comma separated, LF terminated, even on Windows."""
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="write only bias.csv to standard output")
    args = parser.parse_args()
    primary, examples, totals = calculate()
    if args.csv:
        sys.stdout.buffer.write(csv_bytes(examples))
        return
    print(f"{len(primary)} classifications, {len(examples)} signed thresholds")
    for r in examples:
        print("A={A} {error} at b={b}, [{lo}, {hi}]. At b={previous_b} {previous_decision}".format(**r))
    for s in totals:
        print(s["scope"], s["rule"], "n", s["total"], "decisions", s["decisions"],
              "false clear", s["false_clear"], "false alarm", s["false_alarm"],
              "defer", s["total"] - s["decisions"], "target hits", f'{s["hits"]}/{s["targets"]}')


if __name__ == "__main__":
    main()
