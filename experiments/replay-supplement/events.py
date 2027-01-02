"""Offline cross-check. Optional argument points to the parent directory of inputs.jsonl."""

import json
import statistics
import sys
from decimal import Decimal as D
from pathlib import Path

p = Path(__file__).parent
q = Path(sys.argv[1]) if len(sys.argv) > 1 else p
data = dict(map(json.loads, (q / "inputs.jsonl").read_text().splitlines()))
ref = {(k, D(t)) for k, t, *_ in data["compare/S01/motion/join"]}
rows = [
    (k, D(t), g) for k, t, _, _, g in data["recount4576/sum/motion/join"] if k != "103a"
]
clocks = list(map(json.loads, (p / "times.jsonl").read_text().splitlines()))
for i, n in [(2, 581), (3, 580), (4, 582)]:
    clock = {(r[1], D(r[2])): D(r[i]) for r in clocks}
    hits = [g for k, t, g in rows if (k, clock.get((k, t), t)) in ref]
    assert len(hits) == n
    print("clock", i, n, statistics.mean(hits))
for mode in ("motion", "retrospective", "strict", "output"):
    results = []
    for label in ("S19", "S01"):
        key = f"compare/{label}/{mode}/join"
        if key in data:
            rr = data[key]
        else:
            n, total, g = json.loads((p / "additional.json").read_text())[key]
            results.append([total / n, g / n, (total - g) / (n - 1)])
            continue
        e = [g for k, t, _, _, g in rr if k == "106a" and D(t) == D("10013.6878")]
        assert len(e) == 1
        total = sum(r[-1] for r in rr)
        results.append(
            [total / len(rr), e[0] / len(rr), (total - e[0]) / (len(rr) - 1)]
        )
    a, b = results
    print(mode, b[0] - a[0], b[1] - a[1], a[2], b[2])
