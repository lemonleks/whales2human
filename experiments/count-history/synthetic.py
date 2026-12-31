"""Balanced toy returns through the same eligibility and date fits."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import model, score


def call(t, n, focal, line):
    return dict(start=t, end=t+.6, n=n, dur=.6, focal=focal, row=line,
                date=day, ici=[.6/(n-1)]*(n-1))


for copy in (False, True):
    records = {}
    for day in sorted(set(model.DEV.values())):
        tag = next(t for t, d in model.DEV.items() if d == day)
        for i in range(20):
            q = 4 + i % 2
            line = 4 * len(records) + 2
            records[tag, i] = [call(0, 5, True, line), call(1, q if copy else 5, False, line+1),
                               call(2, q, True, line+2), call(3, 5, False, line+3)]
    model.mark_disputed(records)
    ops, _ = model.opportunities(records, model.DEV)
    assert all(not o["cur"]["disputed"] and not o["prev"]["disputed"] for o in ops)
    score("copy" if copy else "constant", ops, model.plain_streams(records),
          {o["cur"]["row"] for o in ops})
