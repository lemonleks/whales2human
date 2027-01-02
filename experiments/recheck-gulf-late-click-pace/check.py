"""Recount T-2730 with time buckets and exact rational weights."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import runpy

IO = runpy.run_path(str(Path(__file__).with_name("score.py")))
OFFSETS = (0, -24000, -16000, -8000, 8000, 16000, 24000)


class Buckets:
    def __init__(self, items):
        self.values = defaultdict(list)
        for time, key in items:
            self.values[time // 4000].append((time, key))

    def gate(self, time, width=2000):
        lo, hi = time - width, time + width
        for cell in range(lo // 4000, hi // 4000 + 1):
            yield from ((t, k) for t, k in self.values[cell] if lo <= t <= hi)


def recount_stretch(tracks, detector, resets):
    signals = Buckets((t, None) for t in detector)
    paths = Buckets(
        item for track, data in tracks.items() for index, (time, delay) in enumerate(data)
        for item in ((time, (track, index, False)), (time + delay, (track, index, True)))
    )
    candidates = []
    for name, data in tracks.items():
        for index, ((a, da), (b, _), (c, dc)) in enumerate(zip(data, data[1:], data[2:]), 1):
            if not 1 < index < len(data)-2 or not (2000 <= a and c < 299998000):
                continue
            first, second = b-a, c-b
            if any(not 250000 <= gap <= 2500000 for gap in (first, second)):
                continue
            if Fraction(first, second) < Fraction(4, 5) or Fraction(first, second) > Fraction(5, 4):
                continue
            if any(a-2000 <= reset <= c+2000 for reset in resets):
                continue
            early = [list(signals.gate(t)) for t in (a, b, c)]
            if (len(early[0]), len(early[2])) != (1, 1) or len(early[1]) > 1:
                continue
            middle_late = (name, index, True)
            if any(
                {key for _, key in paths.gate(t)} - {(name, j, False), middle_late}
                for t, j in zip((a, b, c), (index-1, index, index+1))
            ):
                continue
            lag = round(Fraction(da) + Fraction(first*(dc-da), c-a))
            centers = tuple(b + lag + d for d in OFFSETS)
            earliest = min(centers) - 2000
            latest = max(centers) + 2000
            if earliest - b <= 92000 or latest >= c - 2000:
                continue
            if Fraction(earliest - a - 2000, first) < Fraction(5, 4):
                continue
            if any({key for _, key in paths.gate(t)} - {middle_late} for t in centers):
                continue
            detections = [list(signals.gate(t)) for t in centers]
            if any(len(hits) > 1 for hits in detections):
                continue
            candidates.append((
                c, a, b, name, index, bool(early[1]), tuple(v[0][0] if v else None for v in detections)
            ))
    end = -4001
    for c, a, b, name, index, middle, hits in sorted(candidates):
        if a - end > 4000:
            yield name, index, a, b, c, middle, hits
            end = c


def tally(accepted, middle):
    hierarchy = defaultdict(lambda: defaultdict(list))
    pooled = Counter()
    for (date, stretch), rows in accepted.items():
        for _, _, _, _, _, has_early, hits in rows:
            if has_early == middle:
                observations = tuple(v is not None for v in hits)
                hierarchy[date][stretch].append(observations)
                pooled.update({i: int(item) for i, item in enumerate(observations)})
    dates = len(hierarchy)
    stretches = sum(map(len, hierarchy.values()))
    n = sum(len(rows) for table in hierarchy.values() for rows in table.values())
    target = Fraction()
    control = Fraction()
    for yearly in hierarchy.values():
        for rows in yearly.values():
            weight = Fraction(1, dates * len(yearly) * len(rows))
            target += sum(v[0] for v in rows) * weight
            control += sum(sum(v[1:]) for v in rows) * weight / 6
    return n, dates, stretches, tuple(pooled[i] for i in range(7)), target, control


def compare_cases(path, accepted):
    expected = set()
    with path.open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            expected.add((
                row["utc_date"], row["stretch"], row["line"], int(row["middle_index"]),
                int(row["a_us"]), int(row["b_us"]), int(row["c_us"]), bool(row["b_hit_us"]),
                tuple(int(row[f"hit_{off}_us"]) if row[f"hit_{off}_us"] else None for off in OFFSETS)
            ))
    rebuilt = {(date, stretch, *case) for (date, stretch), rows in accepted.items() for case in rows}
    if expected != rebuilt:
        raise ValueError(f"case disagreement: primary only={len(expected-rebuilt)} recount only={len(rebuilt-expected)}")
    print(f"exact private case agreement: {len(rebuilt)} rows")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare-cases", type=Path)
    parser.add_argument("--compare-stretch-cases", type=Path)
    args = parser.parse_args()
    kept, _ = IO["archive_inventory"]()
    lines, detections, jumps, malformed = IO["read_lists"](kept)
    accepted = {
        (date, stretch): list(recount_stretch(lines[stretch], detections[stretch], jumps[stretch]))
        for stretch, date in kept.items() if stretch not in malformed and lines[stretch]
    }
    repeated = {
        name for name in kept
        if any(n > 1 for n in Counter(t for track in lines[name].values() for t, _ in track).values())
    }
    print(f"CHECK_PASS repeated-within-stretch={len(repeated)}")
    if args.compare_cases:
        compare_cases(args.compare_cases, accepted)
    for unit in ("line", "stretch"):
        subset = accepted if unit == "line" else {
            key: rows for key, rows in accepted.items() if key[1] not in repeated
        }
        if unit == "stretch" and args.compare_stretch_cases:
            compare_cases(args.compare_stretch_cases, subset)
        for label, early in (("late-only", False), ("both-early-and-late", True)):
            n, dates, stretches, hits, target, control = tally(subset, early)
            print(f"CHECK_PASS unit={unit} {label}: n={n} dates={dates} stretches={stretches} hits={hits} "
                  f"target={float(target):.6f} control={float(control):.6f} difference={float(target-control):+.6f}")
        n, dates, _, _, target, control = tally(subset, False)
        print(f"unit={unit} exact fractions: target={target} control={control} difference={target-control}")
        print(f"unit={unit} support", "met" if n >= 100 and dates >= 10 else "insufficient")


if __name__ == "__main__":
    main()
