"""Optional audio replay using the same verified helpers and WAVs as #5478."""

import argparse
import csv
import hashlib
import importlib.util
import sys
from pathlib import Path

COLUMNS = ((6, 12), (3, 20), (3, 12), (6, 20))


def checked(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"changed #5478 input: {path.name}")
    return data.decode()


def rebuild(root, peaks, width):
    source = width / "compare.py"
    checked(source, "7d4c783a1a50ff16d0be2ed8f47c71b166ce1b1b0336e726efe32e7cf5592641")
    results = checked(width / "results.txt",
                      "7a53471faba248a2bf542520403301054e41b8d1423e94e7e30673d1ea8b1f28")
    spec = importlib.util.spec_from_file_location("hydro_width", source)
    compare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(compare)
    base, _ = compare.reference(peaks)
    pairs, primary = base.inputs(root)
    prior = {}
    for line in results.splitlines():
        if line.startswith("2024"):
            stamp, *row = line.split()
            prior[stamp] = list(map(int, row))
    if prior.keys() != pairs.keys():
        raise ValueError("different minutes")

    records = []
    for sample in (primary, pairs.keys() - primary):
        for device, fixed in base.FIXED.items():
            group = sorted(s for s in sample if pairs[s][0] == device)
            picks = {}
            for stamp in group:
                _, first, second = pairs[stamp]
                ac, a = base.read(first, base.F)
                bc, b = base.read(second, 4 * base.F)
                picks[stamp] = (base.local_clock(ac, bc), compare.pick(base, a, 0),
                                compare.pick(base, b, fixed))
            for stamp, other in zip(group, group[1:] + group[:1]):
                local, a, b = picks[stamp]
                counts = [fixed, local, *base.matches(a, b),
                          *base.matches(a, b - (local - fixed) * 48),
                          *base.matches(a, picks[other][2])]
                if counts != prior[stamp]:
                    raise ValueError(f"could not reproduce {stamp}")
                for i, (lower, upper) in enumerate(COLUMNS):
                    records.append((stamp, device, local, lower, upper,
                                    " ".join(map(str, sorted(a[i]))),
                                    " ".join(map(str, sorted(b[i])))))
    return sorted(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="54 WAVs")
    parser.add_argument("peaks", type=Path, help="pinned experiments/hydro-peaks")
    parser.add_argument("width", type=Path, help="pinned experiments/hydro-width")
    args = parser.parse_args()
    rows = rebuild(args.root, args.peaks, args.width)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("stamp device local_ms low_khz high_khz A B".split())
    writer.writerows(rows)
