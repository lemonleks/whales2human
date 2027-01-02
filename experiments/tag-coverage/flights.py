"""Recount the published S2 PDF. Requires PyMuPDF only for text extraction."""
import hashlib
import itertools
from datetime import datetime, timedelta
from pathlib import Path
import re
import sys

import pymupdf

SHA = "18856d0ed79d880ac07802ee5bc9d332d98b5a41de8da7da08b4c1770a1e0825"
pdf = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(pdf).hexdigest() != SHA:
    sys.exit("Unexpected S2 version")
with pymupdf.open(stream=pdf, filetype="pdf") as doc:
    text = doc[0].get_text(sort=True)
rows = []
for m in re.finditer(
    r"(\d\d:\d\d) UTC,?\s+(\w+) (\d+)(?:st|nd|rd|th), (\d{4})\s+"
    r"(Attached\*?|Detached)\s+(?:(\d+)m)?(\d+)s", text
):
    hm, month, day, year, status, minutes, seconds = m.groups()
    stamp = datetime.strptime(f"{hm} {month} {day} {year}", "%H:%M %B %d %Y")
    rows.append((stamp, status, timedelta(seconds=60 * int(minutes or 0) + int(seconds))))
if len(rows) != 20 or len({t for t, _, _ in rows}) != 20:
    sys.exit("Check PDF extraction")
print("attempts", len(rows), "mean flight seconds", sum(d.total_seconds() for _, _, d in rows)/len(rows))
for keep_star in (True, False):
    kept = sorted(row for row in rows if row[1] == "Attached" or (keep_star and row[1] == "Attached*"))
    gaps = []
    for (a, _, x), (b, _, y) in itertools.combinations(kept, 2):
        if a.date() == b.date():
            gaps.append((b-a, a, b, (b+y)-(a+x)))
    print("include starred", keep_star, "attachments", len(kept), "pairs", len(gaps))
    if keep_star:
        print("UTC date, earlier, later, listed gap, take-off scenario")
        for gap, a, b, shifted in sorted(gaps):
            print(a.date(), a.strftime("%H:%M"), b.strftime("%H:%M"), gap, shifted)

# Compare the approximate 40 + 20 second description with March successes.
for tolerance in (0, 6, 30):
    matches = [t.strftime("%d %H:%M") for t, status, d in rows
               if (t.year, t.month) == (2024, 3) and status.startswith("Attached")
               and abs(d.total_seconds() - 60) <= tolerance]
    print("March candidate times within", tolerance, "s of one minute:", matches)
