"""Trace timing matches gained and lost when 29 picks may be closer together."""

import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import importlib.util
from pathlib import Path
from typing import NamedTuple


def checked(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"changed input: {path.name}")
    return data.decode().splitlines()


def reference(folder, table):
    source = folder / "score.py"
    checked(source, "ac761abbc4862f30e44da33ad64d77be1507b1f07219a3efe7defbce9a61cba8")
    checked(folder / "inputs.sha256", "84f1a22adc864d71a16f04665e02b3e3acbf6953e5ba36c92643477cf5eec57e")
    lines = checked(table, "adb70d772bbab0f78addf7f97189acdc371427db1cee35786930b3515bae629c")
    spec = importlib.util.spec_from_file_location("hydro_peaks", source)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    prior = {}
    for r in csv.DictReader(lines):
        key = r["stamp"], int(r["low_khz"]), int(r["high_khz"])
        prior[key] = int(r["local_ms"]), *(tuple(map(int, r[s].split())) for s in "AB")
    return base, prior


def repick(base, block, offset, lower, previous):
    start = 3 * base.F + offset * 48
    x = base.filtered(block - block.mean(), (lower * 1000, 12000))[start:start + base.N]

    def pick(ms):
        return tuple(sorted(map(int, base.select(x, base.K, ms * 48, 480))))

    if pick(200) != previous:
        raise ValueError("different #5479 list")
    return pick(100)


def links(picks, shift=0):
    a, b = picks
    return [(i, j - shift) for i in a for j in b if abs(i - (j - shift)) <= 144]


def followed(source, target, radius):
    # At most one partner in either direction, even at the 20 ms radius.
    return {(a, b) for a, b in source
            if any(abs(a - x) <= radius and abs(b - y) <= radius for x, y in target)}


class Counts(NamedTuple):
    old: int
    new: int
    kept: int
    lost: int
    gained: int
    selection: int
    restored: int
    timing: int
    retimed: int
    displaced: int
    outside_old: int
    outside_new: int


def compare(wide, old, new, shift, radius):
    r, c, s = (links(pair, shift) for pair in (wide, old, new))
    kept = len(followed(c, s, radius))
    # A direct C-S match need not have the same R partner. Trace R separately.
    before = followed(r, c, radius)
    after = followed(r, s, radius)
    missing = set(r) - before
    timing = {(a, b) for a, b in missing
              if any(abs(i - a) <= radius for i in old[0])
              and any(abs(j - shift - b) <= radius for j in old[1])}
    selection = missing - timing
    row = Counts(len(c), len(s), kept, len(c) - kept, len(s) - kept,
                 len(selection), len(selection & after), len(timing), len(timing & after),
                 len(before - after), len(c) - len(before), len(s) - len(after))
    net = row.new - row.old
    if not (net == row.gained - row.lost ==
            row.restored + row.retimed - row.displaced + row.outside_new - row.outside_old):
        raise ValueError("unbalanced transitions")
    return row


def collect(root, base, prior):
    pairs, primary = base.inputs(root)
    data = defaultdict(dict)
    lists = defaultdict(dict)
    for stamp, (device, a, b) in sorted(pairs.items()):
        sample = "primary" if stamp in primary else "descriptive"
        fixed = base.FIXED[device]
        left = base.read(a, base.F)[1]
        right = base.read(b, 4 * base.F)[1]
        for lower in (3, 6):
            local, ca, cb = prior[stamp, lower, 12]
            wide = prior[stamp, lower, 20][1:]
            old = ca, cb
            new = (repick(base, left, 0, lower, ca), repick(base, right, fixed, lower, cb))
            group = sample, stamp[:8], lower
            lists[group, device][stamp] = old, new
            for clock, shift in (("fixed", 0), ("local", (local - fixed) * 48)):
                for ms in (10, 5, 20):
                    data[group, clock, ms][device, stamp] = compare(wide, old, new, shift, ms * 48)
    return data, lists


def wrong_minutes(lists):
    wrong = defaultdict(dict)
    for (group, device), minutes in lists.items():
        order = sorted(minutes)
        if len(order) < 2:
            raise ValueError("cannot rotate one minute")
        for stamp, other in zip(order, order[1:] + order[:1]):
            wrong[group][device, stamp] = tuple(
                len(links((x[0], y[1]))) for x, y in zip(minutes[stamp], minutes[other]))
    return wrong


def gain(panel):
    sizes = Counter(d for d, _ in panel)
    return sum(Fraction(row[1] - row[0], sizes[d] * 29 * len(sizes))
               for (d, _), row in panel.items())


def verdict(main, checks):
    if min(main) <= 0:
        return "failed"
    return "supported here" if all(checks) else "unresolved"


def show(data, lists, minutes=False):
    wrong = wrong_minutes(lists)
    main, checks = [], []
    print("set date low clock ms |", *Counts._fields, "| net weighted_pp")
    for (group, clock, ms), panel in data.items():
        total = Counts(*map(sum, zip(*panel.values())))
        delta = gain(panel)
        print(*group, clock, ms, "|", *total, "|", total.new - total.old, f"{100 * delta:.4f}")
        if minutes:
            for key, row in panel.items():
                print("minute", *key, *row)
        if clock == "fixed" and ms == 10:
            control = wrong[group]
            baseline = gain(control)
            print("wrong old new weighted_pp", *map(sum, zip(*control.values())), f"{100 * baseline:.4f}")
            if group[0] == "primary":
                omissions = [gain({k: v for k, v in panel.items() if k != omit}) for omit in panel]
                print("omit one weighted_pp", f"{100 * min(omissions):.4f}", f"{100 * max(omissions):.4f}")
                main.append(delta)
                checks.extend((total.restored > 0, delta > baseline, min(omissions) > 0,
                               gain(data[group, "local", 10]) > 0))
    print("Net gain on both dates at both lower edges", verdict(main, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path, help="54 verified WAVs")
    parser.add_argument("helper", type=Path, help="pinned #5476 experiments/hydro-peaks")
    parser.add_argument("table", type=Path, help="pinned #5479 peaks.csv")
    parser.add_argument("--minutes", action="store_true")
    args = parser.parse_args()
    show(*collect(args.wav, *reference(args.helper, args.table)), minutes=args.minutes)
