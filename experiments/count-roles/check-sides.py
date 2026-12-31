"""Independent selection from T-3092's second parser and section end index."""
import contextlib
import io
import runpy
from bisect import bisect_left
from itertools import pairwise
from pathlib import Path

with contextlib.redirect_stdout(io.StringIO()):
    data = runpy.run_path(str(Path(__file__).with_name("check.py")))
start, end, label = (data[key] for key in ("start", "end", "label"))
for relaxed in (False, True):
    triples = []
    for (tag, rec), marks in data["by_record"].items():
        own = sorted((start[i], i) for i, focal in marks if focal)
        other = sorted((end[i], i) for i, focal in marks if not focal)
        for (_, p), (t, q) in pairwise(own):
            j = bisect_left(other, (t,)) - 1
            if j < 0 or not 0 < t - end[p] <= 30 or other[j][0] <= end[p]:
                continue
            a = other[j][1]
            if data["screen"](tag, p, a, q) != "keep":
                continue
            if relaxed or not any(i != a and s > end[p] and start[i] < t for s, i in other):
                triples.append((p, a, q))
    before = sum(label[p] == label[a] for p, a, q in triples)
    after = sum(label[q] == label[a] for p, a, q in triples)
    joins = [(a, q, b) for _, a, q in triples for p, b, _ in triples if p == q]
    print("strict" if relaxed else "primary", len(triples), before, after, len(joins),
          sum((label[a] == label[q]) - (label[b] == label[q]) for a, q, b in joins))
