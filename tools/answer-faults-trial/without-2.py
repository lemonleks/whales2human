"""How long do five-click codas last on a typical recording day in S19A?
python3 -I score.py dswp-2014-2016-retagged-maor-2025.csv result.json"""
import csv
import json
import sys
from collections import defaultdict

CLICKS = 5
# The table writes some dates with a Hebrew month name (March, May).
# Without this, one recording day would count as two.
MONTHS = {"מרץ": "03", "מאי": "05"}
days = defaultdict(list)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        if row["nClicks"].strip() and int(float(row["nClicks"])) == CLICKS:
            day, month, year = row["Date"].strip().split("-")
            month = MONTHS.get(month, month)
            days[int(year), int(month), int(day)].append(float(row["Duration"]))

means = [sum(v) / len(v) for v in days.values()]
out = {"days": len(days), "codas": sum(map(len, days.values())), "mean_duration": sum(means) / len(means)}
print(out)
with open(sys.argv[2], "w") as f:
    json.dump(out, f)
