"""Agreement, reversal, missing sides and inclusion through the actual search."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match
import score


def marks(seq):
    return match.links.Marks(np.array(seq), np.tile([1., 0., 0.], (len(seq), 1)), None)


def trial(left, right):
    seq = np.array([70000, 79000, 89000, 99500, 110500])
    def with_edges(l, r, shift=0):
        return marks(np.array([seq[0]-l, *seq, seq[-1]+r])+shift)
    data = {"A001": with_edges(8100, 12300), "B001": with_edges(left, right),
            "F001": with_edges(12300, 8100, 160000)}
    _, rows = match.build(data)
    table = [dict(zip(match.FIELDS.split(), row, strict=True)) for row in rows]
    return list(score.cases(table))


def main():
    for left, right, expected in [(8100, 12300, 2), (12300, 8100, 0), (9300, 9300, 1)]:
        data = trial(left, right)
        d, = score.select(data, True)
        assert d["middle"] == 89000 and d["a"] == 1
        assert list(score.points(d, True)) == [expected, 0]
        assert score.points(d, False)[1:].tolist() == [2, 2, 2, 0, 0, 0, 2, 0]
        assert score.select([dict(d, middle=90000, b=1), d])[0] == d
        assert score.select([dict(d, f=None, middle=88000), d], True)[0] == d
        assert score.points(dict(d, a=0), True).tolist() == [1, 1]
    assert not score.select(trial(2399, 12300))
    assert score.select(trial(2400, 38400))
    v = np.arange(70000, 120000, 10000)
    assert match.clean(marks(v), v)
    assert not match.clean(marks(sorted([*v, v[1]+2400])), v)
    assert match.predicts(v+[0, 0, -64, 0, 0], v)
    assert not match.predicts(v+[0, 0, 65, 0, 0], v)
    bank = match.Bank({"F001": [v+[96, 0, 0, 0, 0], v+[97, 0, 0, 0, 0]]})
    assert len(list(bank.candidates(marks(v), v))) == 1
    assert not list(bank.candidates(marks(sorted([*v, v[0]+192])), v))
    assert score.gain(np.array([[0.75, 0.5, 1], [0.5, 0.25, 0]])).tolist() == [-25, 25]
    print("Order, grouping and boundary checks passed")


if __name__ == "__main__":
    main()
