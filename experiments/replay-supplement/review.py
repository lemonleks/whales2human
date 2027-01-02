import io
import json
import runpy
import statistics
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal as D
from pathlib import Path

with redirect_stdout(io.StringIO()):
    m = runpy.run_path(str(Path(__file__).with_name("replay.py")))
score = m["score_path"]
old, new = m["d"]["path"]
pair = "078c:1475/078a:1334"
for rows in (old, new):
    a, d, _, g = score(rows)
    omitted = score([r for r in rows if r[2] != "078"])[0]
    if abs(omitted - (-4.457118 if rows is old else -4.459524)) > 1e-6:
        raise ValueError("date deletion")
    print(
        a,
        omitted,
        statistics.stdev(d.values()) / 3**0.5,
    )
print(
    g[pair] / 3 / sum(r[2] == "078" for r in new),
    score([r for r in new if pair not in r[:2]])[0],
)
data = dict(
    map(json.loads, Path(__file__).with_name("inputs.jsonl").read_text().splitlines())
)
ref = {(k, D(t)) for k, t, *_ in data["compare/S01/motion/join"]}
rows = data["recount4576/sum/motion/join"]
# Derived split times before the six-place export, for all affected B onsets.
times = [
    ("061b", "14510.7895166"),
    ("061b", "14512.2343833"),
    ("061b", "16984.0614167"),
    ("061b", "24976.7128"),
    ("085a", "1928.679947"),
    ("085a", "9404.51315"),
    ("085a", "9405.6451333"),
    ("085a", "20617.8331161"),
]
raw = {(k, round(D(t), 6)): D(t) for k, t in times}
for precise in (False, True):
    hits = [
        g
        for k, t, _, _, g in rows
        if k != "103a" and (k, raw.get((k, D(t)), D(t)) if precise else D(t)) in ref
    ]
    print("full precision", precise, len(hits), statistics.mean(hits))
    if abs(
        statistics.mean(hits) - (-0.00386457426 if precise else -0.00391548876)
    ) > 1e-9 or len(hits) != 581 - int(precise):
        raise ValueError("clock")


def index(label, n):
    return {
        (r[0], D(r[1])): r for r in data["compare/" + label + "/retrospective/join"][:n]
    }


left = index("S19", 584)
for n in [399, 602]:
    right = index("S01", n)
    both = left.keys() & right.keys()
    shared = sum(abs(D(left[k][2]) - D(right[k][2])) <= D(".001") for k in both)
    delta = statistics.mean(r[-1] for r in right.values()) - statistics.mean(
        r[-1] for r in left.values()
    )
    print(n, Counter(k[0] for k in right), shared, delta)
    if (
        abs(delta - ({399: 0.017983394608, 602: 0.017126899167}[n])) > 1e-9
        or shared != {399: 380, 602: 575}[n]
    ):
        raise ValueError("prefix")
