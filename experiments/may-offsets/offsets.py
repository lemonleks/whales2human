"""Compare peak centers on S04 arrivals hit by both bands at 2 ms."""

import argparse
from fractions import Fraction
import hashlib
import importlib.util
from pathlib import Path
from statistics import median

# Published #5484 counts at 2 ms, both / wide only / narrow only / neither.
PRIOR = {"sw140": (986, 295, 206, 1645), "sw143": (360, 48, 39, 325)}


def previous(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != "79c3204929b6692eef67bbd0c7dd6277ab3c4b7c983bfe3ff1991e2c051827f6":
        raise ValueError("changed #5484 code")
    spec = importlib.util.spec_from_file_location("may_marks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def assigned(boxes, picks, shift):
    # Same-band picks are 9,600 ticks apart, so their candidate sets are disjoint.
    ordered = sorted((t + shift, i) for t, _, i in boxes)
    result = {}
    for p in picks:
        for t, i in ordered:
            if abs(t - p) <= 96:
                if i in result:
                    raise ValueError("overlapping peak neighborhoods")
                result[i] = p
                break
    return result


def pairs(block):
    groups = {}
    for shift, name in ((0, "main"), (-48, "minus"), (48, "plus")):
        wide, narrow = (assigned(block.boxes, p, shift) for p in block.picks)
        common = wide.keys() & narrow.keys()
        groups[name] = {(wide[i], narrow[i]) for i in common}
        if shift == 0:
            counts = (len(common), len(wide) - len(common), len(narrow) - len(common),
                      len(block.boxes) - len(wide.keys() | narrow.keys()))
            groups["unclipped"] = {(wide[i], narrow[i]) for i in common - block.clipped}
    # The 4 ms bound follows from the two 2 ms distances to a shared point.
    direct = {(w, n) for w in block.picks[0] for n in block.picks[1] if abs(n - w) <= 192}
    if not groups["main"] <= direct:
        raise ValueError("shared pair outside direct match")
    groups["outside"] = direct - groups["main"]
    return groups, counts


def collect(root, may, base):
    files = {}
    for stem in may.inputs(root):
        blocks, _ = may.recording(root, stem, base)
        files[stem] = [pairs(b) for b in blocks]
    return files


def offsets(files, group="main"):
    return [n - w for blocks in files.values() for groups, _ in blocks for w, n in groups[group]]


def signs(values, tolerance=0):
    early = sum(v < -tolerance for v in values)
    late = sum(v > tolerance for v in values)
    return early, len(values) - early - late, late


def share(values, tolerance=0):
    return Fraction(signs(values, tolerance)[2], len(values)) if values else None


def sensitivity(files):
    by_file = [offsets({name: blocks}) for name, blocks in files.items()]
    contributors = [xs for xs in by_file if xs]
    equal = sum(map(share, contributors)) / len(contributors) if contributors else None
    omissions = [share([v for j, ys in enumerate(contributors) if j != i for v in ys])
                 for i in range(len(contributors))]
    return equal, omissions


def decision(main, checks):
    if any(v is not None and v <= Fraction(1, 2) for v in main):
        return "failed"
    if any(v is None or v <= Fraction(1, 2) for v in main + checks):
        return "unresolved"
    return "supported here"


def percent(x):
    return "NA" if x is None else f"{float(100 * x):.4f}"


def show(label, values, tolerance=0):
    if not values:
        print(label, "0 0 0 0 NA NA NA NA")
        return
    early, tied, late = signs(values, tolerance)
    print(label, len(values), early, tied, late, percent(share(values, tolerance)),
          percent(Fraction(late - early, len(values))), median(values), median(map(abs, values)))


def turnover(files, group):
    retained = lost = added = 0
    for blocks in files.values():
        for groups, _ in blocks:
            before, after = groups["main"], groups[group]
            retained += len(before & after)
            lost += len(before - after)
            added += len(after - before)
    return retained, lost, added


def report(data, extra_stem):
    main, checks = [], []
    for tag, expected in PRIOR.items():
        files = {k: v for k, v in data.items() if k.startswith(tag) and k != extra_stem}
        counts = [c for blocks in files.values() for _, c in blocks]
        if tuple(map(sum, zip(*counts))) != expected:
            raise ValueError("different #5484 counts")
        print(tag, "blocks", len(counts), "categories", *expected)
        print("set pairs earlier tied later later_pct balance_pct median_ticks median_abs_ticks")
        values = offsets(files)
        show("main", values)
        main.append(share(values))
        show("one_tick_tie", values, 1)
        checks.append(share(values, 1))
        for key in ("minus", "plus", "unclipped", "outside"):
            other = offsets(files, key)
            show(key, other)
            if key in ("minus", "plus"):
                print("retained lost added", *turnover(files, key))
            if key != "outside":
                checks.append(share(other))
        equal, omissions = sensitivity(files)
        checks.extend([equal, *omissions])
        print("equal file later_pct", percent(equal))
        if omissions and None not in omissions:
            print("omit one file later_pct", percent(min(omissions)), percent(max(omissions)))
        else:
            print("omit one file later_pct NA NA")
        for k, blocks in files.items():
            show(k, offsets({k: blocks}))
        if tag == "sw140":
            extra = offsets({extra_stem: data[extra_stem]})
            show(extra_stem, extra)
            show("with_b26", values + extra)
    print("Narrow usually later", decision(main, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="28 verified FLAC/XLS pairs")
    parser.add_argument("may", type=Path, help="pinned #5484 score.py in its tree")
    parser.add_argument("norway", type=Path, help="pinned #5483 score.py")
    args = parser.parse_args()
    study = previous(args.may)
    report(collect(args.directory, study, study.norway(args.norway)), study.EXTRA)
