"""Signed peak offsets on the shared Norway intervals from #5483."""

import argparse
import csv
import hashlib
import importlib.util
from pathlib import Path
from statistics import median


def previous(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != "cf4a481655cb984579de07a988f58a1b8563935f31ad040c35817675bad3673f":
        raise ValueError("changed #5483 scorer")
    spec = importlib.util.spec_from_file_location("norway_marks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.PINS = Path(__file__).resolve().parents[1] / "close-lead.sha256"
    return module


def assigned(boxes, picks, hits, midpoint=False):
    # Double coordinates so a half-tick midpoint never has to be rounded.
    if midpoint:
        boxes = [(a + b, a + b, i) for a, b, i in boxes]
    scale = 2 if midpoint else 1
    times = sorted(scale * p for p in picks)
    result = {}
    # The original matcher returns a set of row IDs. Extending the sorted
    # prefix by one pick can only add the row matched to that pick.
    for j, t in enumerate(times, 1):
        new = hits(boxes, times[:j], 96 * scale) - result.keys()
        if new:
            i, = new
            result[i] = t // scale
    return result


def pairs(boxes, picks, hits, midpoint=False):
    w, n = (assigned(boxes, ps, hits, midpoint) for ps in picks)
    return {i: (w[i], n[i]) for i in w.keys() & n.keys()}


def analyze(boxes, picks, hits):
    primary = pairs(boxes, picks, hits)
    middle = pairs(boxes, picks, hits, midpoint=True)
    bounds = {i: (a, b) for a, b, i in boxes}
    locked = {}
    widths = []
    for i, pair in primary.items():
        a, b = bounds[i]
        widths.append(b - a)
        if abs(pair[0] - pair[1]) > b - a + 192:
            raise ValueError("impossible separation")
        if all(abs(2 * p - a - b) <= 192 for p in pair):
            locked[i] = pair
    return {"main": primary, "locked": locked, "midpoint": middle}, widths


def collect(root, base):
    base.verify(root)
    picks = base.centers(root / base.WAV)
    with (root / base.TASKS[0]).open(encoding="utf-8-sig", newline="") as f:
        blocks, seen = base.annotations(csv.DictReader(f))
    counts = [base.compare(b, ps, 2) for b, ps in zip(blocks, picks, strict=True)]
    expected = [(13, 3, 9, 32), (18, 1, 7, 15), (8, 1, 7, 37),
                (17, 0, 11, 22), (18, 1, 1, 17), (1, 1, 2, 28),
                (15, 3, 9, 45), (21, 8, 7, 44), (28, 1, 1, 54)]
    if seen != 527 or counts != expected or tuple(map(sum, zip(*counts))) != (139, 19, 54, 294):
        raise ValueError("different #5483 counts")
    return [analyze(b, ps, base.hits) for b, ps in zip(blocks, picks, strict=True)]


def changes(before, after):
    # Keys are block and row. Pairs with identical centers can move to a different row.
    old = {(j, w, n): i for (j, i), (w, n) in before.items()}
    new = {(j, w, n): i for (j, i), (w, n) in after.items()}
    kept = old.keys() & new.keys()
    moved = sum(old[k] != new[k] for k in kept)
    replaced = sum(before[k] != after[k] for k in before.keys() & after.keys())
    return len(kept) - moved, moved, len(old) - len(kept), len(new) - len(kept), replaced


def share(values, tie=0):
    return sum(x < -tie for x in values) / len(values) if values else None


def decision(main, controls):
    if main is not None and main <= 0.5:
        return "failed"
    if main is None or any(x is None or x <= 0.5 for x in controls):
        return "unresolved"
    return "supported here"


def pct(x):
    return "NA" if x is None else f"{100 * x:.4f}"


def show(label, values, tie=0):
    early = sum(x < -tie for x in values)
    late = sum(x > tie for x in values)
    print(label, len(values), early, len(values) - early - late, late, pct(share(values, tie)),
          median(values) if values else "NA", median(map(abs, values)) if values else "NA")


def report(blocks, starts):
    def joined(key):
        return {(j, i): pair for j, (groups, _) in enumerate(blocks)
                for i, pair in groups[key].items()}

    main, locked, middle = map(joined, ("main", "locked", "midpoint"))
    values = [n - w for w, n in main.values()]
    widths = [x for _, ws in blocks for x in ws]
    print("box widths in ticks min median max", min(widths), median(widths), max(widths))
    print("bound violations 0")
    print("set pairs earlier tied later earlier_pct median_ticks median_abs_ticks")
    show("main", values)
    show("one_tick_tie", values, 1)
    checks = [share(values, 1)]
    for label, xs in [("within_4ms", [x for x in values if abs(x) <= 192]),
                      ("beyond_4ms", [x for x in values if abs(x) > 192]),
                      ("locked", [n - w for w, n in locked.values()]),
                      ("midpoint", [n - w for w, n in middle.values()])]:
        show(label, xs)
        if label != "beyond_4ms":
            checks.append(share(xs))
    print("same_row moved_pair lost added rows_with_changed_pairs", *changes(main, middle))
    omissions = []
    for j, start in enumerate(starts):
        show(start, [n - w for (k, _), (w, n) in main.items() if k == j])
        omissions.append(share([n - w for (k, _), (w, n) in main.items() if k != j]))
    if None in omissions:
        print("omit one block earlier_pct NA NA")
    else:
        print("omit one block earlier_pct", pct(min(omissions)), pct(max(omissions)))
    print("Earlier narrow majority", decision(share(values), checks + omissions))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original WAV and both annotation CSVs")
    parser.add_argument("norway", type=Path, help="pinned #5483 score.py")
    args = parser.parse_args()
    base = previous(args.norway)
    report(collect(args.directory, base), base.STARTS)
