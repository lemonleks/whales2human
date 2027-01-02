"""Post hoc concentration checks. Run separately from the planned analysis."""
import csv
from decimal import Decimal
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score

path = Path(sys.argv[1])
_, cases = next(score.panels(path))
events = check.read(path)
_, selected = score.decisions(cases)
with path.open(encoding='utf-8-sig', newline='') as f:
    rows = [r for i, r in enumerate(csv.DictReader(f), 2) if i in selected]
tags = {r['Tag'] for r in rows}
assert tags == {c.tag for c in cases if c.line in selected}
offset = {'106': 12898, '114': 4286, '100': 2751}
ends = []
for r in rows:
    duration = Decimal(r['Duration'])
    assert duration > 0
    tag = r['Tag']
    ends.append(Decimal(r['TsTo']) + duration + (0 if tag.endswith('a') else offset[tag[2:5]]))
print(len(ends), 'changed, credited tags', len(tags), 'end span (s)', round(max(ends)-min(ends), 3))
print('omitted, N, optimistic bound, recent, bound minus recent')
for d in score.group(cases):
    rest = [c for c in cases if c.day != d]
    lower = score.bound(rest)
    recent = mean(mean(c.recent for c in group) for group in score.group(rest).values())
    assert (recent, lower) == check.recount(events, {c.line for c in rest})[2:]
    print(d, len(rest), score.fmt((lower, recent, lower-recent)))
