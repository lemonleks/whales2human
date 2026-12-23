#!/usr/bin/env python3
import csv
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path


HERE = Path(__file__).resolve().parent


def rows(folder, name):
    with (folder / f"{name}.csv").open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def second(value):
    return int(Decimal(value).to_integral_value(rounding=ROUND_FLOOR))


def inside(value, length):
    when = second(value)
    if not 0 <= when < length:
        raise ValueError(f"second {when} outside a {length}-second film")
    return when


def combined_moves(moves):
    """Find starts using the noted times, before any start is moved back."""
    start = end = None
    approach = False
    for a, b, kind in sorted(moves):
        if end is None or a >= end:
            if end is not None:
                yield start, end, approach
            start, end, approach = a, b, kind == "approach"
        else:
            end = max(end, b)
            if a == start and kind == "approach":
                approach = True
    if end is not None:
        yield start, end, approach


def gap_class(last_end, when):
    if last_end is None:
        return "none"
    gap = when - last_end
    if gap <= 15:
        return "3–15"
    if gap <= 45:
        return "16–45"
    return ">45"


def compare(length, moves, codas, blind, exposure, candidates, film):
    starts = {}
    prev_end = 0
    for start, stop, approach in combined_moves(moves):
        shifted = max(start - 3, prev_end) if approach else start
        starts[shifted] = start, stop, approach
        prev_end = stop

    last_end = None
    current_end = 0
    last_blind = -21
    for when in range(length):
        if when == current_end and current_end > 0:
            last_end = current_end
        if when in blind:
            last_blind = when
        move = starts.get(when)
        if move is not None:
            noted, current_end, approach = move
        elif when < current_end:
            continue
        if when < 20 or when - last_blind <= 20:
            continue
        if last_end is not None and when - last_end < 3:
            continue
        if move is not None and not approach:
            continue
        fresh = [t for t in range(when - 10, when) if t in codas]
        older = any(t in codas for t in range(when - 20, when - 10))
        if bool(fresh) == older:
            continue
        kind = "fresh" if fresh else "older"
        group = gap_class(last_end, when)
        exposure[group, kind] += 1
        if move is not None:
            candidates[film, noted] = group, kind, fresh[0] if fresh else None


def recheck(name):
    folder = HERE.parent / "logs" / name
    lengths = {}
    for row in rows(folder, "films"):
        film = row["film"]
        if film in lengths:
            raise ValueError(f"duplicate film {film}")
        lengths[film] = second(row["length_s"])

    moves, codas, blind = defaultdict(list), defaultdict(set), defaultdict(set)
    for row in rows(folder, "moves"):
        film, kind = row["film"], row["kind"]
        length = lengths[film]
        start = inside(row["start_s"], length)
        stop = second(row["stop_s"]) if row["stop_s"] else start + 1
        if not start <= stop <= length:
            raise ValueError(f"bad move stop {stop} in {film}")
        if kind in {"approach", "touch"}:
            moves[film].append((start, max(start + 1, stop), kind))
    for row in rows(folder, "codas"):
        film = row["film"]
        codas[film].add(inside(row["start_s"], lengths[film]))
    for row in rows(folder, "blind"):
        film = row["film"]
        start = inside(row["start_s"], lengths[film])
        stop = second(row["stop_s"])
        if not start <= stop <= lengths[film]:
            raise ValueError(f"bad blind stop {stop} in {film}")
        blind[film].update(range(start, stop + 1))

    exposure, candidates = Counter(), {}
    for film, length in lengths.items():
        compare(length, moves[film], codas[film], blind[film], exposure, candidates, film)
    compared = {
        place: (kind, first)
        for place, (group, kind, first) in candidates.items()
        if exposure[group, "fresh"] and exposure[group, "older"]
    }
    count = Counter(kind for kind, _ in compared.values())
    doubtful = 0
    result = []
    places = set()
    for row in rows(folder, "looked-at"):
        film, noted = row["film"], second(row["noted_start_s"])
        place = film, noted
        if place not in compared or place in places:
            raise ValueError(f"sampled approach missing or repeated: {place}")
        places.add(place)
        kind, first = compared[place]
        viewer = None if row["viewer_s"] == "?" else inside(row["viewer_s"], lengths[film])
        late = noted - viewer if viewer is not None else None
        lead = viewer - first if viewer is not None and first is not None else None
        doubtful += kind == "fresh" and (lead is None or lead < 2)
        result.append((kind, late, lead))
    if len(places) != 30:
        raise ValueError(f"expected 30 sampled approaches, found {len(places)}")

    with (HERE / f"{name}-result.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("coda", "noted_late_s", "coda_first_s"))
        writer.writerows(result)
    verdict = "yes stands" if doubtful <= 3 else "cannot tell"
    print(f"{name}: {count['fresh']} fresh, {count['older']} older; "
          f"{len(places)}/30 compared; {doubtful} doubtful; {verdict}")


if __name__ == "__main__":
    for log in ("one", "two", "three"):
        recheck(log)
