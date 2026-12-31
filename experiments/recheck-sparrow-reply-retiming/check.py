"""Independent interval and count replay from source row locators and private cases."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

FILES = (
    ("labelled_vocalization_data.csv", "e1eb57d11f3228fe4f7f8d478d9edd61e08d95f5fa4cb385f4e0c5c3200f9648"),
    ("experimental_conditions.csv", "1666c028d45c3227299cbeb5141b4d2f4e221e7dcfd19b26f5a34d30828cd649"),
)
SHIFT = {"real": 0, "solo": 0, "minus10ms": -10_000, "plus10ms": 10_000}
TIMES = (300_000, 5_000_000)


def read(path, separator=","):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=separator))


def timestamp(value):
    exact = Decimal(value) * 1_000_000
    assert exact == int(exact)
    return int(exact)


def load(folder):
    for filename, digest in FILES:
        assert sha256((folder / filename).read_bytes()).hexdigest() == digest
    keys = {
        fields[f"partname_{phase}"].strip(): (int(fields["session"]), phase)
        for fields in read(folder / FILES[1][0])
        for phase in ("pre", "exp", "post")
    }
    invalid = set()
    by_block = defaultdict(lambda: defaultdict(dict))
    locators = {}
    for line, row in enumerate(read(folder / FILES[0][0]), 2):
        block = keys[row["part"].strip()]
        first, last = timestamp(row["onset"]), timestamp(row["offset"])
        bird = row["id"]
        if not 0 <= first < last <= 900_000_000 or not bird.strip() or (
            block[1] == "exp" and row["phase"] != "F2F"
        ):
            invalid.add(block)
            continue
        label = first, last, row["type"]
        if label not in by_block[block][bird]:
            by_block[block][bird][label] = line
            locators[line] = block, bird, label
    for block in invalid:
        by_block.pop(block, None)
    trees = {key: {bird: sorted(series) for bird, series in block.items()} for key, block in by_block.items()}
    return trees, locators


def quiet(series, lower, upper):
    return all(start > upper or end <= lower for start, end, _ in series)


def history(series, end):
    earlier = [start for start, _, kind in series if kind == "call" and start < end]
    if len(earlier) < 3:
        return None
    first, second, third = earlier[-3:]
    return end - third, third - second, second - first


def features(a, b, start, subject_history):
    return (
        *subject_history,
        sum(start - 5_000_000 <= t < start for t, _, _ in a),
        sum(start - 5_000_000 <= t < start for t, _, _ in b),
    )


def control_distance(a, b, start, end, actual):
    if start < 5_000_000 or end > 895_000_000:
        return None
    if not quiet(a, start - 300_000, end) or not quiet(b, start - 10_000, end):
        return None
    candidate = history(b, end)
    if candidate is None:
        return None
    sham = features(a, b, start, candidate)
    tolerances = [max(Fraction(100_000), Fraction(x, 5)) for x in actual[:3]] + [1, 1]
    discrepancy = [Fraction(abs(x - y), tolerance) for x, y, tolerance in zip(actual, sham, tolerances)]
    return sum(discrepancy) if max(discrepancy) <= 1 else None


def selected(a, b, start, end, features_at_end, sign):
    ranks = []
    for ticks in range(100, 601):
        displacement = sign * ticks * 50_000
        candidate = end + displacement
        error = control_distance(a, b, start + displacement, candidate, features_at_end)
        if error is not None:
            ranks.append((error, abs(displacement), candidate))
    return min(ranks)[2] if ranks else None


def count(b, end, duration):
    return sum(kind == "call" and end < start <= end + duration for start, _, kind in b)


def decode(row):
    return (
        row["variant"], int(row["session"]), row["A"], row["B"],
        row["phase"], int(row["cue_csv_line"])
    )


def compare(root, cases_path, exclusions_path):
    blocks, locators = load(root)
    cases = {decode(row): row for row in read(cases_path, "\t")}
    missed = {decode(row): row for row in read(exclusions_path, "\t")}
    assert not (cases.keys() & missed.keys())
    reviewed, scanned = set(), Counter()
    delta = defaultdict(list)
    attrition = defaultdict(Counter)
    for variant, shift in SHIFT.items():
        for (session, phase), middle in blocks.items():
            if phase != "exp" or len(middle) != 2 or min(
                sum(kind == "call" for _, _, kind in records) for records in middle.values()
            ) < 10:
                continue
            pair = sorted(middle)
            for a, b in (pair, pair[::-1]):
                car = [(u + shift, t + shift, k) for u, t, k in middle[a]]
                marks = {
                    mark: line for line, (block, bird, mark) in locators.items()
                    if (block, bird) == ((session, "exp"), a)
                }
                for scored_phase in ("pre", "post") if variant == "solo" else ("exp",):
                    dst = blocks.get((session, scored_phase), {})
                    if variant == "solo" and list(dst) != [b]:
                        continue
                    response = dst[b]
                    for u, t, kind in car:
                        if kind != "call":
                            continue
                        line = marks[(u - shift, t - shift, kind)]
                        key = (variant, session, a, b, scored_phase, line)
                        reviewed.add(key)
                        row = cases.get(key)
                        if row is None:
                            reason = missed[key]["reason"]
                            assert int(missed[key]["end_us"]) == t
                        if variant == "real" and t + TIMES[0] <= 900_000_000:
                            bucket = "matched" if row is not None else reason
                            attrition[bucket]["anchors"] += 1
                            attrition[bucket]["with_early_start"] += bool(count(response, t, TIMES[0]))
                        if u < 5_000_000 or t > 895_000_000:
                            assert row is None and reason == "edge", key
                            continue
                        if not quiet([mark for mark in car if mark != (u, t, kind)], u - 300_000, t):
                            assert row is None and reason == "cue_competing_A", key
                            continue
                        if not quiet(response, u - 10_000, t):
                            assert row is None and reason == "cue_already_B", key
                            continue
                        earlier = history(response, t)
                        if earlier is None:
                            assert row is None and reason == "cue_no_history", key
                            continue
                        fx = features(car, response, u, earlier)
                        if line % 13 == 0:
                            left, right = [selected(car, response, u, t, fx, sign) for sign in (-1, 1)]
                            scanned[variant] += 1
                            if row is None:
                                assert reason == (
                                    "no_shams" if left is None and right is None
                                    else "no_before" if left is None else "no_after" if right is None else None
                                ), key
                            else:
                                assert (left, right) == (int(row["before_end_us"]), int(row["after_end_us"])), key
                        if row is None:
                            assert reason in {"no_shams", "no_before", "no_after"}, key
                            continue
                        s0, s1 = [int(row[f"{side}_end_us"]) for side in ("before", "after")]
                        assert int(row["real_end_us"]) == t
                        for sham, side in ((s0, -1), (s1, 1)):
                            displacement = sham - t
                            assert 5_000_000 <= side * displacement <= 30_000_000 and displacement % 50_000 == 0
                            assert control_distance(car, response, u + displacement, sham, fx) is not None, key
                        observed = tuple(
                            count(response, end, horizon) for horizon in TIMES for end in (t, s0, s1)
                        )
                        expected = tuple(
                            int(row[f"{window}_{clock}"])
                            for window in ("early", "late") for clock in ("real", "before", "after")
                        )
                        assert observed == expected, key
                        early, late = (Fraction(2 * observed[k] - observed[k + 1] - observed[k + 2], 2)
                                       for k in (0, 3))
                        delta[variant].append(((tuple(pair), session, (a, b), scored_phase), early, late,
                                               Fraction(row["weight"])))
    assert reviewed == cases.keys() | missed.keys()
    for variant in SHIFT:
        print(f"REBUILT {variant} matched={len(delta[variant])} exhaustive_match_searches={scanned[variant]}")
    print(f"REBUILT all matched={len(cases)} excluded={len(missed)}")
    for stage, totals in sorted(attrition.items()):
        print(f"POST HOC ATTRITION {stage} early={totals['with_early_start']}/{totals['anchors']}")
    return delta


def aggregate(rows, omit=None):
    kept = [row for row in rows if omit not in row[0][0]]
    levels = [{key[:n] for key, *_ in kept} for n in range(1, 5)]
    parent_counts = [Counter(x[:-1] for x in level) for level in levels]
    leaf_counts = Counter(key for key, *_ in kept)
    score = [Fraction(), Fraction()]
    total = Fraction()
    for key, early, late, weight in kept:
        divisor = leaf_counts[key]
        for n, count in enumerate(parent_counts):
            divisor *= count[key[:n]]
        reconstructed = Fraction(1, divisor)
        if omit is None:
            assert weight == reconstructed
        score[0] += early * reconstructed
        score[1] += late * reconstructed
        total += reconstructed
    assert total == bool(kept)
    return len(kept), score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--failures", type=Path, required=True)
    args = parser.parse_args()
    for variant, rows in compare(args.input_dir, args.cases, args.failures).items():
        count_rows, (early, late) = aggregate(rows)
        print(f"RECOUNT {variant} anchors={count_rows} E={float(early):+.6f} L={float(late):+.6f}")
        if variant != "solo":
            for bird in sorted({bird for key, *_ in rows for bird in key[0]}):
                n, (e, l) = aggregate(rows, bird)
                print(f"RECOUNT {variant} omit={bird} anchors={n} E={float(e):+.6f} L={float(l):+.6f}")
    print("INDEPENDENT CHECK PASS")


if __name__ == "__main__":
    main()
