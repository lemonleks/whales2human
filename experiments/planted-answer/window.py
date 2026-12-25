"""Check chosen after the score: is the yardstick in time good only because it looks exactly where the answer was put?

  python3 -I window.py WORK            the test of aimed.py with other windows, five plants and five shams of size 0.3, 199 turns
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aimed  # noqa: E402

for low, high in ((2, 4), (1, 3), (0, 5), (1, 8), (3, 6)):
    def soon(rec):
        n = 0
        for i, (t, w, _) in enumerate(rec):
            u = next((u for u, x, _ in rec[i + 1:] if x != w and u > t), None)
            n += u is not None and low <= u - t <= high
        return n
    aimed.soon = soon
    row = []
    for end in ("", "-sham"):
        yes = 0
        for s in range(1, 6):
            recs = aimed.read(Path(sys.argv[1]) / "in" / f"time-0.3-{s}{end}" / "S19A/dswp-2014-2016-retagged-maor-2025.csv")
            yes += aimed.time_test(recs, random.Random(s), 199)["yes"]
        row.append(yes)
    real = aimed.time_test(aimed.read(Path(sys.argv[1]) / "in/plain/S19A/dswp-2014-2016-retagged-maor-2025.csv"), random.Random(1), 199)
    print(f"window {low} to {high} s: yes on {row[0]} of 5 plants, {row[1]} of 5 shams. Real table: {real}", flush=True)
