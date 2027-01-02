"""Trace fixed S04 picks to worksheet marks under the two published tolerances."""

import argparse
from collections import Counter
import hashlib
import importlib.util
from pathlib import Path


BANDS = ("wide", "narrow")
FIELDS = ("same switch gain unused return new retained_return unique_return "
          "early_unique late_unique low high unclipped_gain unclipped_return "
          "no_candidate assigned_elsewhere").split()
# #5484 totals in order both, wide only, narrow only, neither.
PRIOR = {
    "sw140": ((986, 295, 206, 1645), (1104, 224, 218, 1586)),
    "sw143": ((360, 48, 39, 325), (393, 44, 42, 293)),
}


def previous(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != "79c3204929b6692eef67bbd0c7dd6277ab3c4b7c983bfe3ff1991e2c051827f6":
        raise ValueError("changed #5484 code")
    spec = importlib.util.spec_from_file_location("may_marks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Matches:
    def __init__(self, ticks, picks):
        ordered = sorted(ticks, key=lambda i: (ticks[i], i))
        self.options = {p: [i for i in ordered if abs(ticks[i] - p) <= 240] for p in picks}
        # Two neighborhoods of the same band cannot share a mark at this spacing.
        candidates = [i for ids in self.options.values() for i in ids]
        if len(set(candidates)) != len(candidates) or len(self.options) != len(picks):
            raise ValueError("non-unique pick or overlapping neighborhoods")
        self.first = {}
        self.last = {}
        for p, ids in self.options.items():
            if ids:
                self.last[p] = ids[0]
            near = [i for i in ids if abs(ticks[i] - p) <= 96]
            if near:
                self.first[p] = near[0]
        self.locked = self.last | self.first
        self.before = {i: p for p, i in self.first.items()}
        self.after = set(self.last.values())


def describe(band, other, ticks, clipped):
    c = Counter()
    for p, ids in band.options.items():
        if not ids:
            c["unused"] += 1
            continue
        i = band.last[p]
        if p in band.first:
            c["same" if band.first[p] == i else "switch"] += 1
            continue
        c["gain"] += 1
        c["unclipped_gain"] += i not in clipped
        c["low"] += all(j in other.before for j in ids)
        c["high"] += any(j in other.before for j in ids)
        if i not in other.before:
            c["new"] += 1
            continue
        c["return"] += 1
        c["unclipped_return"] += i not in clipped
        q = other.before[i]
        c["retained_return"] += other.last[q] == i
        if len(ids) == len(other.options[q]) == 1:
            c["unique_return"] += 1
            c["early_unique" if p < ticks[i] else "late_unique"] += 1

    possible = {i for ids in band.options.values() for i in ids}
    for i in other.before.keys() - band.before.keys() - band.after:
        c["assigned_elsewhere" if i in possible else "no_candidate"] += 1
    return c


def trace(block):
    ticks = {i: t for t, _, i in block.boxes}
    wide, narrow = [Matches(ticks, picks) for picks in block.picks]
    row = Counter()
    for name, band, other in (("wide", wide, narrow), ("narrow", narrow, wide)):
        c = describe(band, other, ticks, block.clipped)
        row.update({(name, k): v for k, v in c.items()})

    def state(i, w, n):
        return 2 * (i not in w) + (i not in n)

    w_lock, n_lock = set(wide.locked.values()), set(narrow.locked.values())
    for i in ticks:
        old = state(i, wide.before, narrow.before)
        row["matrix", old, state(i, wide.after, narrow.after)] += 1
        row["locked", old, state(i, w_lock, n_lock)] += 1
    d = len(wide.before) - len(narrow.before) - len(wide.after) + len(narrow.after)
    if not (d == net(row, "gain") == net(row, "return") + net(row, "new")):
        raise ValueError("unbalanced block")
    return row


def net(row, key):
    return row["narrow", key] - row["wide", key]


def matrix(row, key):
    return [[row[key, i, j] for j in range(4)] for i in range(4)]


def margin(row):
    return 2 * net(row, "return") - net(row, "gain")


def assess(total, files):
    if margin(total) <= 0:
        return "failed"
    d = net(total, "gain")
    worst = total["narrow", "low"] - total["wide", "high"]
    if 2 * min(worst, net(total, "unique_return")) <= d:
        return "unresolved"
    if any(net(f, "gain") >= d or margin(f) >= margin(total) for f in files):
        return "unresolved"
    return "supported here"


def show(label, total):
    print(label, "| D R net_new net_unique", *(net(total, k) for k in ("gain", "return", "new", "unique_return")))
    print("R bounds", total["narrow", "low"] - total["wide", "high"],
          total["narrow", "high"] - total["wide", "low"])
    print("unclipped D R", net(total, "unclipped_gain"), net(total, "unclipped_return"))
    print("band", *FIELDS)
    for name in BANDS:
        print(name, *(total[name, k] for k in FIELDS))
    for key in ("matrix", "locked"):
        print(key, "2 ms rows, 5 ms columns: both wide narrow neither")
        for entries in matrix(total, key):
            print(*entries)


def run(root, may, base):
    stems = may.inputs(root)
    dates = []
    for tag, expected in PRIOR.items():
        files = {}
        for stem in stems:
            if not stem.startswith(tag) or stem == may.EXTRA:
                continue
            blocks, _ = may.recording(root, stem, base)
            if blocks:
                files[stem] = sum(map(trace, blocks), Counter())
        total = sum(files.values(), Counter())
        table = matrix(total, "matrix")
        if (tuple(map(sum, table)), tuple(map(sum, zip(*table)))) != expected:
            raise ValueError("did not reproduce #5484")
        show(tag, total)
        omitted = [margin(total) - margin(f) for f in files.values()]
        print("omitting one file, min D", min(net(total, "gain") - net(f, "gain") for f in files.values()),
              "range of 2R-D", min(omitted), max(omitted))
        for name, f in files.items():
            print(name, "D R", net(f, "gain"), net(f, "return"))
        result = assess(total, files.values())
        print(tag, result)
        dates.append(result)
        if tag == "sw140":
            blocks, _ = may.recording(root, may.EXTRA, base)
            extra = sum(map(trace, blocks), Counter())
            show(may.EXTRA, extra)
            show("sw140_with_b26", total + extra)
    print("Majority from returns", min(dates, key=("failed", "unresolved", "supported here").index))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="28 verified FLAC/XLS pairs")
    parser.add_argument("may", type=Path, help="pinned #5484 score.py in its tree")
    parser.add_argument("norway", type=Path, help="pinned #5483 score.py")
    args = parser.parse_args()
    study = previous(args.may)
    run(args.directory, study, study.norway(args.norway))
