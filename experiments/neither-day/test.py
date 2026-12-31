"""Small synthetic checks. No archive access required."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import match
from score import mask, vote


def marks(t):
    return match.links.Marks(np.array(t), np.tile([1., 0., 0.], (len(t), 1)), None)


def main():
    seq = np.arange(150000, 200000, 10000)
    t = (*seq, 8000, 14000)

    def view(delta, extra):
        return (seq[0]-delta, *seq[1:], 8000+extra, 22000)

    a, b, c = view(22, 97), view(23, 96), view(24, -97)
    assert vote(t, a, b, mask(t, a, b))["combined"] == 1
    d = vote(t, b, c, mask(t, b, c))
    assert d["rejected"] and d["combined"] == 1 and not d["both"] and not d["veto"]
    assert vote(t, b, c, (6,))["combined"] == 0
    assert mask(t, b, (*c[:5], 0, 0)) == ()
    assert vote(t, b, view(23, -96), (5, 6))["combined"] == 0
    assert vote(t, c, view(32, 1920), (5,))["early"] == 2
    assert vote(t, (*b[:6], 14096), c, (5, 6))["both"] == 1
    assert match.predicts(seq + [0, 0, -64, 0, 0], seq)
    assert not match.predicts(seq + [0, 0, 65, 0, 0], seq)
    assert match.clean(marks(seq), seq)
    assert not match.clean(marks(sorted([*seq, seq[1]+2400])), seq)
    edge = marks([seq[0]-2400, *seq, seq[4]+38400])
    assert match.detail({"x": edge}, "x", seq)[-2:] == (2400, 38400)
    bank = match.Bank({"F001": [seq+[96, 0, 0, 0, 0], seq+[97, 0, 0, 0, 0]]})
    assert len(list(bank.candidates(marks(seq), seq))) == 1
    assert not list(bank.candidates(marks(sorted([*seq, seq[0]+192])), seq))
    days = sorted({d for k, d in match.DAYS.items() if k.startswith("F")})
    files = [k for k, d in match.DAYS.items() if d in days]
    f = files[0]
    g = next(k for k in files if match.DAYS[k] != match.DAYS[f])
    opts = [(12, f, 5, "A"), (10, f, 7, "B"), (9, g, 6, "C")]
    assert not list(match.pairs(opts[:2]))
    assert list(match.pairs(opts)) == [("first", (f, "A"), (g, "C")),
                                        ("closest", (g, "C"), (f, "B"))]
    print("boundary checks passed")


if __name__ == "__main__":
    main()
