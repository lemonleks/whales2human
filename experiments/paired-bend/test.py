"""Directional tempo correction for the companion's ten-second depth."""
from collections import Counter, defaultdict
from math import floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deep-coda-gap-attribution"))
import score as parent


class Past(parent.Record):
    def sample(self, second):
        return float(self.depth[floor(second * self.rate)])


def errors(x, direction, shape):
    old, recent, now, future = x
    travel = now - old
    step = direction * shape
    changes = [travel, travel + step, travel - step, travel + direction,
               travel - direction, 2 * (now - recent)]
    return np.abs(np.maximum(0, now + np.array(changes)) - future)


def fmt(row):
    return " ".join(f"{x:.6f}" for x in row)


def panel(name, records, codas, edge=0, lag=0, spaced=False):
    gates, cases = parent.screens(codas, records, edge)
    lookup = {cue.row: (tag, cue) for tag, cues in codas.items() for cue in cues}
    averages = {}
    used = set()
    for date, a, b, *_ in parent.cfg.PAIRS:
        rows = []
        for (day, line), (c, t, r, u) in cases.items():
            if day != date:
                continue
            tag, cue = lookup[line]
            gaps = cue.intervals
            shape = (gaps[0] > gaps[-1]) - (gaps[0] < gaps[-1])
            assert c.rate == r.rate == 10
            i, j = floor(t*10) - lag*10, floor(u*10) - lag*10
            direction = int(np.sign(float(c.depth[i]) - float(r.depth[j])))
            x = r.depth[j + np.array([-100, -50, 0, 100])].astype(float)
            rows.append((t if tag == a else u, line, shape, direction,
                         errors(x, direction, shape)))
        last = -np.inf
        losses, shapes = [], Counter()
        for time, line, shape, direction, loss in sorted(rows):
            if spaced and time - last < 21:
                continue
            last = time
            shapes[shape] += 1
            used.add(line)
            losses.append(loss)
            if name == "nominal":
                print("case", date, line, shape, direction, fmt(loss))
        assert losses
        averages[date] = np.mean(losses, axis=0)
        print(name, date, *(gates[date][k] for k in parent.cfg.GATES),
              len(losses), *(shapes[s] for s in (1, -1, 0)), fmt(averages[date]))
    print(name, "mean", fmt(np.mean(list(averages.values()), axis=0)))
    if name == "nominal":
        for date in averages:
            print("omit", date, fmt(np.mean([v for d, v in averages.items() if d != date], axis=0)))
    return used


def main(csv, folder):
    assert errors([5, 5, 5, 6], 1, 1).tolist() == [1, 0, 2, 0, 2, 1]
    assert errors([5, 5, 5, 4], 1, 1).tolist() == [1, 2, 0, 2, 0, 1]
    assert errors([1, 0, 0, 0], -1, 1).max() == 0
    parent.require_pin(csv, parent.cfg.S19A)
    codas, _ = parent.read_codas(csv)
    records = parent.read_records(folder)
    print("errors: travel tempo reverse toward away recent")
    print("counts: listed unmasked unique mapped covered deep separated used tighter wider tied")
    base = panel("nominal", records, codas)
    assert len(base) == 57
    past = {tag: Past(v.depth, v.rate) for tag, v in records.items()}
    for name, args in (("floor", {}), ("early", dict(edge=-1)), ("late", dict(edge=1)),
                       ("spaced", dict(spaced=True)), ("placebo", dict(lag=30))):
        result = panel(name, past if name == "floor" else records, codas, **args)
        print(name, "removed", sorted(base-result), "added", sorted(result-base))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
