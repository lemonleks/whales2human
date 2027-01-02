"""Recount from the CSVs with a chronological event sweep and direct maximization."""
import csv
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from math import fsum, log2
from pathlib import Path

here = Path(__file__).resolve().parent
data = Path(sys.argv[1])
# The scorer checks all input hashes before we open the same files.
output = subprocess.check_output([sys.executable, "-IB", here / "score.py", data, "--cases"],
                                 text=True)
expected = {}
for line in output.splitlines():
    if line.startswith("case "):
        _, tag, prev, q, last, y, p, flag, options, hits = line.split()
        expected[int(q)] = (tag, int(prev), int(last), int(y), float(p), flag == "keep", options, hits)


def table(path):
    with path.open(encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def category(k):
    return 3 if k < 3 else 8 if k > 8 else k


stops = dict(zip("106a 114b 119a 061b 078a 085a 090b".split(),
                 [30625, 23360, 33440, 26800, 35570, 34230, 32455]))
names, suspect = {}, set()
for i, row in enumerate(table(data / "dialogues.csv"), 2):
    if row["REC"].startswith("sw061b"):
        time = Decimal(row["TsTo"])
        names[time] = row["REC"]
        if i in (52, 129):
            suspect.add(time)

bad = {901, 902, 903, 904} | {int(r["line"]) for r in table(data / "rows.csv")}
for r in table(Path("tools/coda-pairs.csv")):
    if r["table"] == "S19A":
        bad.update([int(r["line"]), int(r["other_line"])])

sections = defaultdict(list)
tracks = defaultdict(list)
targets = {}
for i, r in enumerate(table(data / "retag.csv"), 2):
    tag = r["Tag"]
    if tag[2:5] not in {s[:3] for s in stops}:
        continue
    t, n = Decimal(r["TsTo"]), int(Decimal(r["nClicks"]))
    section = names[t] if r["REC"] == "sw061b00" else r["REC"]
    own = r["Focal"] == "1.0"
    if own:
        targets[i] = category(n)
    if tag == "sw061b" and t in suspect:
        bad.add(i)
    gaps = []
    for j in range(1, min(41, n)):
        g = Decimal(r["ICI" + str(j)] or 0)
        if g < Decimal(".015"):
            bad.add(i)
        if g <= 0:
            break
        gaps.append(g)
    if len(gaps) != n - 1 or t + sum(gaps) >= stops.get(tag[2:], 0):
        bad.add(i)
    for k, at in enumerate(accumulate([t] + gaps), 1):
        sections[tag, section].append((at, i, k))
        tracks[tag].append((at, own, i))

# A mark has an opposite-role neighbour iff it has one on a directional sweep.
for track in tracks.values():
    for reverse in (False, True):
        recent = {}
        for at, role, i in sorted(track, reverse=reverse):
            if (not role) in recent and abs(at - recent[not role]) <= Decimal(".001"):
                bad.add(i)
            recent[role] = at

verified = []
for (tag, rec), stream in sections.items():
    history, last_seen = [], {}
    ordered = sorted(stream)
    # Process a start query before any mark at the same instant.
    events = sorted((at, i not in targets or k != 1, i, k) for at, i, k in ordered)
    for t, _, q, k in events:
        if q in targets and k == 1:
            if history:
                prev = history[-1][1]
                L = last_seen[prev][0]
                if t - L <= 30:
                    used = [i for start, i in history if start >= t - 60]
                    hist = [category(last_seen[i][1]) for i in used]
                    y = targets[q]
                    p = (1 + hist.count(y) + (6 + len(hist)) * (hist[-1] == y)) / (12 + 2*len(hist))
                    gap = [(s, i, category(j)) for s, i, j in ordered
                           if L < s < t and i not in targets]
                    latest = {i: (s, c) for s, i, c in gap}
                    offer = sorted((s, i, c) for i, (s, c) in latest.items())
                    opt = ",".join(f"{i}={c}" for s, i, c in offer) or "-"
                    keep = bad.isdisjoint([q, prev, *used, *latest])
                    hits = [offer[-1][2] == y, any(c == y for _, _, c in offer),
                            y == 5, any(c == y for _, _, c in gap)] if gap else []
                    bits = "".join(str(int(h)) for h in hits) or "-"
                    assert expected.pop(q) == (tag, prev, hist[-1], y, round(p, 12), keep, opt, bits), q
                    verified.append((tag[2:5], p, keep, hits))
            history.append((t, q))
        last_seen[q] = t, k
assert not expected and len(verified) == 991


def maximum(panel, index, skip=0):
    sizes = Counter(day for day, *_ in panel)
    wins, losses = [], []
    for day, p, _, hits in panel:
        if hits:
            if hits[index]:
                wins.append((p, sizes[day]))
            else:
                losses.append(sizes[day])
    cost = fsum(1/n for n in sorted(losses)[skip:])

    def value(w):
        positive = fsum((log2(p*(1-w) + w) - log2(p))/n for p, n in wins)
        return (positive + (cost * log2(1-w) if cost else 0)) / len(sizes)

    lo, hi = 0., 1.
    for _ in range(70):
        a, b = (2*lo+hi)/3, (lo+2*hi)/3
        if value(a) > value(b):
            hi = b
        else:
            lo = a
    return max(value(0), value((lo+hi)/2), value(1) if not cost else 0)


for name, panel in (("all", verified), ("guard", [v for v in verified if v[2]])):
    result = (here / "result.txt").read_text().splitlines()
    fields = next(s.split() for s in result if s.startswith(name + " "))
    counts = [sum(h[i] for _, _, _, h in panel if h) for i in range(4)]
    best = [maximum(panel, i) for i in range(4)]
    assert counts == list(map(int, fields[6:10]))
    assert all(abs(x - float(r)) < 5.1e-9 for x, r in zip(best, fields[14::3]))
    print(name, len(panel), counts, "maxima", *(f"{x:.8f}" for x in best))
    for s in (here / "skips.txt").read_text().splitlines():
        if s.startswith("skips " + name + " "):
            _, _, test, count, before, after, *_ = s.split()
            boundary = .02 if test == "threshold" else best[2]
            a, b = [maximum(panel, 1, int(count) - delta) for delta in (1, 0)]
            assert a < boundary < b and max(abs(a-float(before)), abs(b-float(after))) < 5.1e-9
            print("verified", test, count)
print("All 991 previous calls, target probabilities, offers, hits and retention decisions agree.")
