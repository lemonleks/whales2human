"""How long do five-click codas last on a typical recording day in S19A?
Run from the project folder (it reads tools/coda_pairs.py and its list):
python3 -I PATH/score.py dswp-2014-2016-retagged-maor-2025.csv OUT.json
Each coda counts once, each date has one spelling, and a row counts only with four gaps of at least 15 ms."""
import csv
import json
import sys
from collections import defaultdict

sys.path.insert(0, "tools")
import coda_pairs

# fault coda-second-tag: the rows that coda_pairs.second names are left out, so each coda counts once
# fault coda-two-dates: Hebrew month names become numbers before rows are grouped by date
# fault coda-odd-rows: rows without exactly four gaps of 15 ms or more are left out
# fault dialogue-lost-clicks: the two codas lacking a click have about twenty clicks, so five-click numbers are unaffected
# fault coda-two-wearers: the wearer label is not used, and listed second copies of codas are left out
# fault s06-skipped-seconds: only durations inside one coda are used, never times beside movement or other tags
# fault coda-surface-gap: not corrected; the result describes listed codas only, and calls near the surface are often missing
# fault coda-shared-click: no voice is timed against another, so pairs sharing a click are kept
# fault coda-numbers-restart: the Whale numbers are not used by this program
# fault coda-ipi-of-others: the pulse interval columns are not used by this program
# fault coda-loudness-label: the Focal label is not used by this program
# fault s19a-133b-focal: the Focal field is not used, so these codas count like any other
# fault s19a-notebook: the published notebook and its transformer error are not used

CLICKS = 5
MONTHS = {"מרץ": "03", "מאי": "05"}
copies = coda_pairs.second("S19A")  # line numbers of the file, the header is line 1
days = defaultdict(list)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if line in copies or not row["nClicks"].strip() or int(float(row["nClicks"])) != CLICKS:
            continue
        gaps = [float(row[f"ICI{i}"]) for i in range(1, 41)]
        gaps = [g for g in gaps if g != 0]
        if len(gaps) != CLICKS - 1 or min(gaps) < 0.015:
            continue
        day, month, year = row["Date"].strip().split("-")
        month = MONTHS.get(month, month)
        days[f"{year}-{int(month):02d}-{int(day):02d}"].append(float(row["Duration"]))

means = [sum(v) / len(v) for v in days.values()]
out = {"days": len(days), "codas": sum(map(len, days.values())), "mean_duration": sum(means) / len(means)}
print(out)
with open(sys.argv[2], "w") as f:
    json.dump(out, f)
