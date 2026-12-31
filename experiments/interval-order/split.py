"""Exploratory only. Decompose the gain after scoring using the two observed durations."""
from collections import defaultdict
import csv
from pathlib import Path


def extract(r):
    def pair(prefix):
        return tuple(int(r[prefix+"_"+side]) for side in ("left", "right"))
    (l, h), (u, v) = pair("a"), pair("b")
    w, x, y, z = [int(r["a_"+b])-int(r["a_"+a]) for a, b in zip("pamb", "ambn")]
    def credit(d):
        return 0.5 if d == 0 or h == l else float((h-l)*d > 0)
    matches = int(abs(l-u) <= 96) + int(abs(h-v) <= 96)
    forced = matches == 2 and abs(h-l) > 192
    assert not forced or (h-l)*(v-u) > 0
    return matches, forced, credit(v-u), credit(3*(z-w)+y-x)


def show(label, rows):
    for name, group in [
        ("both", [r for r in rows if r[0] == 2]),
        ("  forced", [r for r in rows if r[1]]),
        ("one", [r for r in rows if r[0] == 1]),
        ("none", [r for r in rows if r[0] == 0]),
        ("one or none", [r for r in rows if r[0] < 2]),
    ]:
        print(label, name, len(group), "B, trend", sum(r[2] for r in group), sum(r[3] for r in group))


if __name__ == "__main__":
    groups = defaultdict(list)
    with Path(__file__).with_name("cases.csv").open(encoding="ascii") as f:
        for r in sorted(csv.DictReader(f), key=lambda row: int(row["a_m"])):
            if all(r[k+"_"+s] for k in "ab" for s in ("left", "right")):
                groups[r["a_view"]].append(extract(r))
    show("first", [v[0] for v in groups.values()])
    show("last", [v[-1] for v in groups.values()])
    show("all", [trial for v in groups.values() for trial in v])
