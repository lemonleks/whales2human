"""M24: collapse published background alarms by panel and scene."""
import csv
import hashlib
from collections import Counter
from math import isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "inputs/public/experiments/joint-rescue"
OUTPUT = HERE.parent / "results/alarms.csv"
HASHES = {
    "bearing-tails.txt": "b0458664b3054825f03450d07f9d275e3dd4198dc78f1f47bcef479d656a0511",
    "bearing_pairs.py": "d453477443dc52e017922529ae1b49880f9f5cda03863c514141a41ea7921862",
    "bearing-contrast.md": "4d51c9a2a9050f37ba9d5fa844cbd8ebb52e0d890624dc6e0c59aa271f1fc9f3",
}
START, SIZE = 8620000, 2000  # SPLITS["check"]


def read():
    for name, digest in HASHES.items():
        if hashlib.sha256((PUBLIC / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with (PUBLIC / "bearing-tails.txt").open(encoding="utf-8") as f:
        tag, *values = next(f).split()
        cuts = tuple(map(float, values))
        if tag != "cuts" or len(cuts) != 4 or not all(map(isfinite, cuts)):
            raise ValueError("cuts")
        if next(f).strip() != "split panel arm scene offset label replacement E U K J":
            raise ValueError("header")
        rows = []
        for line in f:
            parts = line.split()
            if parts[0] == "check" and parts[5] == "0":
                rows.append(parts)
    return cuts, rows


def count(cuts, rows):
    grid = {(p, i): 0 for p in "NV" for i in range(START, START + SIZE)}
    counts = {m: grid.copy() for m in "BH"}
    flags, seen = {}, set()
    for split, p, a, i, k, label, flag, *values in rows:
        if split != "check" or label != "0":
            continue
        key = p, int(i)
        view = key, a, int(k)
        if key not in grid or a not in ("F", "D") or int(k) not in range(4):
            raise ValueError("invalid view")
        if view in seen or flag not in ("0", "1") or flags.setdefault(key, flag) != flag:
            raise ValueError("duplicate or inconsistent view")
        seen.add(view)
        scores = tuple(map(float, values))
        if len(scores) != 4 or not all(map(isfinite, scores)):
            raise ValueError("scores")
        if all(x < t for x, t in zip(scores, cuts)):
            raise ValueError("outside tail")
        for m, j in (("B", 1), ("H", 2)):
            counts[m][key] += scores[0] > cuts[0] or scores[j] > cuts[j]
    return counts


def table(counts):
    hist = [Counter(counts[m].values()) for m in "BH"]
    yield ("alarms_per_scene", "B_scenes", "H_scenes")
    for n in range(9):
        yield (n, hist[0][n], hist[1][n])


def overlap(counts):
    b, h = ({key for key, n in counts[m].items() if n} for m in "BH")
    return {"both": len(b & h), "B_only": len(b - h), "H_only": len(h - b),
            "either": len(b | h), "neither": len(counts["B"]) - len(b | h)}


def main():
    cuts, rows = read()
    counts = count(cuts, rows)
    print("cuts", cuts, "background tail rows", len(rows))
    for m, c in counts.items():
        print(m, "scenes", len(c), "alarmed", sum(map(bool, c.values())),
              "alarms", sum(c.values()))
    print(overlap(counts))
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(table(counts))


if __name__ == "__main__":
    main()
