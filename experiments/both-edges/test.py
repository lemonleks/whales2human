"""Boundary checks from synthetic marks. No network or archive files."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match
import score


def marks(seq):
    return match.links.Marks(np.array(seq), np.tile([1., 0., 0.], (len(seq), 1)), None)


def main():
    v = np.arange(150000, 200000, 10000)
    t = [*v, 8000, 11000]

    def witness(err, left, right):
        return [v[0]+err, *v[1:], left, right]

    both = witness(23, 8096, 10904)
    after = witness(23, 8097, 10904)
    miss = witness(23, 8097, 10903)
    exact = witness(22, 7000, 7000)
    assert score.vote(t, exact, both)["confirm"] == 1
    assert score.vote(t, both, miss)["confirm"] == 1
    assert score.vote(t, miss, both)["confirm"] == 2
    d = score.vote(t, both, after)
    assert d["old"] == d["confirm"] == 0 and d["both"] == 1  # no new winner
    d = score.vote(t, after, miss)
    assert d["old"] == 1 and d["confirm"] == 0
    d = score.vote(t, both, witness(23, 0, 7000))
    assert d["sides"] == d["old"] == 1 and not d["confirm"]
    d = score.vote(t, witness(23, 11000, 8000), miss)
    assert not d["old"] and d["reverse_confirm"] == 1
    assert match.clean(marks(v), v)
    assert not match.clean(marks(sorted([*v, v[1]+2400])), v)
    assert match.predicts(v+[0, 0, 64, 0, 0], v)
    assert not match.predicts(v+[0, 0, -65, 0, 0], v)
    edge = marks([v[0]-2400, *v, v[4]+38400])
    assert match.detail({"x": edge}, "x", v)[-2:] == (2400, 38400)
    keys = [k for k in score.DAY if k.startswith("V509")]
    f = keys[0]
    g = next(k for k in keys if score.DAY[k] != score.DAY[f])
    h = next(k for k in keys if score.DAY[k] not in (score.DAY[f], score.DAY[g]))
    bank = match.Bank({f: [v], g: [v+[96, 0, 0, 0, 0], v+[97, 0, 0, 0, 0]], "V679_001": [v]})
    assert len(list(bank.candidates(f, marks(v), v))) == 1
    assert not list(bank.candidates(f, marks(sorted([*v, v[0]+192])), v))
    options = [(11, g, 1, "A"), (10, g, 2, "B"), (9, h, 3, "C")]
    assert not list(match.pairs(options[:2], []))
    assert list(match.pairs(options, [])) == [("first", (g, "A"), (h, "C")),
                                              ("closest", (h, "C"), (g, "B"))]
    assert list(match.pairs(options, [("S", v)]))[0][2] == (g, "A")
    grid = np.zeros((3, 240))
    assert match.excess({"f": grid, "g": grid}, ("f", v), ("g", v+109)) > 10
    assert match.excess({"f": grid, "g": grid}, ("f", v), ("g", v+108)) <= 10
    weights = {"a": np.array([2, 0]), "b": np.array([3, 1]), "c": np.array([1, 0])}
    rows = [dict(dates=("a", "b"), confirm=1), dict(dates=("a", "c"), confirm=0)]
    values = score.fraction(rows, weights)
    assert values[0] == 75 and np.isnan(values[1])

    # Through the actual cone, train and date filters with both sides observed.
    def recording(r):
        return marks([r[0]-r[5], *r[:5], r[4]+r[6]])

    for sample, answer in [(both, 1), (after, 0)]:
        _, pairs = match.match({f: recording(t), g: recording(sample), h: recording(miss)}, {})
        target, = [dict(zip(match.FIELDS, row)) for row in pairs
                   if row[0] == "first" and row[1] == f and row[4] == v[2]]
        verdict = score.vote(*(score.times(target, key) for key in ("target", "one", "two")))
        assert verdict["passes"] == 0 and verdict["sides"] == 2
        assert verdict["old"] == 1 and verdict["confirm"] == answer
    print("Boundary and resampling checks passed")


if __name__ == "__main__":
    main()
