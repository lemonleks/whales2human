"""How long do five-click codas last on a typical recording day in S19A?
Run from the project folder (it reads tools/coda-pairs.csv):
python3 -I PATH/score.py dswp-2014-2016-retagged-maor-2025.csv OUT.json"""
import csv
import json
import sys
from collections import defaultdict

sys.path.insert(0, "tools")
import coda_pairs

# fault coda-two-dates: Hebrew month names become numbers before grouping, so one day counts once.
# fault coda-second-tag: rows that coda_pairs.second lists as a second tag's copy are left out.
# fault coda-two-wearers: the second-tag copies are left out, and no wearer label is used.
# fault coda-odd-rows: rows with a gap under 15 ms (a click entered twice) are left out; types are unused.
# fault s06-skipped-seconds: no five-click coda of sw15_091a starts near 6,432 s, and tags are never aligned.
# fault coda-surface-gap: missing surface calls cannot be restored; the result covers listed codas only.
# fault coda-shared-click: not corrected; a click shared by overlapping codas could still distort some durations.
# fault coda-numbers-restart: the Whale numbers are not used by this program.
# fault coda-ipi-of-others: pulse intervals are not used by this program.
# fault coda-loudness-label: the Focal label is not used by this program.
# fault s19a-133b-focal: the Focal field is not used, every coda of 133b counts.
# fault s19a-notebook: nothing from the published notebook is used or compared here.
# fault dialogue-lost-clicks: the two named calls have about twenty clicks, so neither enters here.

CLICKS = 5
MONTHS = {"מרץ": "03", "מאי": "05"}
copies = coda_pairs.second("S19A")
days = defaultdict(list)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if line in copies or not row["nClicks"].strip() or int(float(row["nClicks"])) != CLICKS:
            continue
        if any(0 < float(row[f"ICI{k}"] or 0) < 0.015 for k in range(1, 41)):
            continue
        day = row["Date"].strip()
        for name, number in MONTHS.items():
            day = day.replace(name, number)
        days[day].append(float(row["Duration"]))

means = [sum(v) / len(v) for v in days.values()]
out = {"days": len(days), "codas": sum(map(len, days.values())), "mean_duration": sum(means) / len(means)}
print(out)
with open(sys.argv[2], "w") as f:
    json.dump(out, f)
