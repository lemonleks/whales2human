from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from math import prod
from pathlib import Path
from statistics import mean

def schedules(ticks):
    latest = []
    for t in reversed(ticks):
        if not latest or t <= latest[-1] - 3:
            latest.append(t)
    latest.reverse()

    def visit(path):
        if len(path) == len(latest):
            yield path
            return
        for t in ticks:
            if t > latest[len(path)]:
                break
            if not path or t >= path[-1] + 3:
                yield from visit(path + (t,))
    return visit(())

data = (Path(__file__).resolve().parents[1] / "rise-clock/results.txt").read_bytes().replace(b"\r\n", b"\n")
if sha256(data).hexdigest() != "ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808":
    raise ValueError("input changed")
rows = defaultdict(dict)
for line in data.decode().splitlines():
    if not line.startswith("case sw"):
        continue
    _, tag, tick, mark, side, _, _, b, c, l, _ = line.split()
    t = int(tick)
    if t in rows[tag]:
        raise ValueError((tag, t))
    b, c, l = map(Fraction, (b, c, l))
    r = b - int(side == "1")
    rows[tag][t] = tuple(2 * r * (p - b) for p in (c, l, c if mark == "1" else b, c if mark == "0" else b))

days = defaultdict(list)
sizes, counts = [], []
print("tag rows capacity schedules")
for tag, values in sorted(rows.items()):
    paths = list(schedules(sorted(values)))
    sizes.append(len(paths[0]))
    counts.append(len(paths))
    print(tag, len(values), sizes[-1], counts[-1])
    days[tag[:-1]].append([min(mean(values[t][i] for t in path) for path in paths) for i in range(4)])
print("total", sum(map(len, rows.values())), sum(sizes), prod(counts))
for i, name in enumerate(("C", "L", "marked", "unmarked")):
    slope = mean(mean(tag[i] for tag in tags) for tags in days.values())
    print(name, slope, f"{float(slope):+.12f}")
