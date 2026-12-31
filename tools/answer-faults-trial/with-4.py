"""How long do five-click codas last on a typical recording day in S19A?
python3 -I score.py dswp-2014-2016-retagged-maor-2025.csv result.json
Unlike the four-click program: each coda counts once and each day has one name."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the project's list of repeated codas
import coda_pairs

# fault coda-two-dates: Hebrew month names are turned into numbers before grouping by day.
# fault coda-second-tag: rows listed by coda_pairs.second("S19A") are left out, so each coda counts once.
# fault coda-two-wearers: the Focal label is not used, and listed repeats are left out.
# fault coda-odd-rows: listed repeats are left out; dates are normalised; other odd rows stay as published.
# fault s06-skipped-seconds: no coda time or movement record is used, only Duration and Date.
# fault coda-surface-gap: no silence is inferred; the mean covers only the codas that are listed.
# fault coda-shared-click: no voice is timed against another; overlapping codas keep their published Duration.
# fault coda-numbers-restart: the Whale numbers are not used in this program.
# fault coda-ipi-of-others: the IPI columns are not used in this program.
# fault coda-loudness-label: the Focal label is not used, all callers are pooled.
# fault s19a-133b-focal: the Focal field is not used, those rows are ordinary codas.
# fault s19a-notebook: no notebook, model or published error is used here.
# fault dialogue-lost-clicks: rows 52 and 129 belong to the dialogue table, which this program does not open.
CLICKS = 5
MONTHS = {"מרץ": "03", "מאי": "05"}  # the only Hebrew month names in this table
repeats = coda_pairs.second("S19A")  # file lines, the header is line 1
days = defaultdict(list)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if line not in repeats and row["nClicks"].strip() and int(float(row["nClicks"])) == CLICKS:
            day, month, year = row["Date"].strip().split("-")
            days[day, MONTHS.get(month, month), year].append(float(row["Duration"]))

means = [sum(v) / len(v) for v in days.values()]
out = {"days": len(days), "codas": sum(map(len, days.values())), "mean_duration": sum(means) / len(means)}
print(out)
with open(sys.argv[2], "w") as f:
    json.dump(out, f)
