"""Read-only checks for M24. Run after run.py."""
import ast
import csv
import random
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
r = runpy.run_path(str(HERE / "run.py"))
count = r["count"]


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def fixtures():
    cuts = (1., 1., 1., 1.)
    tie = "check N F 8620000 0 0 0 1 1 1 2".split()
    ignored = [tie[:5] + ["1"] + tie[6:], ["other"] + tie[1:]]
    zero = count(cuts, [tie] + ignored)
    require(all(not any(c.values()) for c in zero.values()), "ties or J")
    full = [f"check N {a} 8620000 {k} 0 0 2 2 2 0".split()
            for a in "FD" for k in range(4)]
    extra = ["check V D 8620000 0 0 1 0 2 1 0".split(),
             "check V F 8621999 3 0 0 0 1 2 0".split()]
    c = count(cuts, full + extra)
    for m in "BH":
        require(c[m]["N", 8620000] == 8 and sum(c[m].values()) == 9, "OR")
        require(c[m]["V", 8620000] == (m == "B"), "U")
        require(c[m]["V", 8621999] == (m == "H"), "K")
    for bad in ([tie, tie], [tie[:3] + ["8622000"] + tie[4:]],
                [tie[:4] + ["4"] + tie[5:]], [tie[:-1] + ["nan"]]):
        try:
            count(cuts, bad)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")


def reference():
    # Read a literal only. Never import or execute the project reader.
    source = (r["PUBLIC"] / "bearing_pairs.py").read_text(encoding="utf-8")
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "SPLITS")
    first, size = ast.literal_eval(node.value)["check"]
    require((first, size) == (8620000, 2000), "grid")
    sets = {j: set() for j in "EUK"}
    with (r["PUBLIC"] / "bearing-tails.txt").open(encoding="utf-8") as f:
        limits = dict(zip("EUKJ", map(float, next(f).split()[1:]), strict=True))
        for row in csv.DictReader(f, delimiter=" ", skipinitialspace=True):
            if row["split"] != "check" or row["label"] != "0":
                continue
            view = row["panel"], int(row["scene"]), row["arm"], int(row["offset"])
            for j in sets:
                if float(row[j]) > limits[j]:
                    sets[j].add(view)
    oracle = {}
    groups = []
    for m, j in zip("BH", "UK"):
        hits = sets["E"] | sets[j]
        freq = Counter(v[:2] for v in hits)
        groups.append(set(freq))
        oracle[m] = {(p, i): freq[p, i] for p in ("N", "V")
                     for i in range(first, first + size)}
        require(sum(oracle[m].values()) == len(hits), "view conservation")
    b, h = groups
    return oracle, dict(both=len(b & h), either=len(b | h), neither=4000-len(b | h),
                        B_only=len(b-h), H_only=len(h-b))


def main():
    fixtures()
    cuts, rows = r["read"]()
    actual = count(cuts, rows)
    oracle, shared = reference()
    require(actual == oracle and r["overlap"](actual) == shared, "scene recount")
    shuffled = rows.copy()
    random.Random(24).shuffle(shuffled)
    require(rows != shuffled and count(cuts, shuffled) == actual, "permutation")
    with r["OUTPUT"].open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        require(next(reader) == ["alarms_per_scene", "B_scenes", "H_scenes"], "header")
        data = [tuple(map(int, row)) for row in reader]
    require([n for n, b, h in data] == list(range(9)), "bins")
    require(data == list(r["table"](actual))[1:], "saved table")
    for j, (m, baseline) in enumerate((("B", 100), ("H", 101)), 1):
        freq = [row[j] for row in data]
        require(freq == [list(oracle[m].values()).count(n) for n in range(9)], m)
        require(sum(freq) == len(actual[m]) == 4000, "denominator")
        require(sum(n*f for n, f in enumerate(freq)) == sum(actual[m].values())
                == baseline, "weighted total")
        require(sum(freq[1:]) == shared["both"] + shared[m+"_only"], "unique")
        print(m, freq, sum(freq[1:]), sum(actual[m].values()))
    require(shared["either"] == shared["both"] + shared["B_only"] + shared["H_only"]
            == 4000 - shared["neither"], "partition")
    print(shared, "shuffle seed 24 passed")
    print("W2H_OK_M24")


if __name__ == "__main__":
    main()
