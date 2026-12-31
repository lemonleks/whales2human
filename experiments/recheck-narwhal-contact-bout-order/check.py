"""Score the frozen within-bout ordering contrast in the two adult call tables."""
import argparse
import csv
import hashlib
import math
from collections import Counter
from datetime import datetime
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path

PINS = {
    "Eistla": "9883a3483c38788a9900b6fb3d5c0e9c7c2e32c1029e7b497f5a6484105fa973",
    "Thora": "1c40748e97ace42947a3523832bf44f3dd1639222a4edcad621546200e80dc0f",
}
OWN = {"contactCall", "pulsedCall", "mixedCall", "tonalCall"}


def read_bouts(path, pin):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != pin:
        raise ValueError(f"Wrong SHA-256 for {path.name}: {digest}")

    counts = Counter()
    bouts = []
    previous = last_onset = first = None
    with path.open(encoding="utf-8", newline="") as source:
        rows = csv.reader(source, delimiter="\t")
        next(rows)
        for row in rows:
            counts["rows"] += 1
            time = datetime.strptime(row[0].strip(), "%m/%d/%y %H:%M:%S")
            if first is None:
                first = time
            if previous is not None:
                step = (time - previous).total_seconds()
                if step <= 0:
                    raise ValueError(f"Nonincreasing timestamp in {path.name}")
                if step > 1:
                    counts["coverage_breaks"] += 1
                    counts["uncovered_seconds"] += int(step) - 1
                    last_onset = None
            previous = time
            labels = [label.strip() for label in row[2:] if label.strip() not in {"", "NaN"}]
            own = [label for label in labels if label in OWN]
            nonown = [label for label in labels if label not in OWN]
            counts.update(f"nonown:{label}" for label in nonown)
            counts["own_and_nonown_seconds"] += bool(own and nonown)
            if (time - first).total_seconds() < 600:
                counts["initial_own_labels"] += len(own)
                counts["initial_candidate_labels"] += own.count("contactCall")
                continue
            if len(own) > 1:
                last_onset = None
                counts["tied_seconds"] += 1
                counts["tied_own_labels"] += len(own)
                counts["tied_candidate_labels"] += own.count("contactCall")
                continue
            if not own:
                continue
            if last_onset is None or (time - last_onset).total_seconds() > 30:
                bouts.append([])
            depth = float(row[1].strip() or "NaN")
            bouts[-1].append((time, own[0] == "contactCall", depth))
            counts["scored_own_onsets"] += 1
            counts["scored_candidate_onsets"] += own[0] == "contactCall"
            last_onset = time
    return first, previous, counts, bouts


def distribution(edges, k):
    states = {(0, 0, 0): 1}
    remaining = len(edges)
    for eligible in edges:
        remaining -= 1
        extended = Counter()
        for (last, used, hits), weight in states.items():
            for label in (0, 1):
                total = used + label
                if total <= k <= total + remaining:
                    extended[label, total, hits + (eligible and last and label)] += weight
        states = extended
    counts = Counter()
    for (_, used, hits), weight in states.items():
        assert used == k
        counts[hits] += weight
    assert sum(counts.values()) == math.comb(len(edges), k)
    return counts


def convolve(left, right):
    result = Counter()
    for a, aw in left.items():
        for b, bw in right.items():
            result[a + b] += aw * bw
    return result


def quantile(counts, fraction):
    accumulated = 0
    target = sum(counts.values()) * fraction
    for hits, weight in sorted(counts.items()):
        accumulated += weight
        if accumulated >= target:
            return hits
    raise AssertionError("Quantile outside null support")


def pair_probability(n, k):
    return Fraction(k * (k - 1), n * (n - 1)) if n >= 2 else Fraction(0)


def self_test():
    for mask, k, wanted in [
        ([False, True, True, True], 2, {0: 3, 1: 3}),
        ([False, True, True, True], 4, {3: 1}),
        ([False, True, False, True, True], 3, None),
    ]:
        enumerated = Counter()
        for slots in combinations(range(len(mask)), k):
            chosen = set(slots)
            hits = sum(mask[i] and i - 1 in chosen and i in chosen for i in range(1, len(mask)))
            enumerated[hits] += 1
        assert distribution(mask, k) == enumerated
        if wanted is not None:
            assert enumerated == wanted
    print("Small exact distributions match enumeration.")


def score(name, bouts, writer):
    null = Counter({0: 1})
    total = Counter()
    expected = low_shift = high_shift = depth_expected = Fraction(0)
    bout_excesses = []
    for number, bout in enumerate(bouts, 1):
        flags = [False]
        k = sum(event[1] for event in bout)
        probability = pair_probability(len(bout), k)
        bands = Counter()
        band_candidates = Counter()
        for _, label, depth in bout:
            if math.isfinite(depth):
                band = depth < 20
                bands[band] += 1
                band_candidates[band] += label
        edges = hits = 0
        for left, right in pairwise(bout):
            seconds = int((right[0] - left[0]).total_seconds())
            hit = int(left[1] and right[1])
            strict = 2 <= seconds <= 9
            flags.append(strict)
            if strict:
                edges += 1
                hits += hit
                if math.isfinite(left[2]) and math.isfinite(right[2]) and (left[2] < 20) == (right[2] < 20):
                    band = left[2] < 20
                    total["depth_edges"] += 1
                    total["depth_hits"] += hit
                    depth_expected += pair_probability(bands[band], band_candidates[band])
            if seconds in {1, 10}:
                contribution = hit - probability
                low_shift += min(contribution, 0)
                high_shift += max(contribution, 0)
                total["endpoint_edges"] += 1
                total["endpoint_hits"] += hit
                total["endpoint_expected"] += probability
            if writer is not None:
                writer.writerow([
                    name, number, left[0].isoformat(), right[0].isoformat(), len(bout), k,
                    seconds, int(left[1]), int(right[1]), int(strict), hit, str(probability),
                ])
        local = distribution(flags, k)
        null = convolve(null, local)
        if len(local) > 1:
            total["informative_bouts"] += 1
            total["edges_in_informative_bouts"] += edges
        total["primary_edges"] += edges
        total["observed"] += hits
        expected += edges * probability
        bout_excesses.append((hits - edges * probability, number))
    assert Fraction(sum(hits * weight for hits, weight in null.items()), sum(null.values())) == expected
    observed = total["observed"]
    edges = total["primary_edges"]
    excess = observed - expected
    p_value = Fraction(sum(weight for hits, weight in null.items() if hits >= observed), sum(null.values()))
    q_low = quantile(null, Fraction(1, 40))
    q_high = quantile(null, Fraction(39, 40))
    omissions = [(excess - value, number) for value, number in bout_excesses]
    omit_min, omit_min_bout = min(omissions, default=(Fraction(0), 0))
    omit_max, omit_max_bout = max(omissions, default=(Fraction(0), 0))
    endpoint_min, endpoint_max = excess + low_shift, excess + high_shift
    points = float(100 * excess / edges) if edges else math.nan
    print(f"{name}: {observed}/{edges} vs {float(expected):.6f} expected, {points:+.3f} pp, "
          f"p={float(p_value):.8g}, null 95% [{q_low}, {q_high}]")
    print(f"  {len(bouts)} bouts, {total['informative_bouts']} informative, "
          f"{total['edges_in_informative_bouts']} edges in informative bouts")
    print(f"  leave-one-bout excess [{float(omit_min):+.6f}, {float(omit_max):+.6f}] "
          f"(bouts {omit_min_bout}, {omit_max_bout})")
    print(f"  endpoint excess bound [{float(endpoint_min):+.6f}, {float(endpoint_max):+.6f}] "
          f"from {total['endpoint_edges']} ambiguous edges")
    print(f"  inclusive proxy: {observed + total['endpoint_hits']}/{edges + total['endpoint_edges']} "
          f"vs {float(expected + total['endpoint_expected']):.6f} expected")
    print(f"  within depth bands: {total['depth_hits']}/{total['depth_edges']} "
          f"vs {float(depth_expected):.6f} expected")
    enough = total["informative_bouts"] >= 3
    passes = enough and excess > 0 and p_value <= Fraction(1, 20) and omit_min > 0 and endpoint_min > 0
    return enough, passes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, help="Optional off-tree case table")
    args = parser.parse_args()
    self_test()
    if args.evidence is not None:
        with args.evidence.open("x", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow([
                "deployment", "bout", "start", "next_start", "bout_n", "bout_k",
                "gap_s", "first_candidate", "next_candidate", "primary", "observed_pair", "expected_pair",
            ])
            run(args.inputs, writer)
    else:
        run(args.inputs, None)


def run(inputs, writer):
    scores = []
    for name, pin in PINS.items():
        first, last, counts, bouts = read_bouts(inputs / f"{name}_FS.txt", pin)
        print(f"{name} coverage: {first.isoformat()} through {last.isoformat()}")
        print("  " + ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
        scores.append(score(name, bouts, writer))
    if not all(enough for enough, _ in scores):
        print("Decision: inconclusive on bout coverage.")
    elif all(passes for _, passes in scores):
        print("Decision: consistent annotated ordering support.")
    else:
        print("Decision: consistency criterion failed.")


if __name__ == "__main__":
    main()
