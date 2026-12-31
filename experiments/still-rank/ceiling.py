"""Use half-credit rows to recover count ties after ruling out outcome ties."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

base = Path(__file__).resolve().parent
dates = {}
changes = {}
for line in (base.parent / "still-bouts/result.txt").read_text().splitlines():
    fields = line.split()
    if line.startswith("tag 20"):
        dates[fields[2]] = fields[1]
    elif line.startswith("case sw"):
        changes[fields[2]] = abs(Fraction(fields[7]))

sections = defaultdict(lambda: defaultdict(list))
for line in (base / "result.txt").read_text().splitlines():
    if "line1" in line:
        name = line.split()[0]
    if line.startswith("sw"):
        tag, i, j, count, prior, _ = line.split()
        assert changes[i] != changes[j]
        sections[name][tag].append((Fraction(count), Fraction(prior)))

for name in ("other", "clear"):
    daily = defaultdict(list)
    for tag, pairs in sections[name].items():
        distinct = [(a, b) for a, b in pairs if a != Fraction(1, 2)]
        upper = Fraction(len(pairs) + len(distinct), 2 * len(pairs))
        daily[dates[tag]].append(upper)
        print(name, tag, len(pairs), len(distinct), sum(a for a, b in distinct),
              sum(b for a, b in distinct), upper)
    print(name, "ceiling", mean(map(mean, daily.values())))
