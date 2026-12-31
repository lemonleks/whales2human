"""find.py: name the rows of S19A in which a click is entered twice and the rows that S01 lists as two or three codas.

  python3 -I find.py S19A.csv S01.csv > rows.csv

S19A.csv is dswp-2014-2016-retagged-maor-2025.csv, S01.csv is sperm-whale-dialogues.csv.
line    line of S19A, the header is line 1
listed  its nClicks
twice   how many clicks it counts again because the same click, less than 1 ms later, is entered once more
clicks  its clicks without these. Several numbers: S01 has a row for each part.
s01     nClicks of the rows of S01 with these clicks, "-" if S01 has none
A part is a row of S01 with the same tag and the same Whale of which every click lies within 2 ms of a click of the S19A
row. sw133a stands 7446.3355 s later in S01. Line 3228 is named by hand: S01 writes its second and third part 0.65 s
later than the gaps of S19A say, with the same gaps inside."""
import csv, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mend import ONE, again, once

LATE = {3228: .66}                                              # seconds that the later parts may stand off


def main(s19a, s01):
    read = lambda f: list(csv.DictReader(open(f, encoding="utf-8-sig", newline="")))
    other = defaultdict(list)
    for r in read(s01):
        tag = r["REC"].split("_")[0][:6]; t = [float(r["TsTo"]) - (7446.3355 if tag == "sw133a" else 0)]; n = int(float(r["nClicks"]))
        for i in range(1, n):
            gap = float(r[f"ICI{i}"] or 0)
            if gap >= ONE: t.append(t[-1] + gap)
        other[tag, r["Whale"]].append((t, n))
    out = csv.writer(sys.stdout, lineterminator="\n"); out.writerow("line listed twice clicks s01".split())
    for line, r in enumerate(read(s19a), 2):
        at, _ = once(r); start = float(r["TsTo"]); at = [start + x for x in at]; double = again(r); parts = []
        for t, n in other[r["Tag"], r["Whale"]]:
            slack = LATE.get(line, 0) if t[0] > start + .002 else 0
            if t[0] < start - .002 or t[0] > at[-1] + slack: continue
            shifts = [0.] if not slack else [a - t[0] for a in at if 0 <= t[0] - a <= slack]
            if any(all(min(abs(x + s - a) for a in at) <= .002 for x in t) for s in shifts): parts.append((t[0], len(t), n))
        parts.sort()
        if not double and len(parts) < 2: continue
        clicks = [p[1] for p in parts] if len(parts) > 1 else [len(at)]
        if sum(clicks) != len(at): sys.exit(f"line {line}: {len(at)} clicks, S01 has {clicks}")
        out.writerow([line, r["nClicks"], double, " ".join(map(str, clicks)), " ".join(str(p[2]) for p in parts) or "-"])


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(print(__doc__))
    main(*sys.argv[1:])
