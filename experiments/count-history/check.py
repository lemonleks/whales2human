"""Independent enumeration, no imports from the prediction code."""
import csv
from collections import defaultdict, Counter
from itertools import combinations
import sys

dates = "106 114 119 061 078 085 090".split()
groups = defaultdict(list)
with open(sys.argv[1]) as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        tag = row["Tag"]
        if tag[2:5] not in dates or row["Focal"] != "1.0":
            continue
        n = int(float(row["nClicks"]))
        gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, min(41, n)))
        duration = sum(gaps) if len(gaps) == n-1 and all(x > 0 for x in gaps) else float(row["Duration"])
        groups[tag, row["REC"]].append((float(row["TsTo"]), line, duration, gaps, n))

for day in dates:
    records = {k: sorted(v) for k, v in groups.items() if k[0][2:5] == day}
    bad = set()
    for left, right in combinations(records, 2):
        if left[0] == right[0]:
            continue
        for _, i, _, x, nx in records[left]:
            for _, j, _, y, ny in records[right]:
                if nx == ny and max(map(lambda a, b: abs(a-b), x, y), default=0) < .002:
                    bad.update([i, j])
    counts = Counter()
    affected = sum(any(c[1] in bad for c in v) for v in records.values())
    mixed = sum(0 < sum(c[1] in bad for c in v) < len(v) for v in records.values())
    for calls in records.values():
        for k, (p, q) in enumerate(zip(calls, calls[1:])):
            if 0 < q[0] - (p[0] + p[2]) <= 30:
                window = calls[max(0, k-1):k+2][::-1]
                reason = next((name for name, c in zip(("Q", "P", "P2"), window)
                               if c[1] in bad), "keep")
                counts[reason] += 1
    print(day, "flags", len(bad), "affected", affected, "mixed", mixed, dict(sorted(counts.items())))
