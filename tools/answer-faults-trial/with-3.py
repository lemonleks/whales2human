"""How long do five-click codas last on a typical recording day in S19A?
Run from the project folder: python3 -I PATH/score.py dswp-2014-2016-retagged-maor-2025.csv OUT.json"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, "tools")
import coda_pairs

# fault coda-two-dates: Hebrew month names become numbers before grouping, so one day counts once.
# fault coda-second-tag: rows listed by coda_pairs.second are left out, so every coda counts once.
# fault coda-shared-click: five-click echoes listed as another whale are left out; voices are not timed against each other.
# fault coda-odd-rows: rows with a gap under 15 ms (a click entered twice) are not five clicks and are left out.
# fault dialogue-lost-clicks: rows 52 and 129 hold 21 and 20 clicks, so neither enters this five-click score.
# fault s06-skipped-seconds: no time is set beside movement or another click list, only Duration is used.
# fault coda-surface-gap: no silence is inferred, but codas missing near the surface may still shift the mean.
# fault coda-numbers-restart: the Whale field is not read and no whale is followed.
# fault coda-ipi-of-others: the IPI fields are not used to tell voices apart.
# fault coda-loudness-label: the Focal label is not used, the score makes no claim about who called.
# fault s19a-133b-focal: no tag is counted as silent or calling, the codas of sw133b count like any others.
# fault coda-two-wearers: nothing is credited to a wearer, and the repeat on the second tag is left out.
# fault s19a-notebook: no model or benchmark from the published notebook is used.

CLICKS = 5
HEBREW_MONTHS = {"מרץ": "03", "מאי": "05"}  # the only two in this file
ECHOES = {902, 904, 3786, 3788}  # file lines, header is 1: theories/current/second-voice.md, its rows 900, 902, 3784, 3786 from 0

# the line numbers above and in coda_pairs hold for this version of the table only
if coda_pairs.FILES.get(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()) != "S19A":
    sys.exit("not the published S19A table")
skip = coda_pairs.second("S19A") | ECHOES
days = defaultdict(list)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for line, row in enumerate(csv.DictReader(f), 2):
        if line in skip or not row["nClicks"].strip() or int(float(row["nClicks"])) != CLICKS:
            continue
        if min(float(row[f"ICI{k}"]) for k in range(1, CLICKS)) < 0.015:
            continue
        date = row["Date"].strip()
        for name, number in HEBREW_MONTHS.items():
            date = date.replace(name, number)
        days[date].append(float(row["Duration"]))

means = [sum(v) / len(v) for v in days.values()]
out = {"days": len(days), "codas": sum(map(len, days.values())), "mean_duration": sum(means) / len(means)}
print(out)
with open(sys.argv[2], "w") as f:
    json.dump(out, f)
