"""Check reset histories from untouched rows, and rescore held losses by day."""

from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import borders
import check
import influence
import run


def verify(raw, links, meta, split):
    # Independent grouping by exact Bout string. No REC name generation.
    expected = [dict(r, REC=(r["REC"], r["Bout"])) for r in raw] if split else raw
    counts, found = check.recount(expected, links)
    rows = borders.divide(raw) if split else raw
    cases, reciprocal, _ = borders.sample(rows, links, meta)
    actual = {r["line"]: (*r["forms"], ("B", "A", "other")[r["y"]]) for r in cases}
    assert found == actual and len(cases) == (536 if split else 628)
    print("split" if split else "published", sorted(counts.items()))
    # Replay the frozen evaluator with the same models but its own grouping.
    text = StringIO()
    with redirect_stdout(text):
        run.evaluate(cases, reciprocal)
    values = influence.losses(cases)
    checks = 0
    for line in text.getvalue().splitlines():
        if line.startswith("omit "):
            _, block, *losses = line.split()
            by_day = defaultdict(list)
            for case, loss in zip(cases, values, strict=True):
                if case["block"] != block:
                    by_day[case["day"]].append(loss)
            means = [np.mean(v, axis=0) for v in by_day.values()]
            for col in range(3):
                score = math.fsum(v[col] for v in means) / len(means)
                assert abs(float(losses[col]) - score) < 5.1e-9
            checks += 1
    assert checks == 11 and text.getvalue().rstrip().endswith("FAIL")
    print(checks, "original equal-date triplets reproduced")
    return [r for r in cases if r["day"] != "2015-03-02"]


if __name__ == "__main__":
    args = run.inputs(*sys.argv[1:])
    a, b = [verify(*args, flag) for flag in (False, True)]
    assert a == b and len(a) == 262
    print(len(a), "unchanged cases when 2 March leaves both training and testing")
