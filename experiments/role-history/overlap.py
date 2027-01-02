"""Compare distributions before reading the paired outcomes."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def primary(data, links):
    with redirect_stdout(StringIO()):
        panel = run.panel(run.setup(data, links), run.D(".205"), False)
    assert len(panel) == 123
    return panel


def counts(b, group, roles):
    """Integer histograms, unweighted then latest other then all others."""
    others = roles != b
    latest = roles[others][-1]
    hist = np.bincount(group, minlength=5)
    extra = np.bincount(group[roles == latest], minlength=5)
    all_extra = np.bincount(group[others], minlength=5)
    return hist, hist + extra, hist + all_extra


def contrast(b, group, roles):
    _, latest, others = counts(b, group, roles)
    return latest * others.sum() != others * latest.sum()


def flags(view):
    _, cat, b, _, _, group, roles, _ = view
    changed = contrast(b, group, roles)
    multiple = len(set(roles) - {b}) >= 2
    assert multiple or not changed.any()
    return multiple, changed.any(), changed[cat]


def audit(obs):
    print("day paired condition a b both either")
    for day in [*sorted({d for d, _ in obs}), None]:
        mask = np.array([[flags(v) for v in pair] for d, pair in obs
                         if day is None or day == d])
        for column, condition in enumerate(("multiple", "structural", "realized")):
            a, b = mask[:, :, column].T
            print(day or "all", len(mask), condition,
                  sum(a), sum(b), sum(a & b), sum(a | b))


if __name__ == "__main__":
    audit(primary(*sys.argv[1:]))
