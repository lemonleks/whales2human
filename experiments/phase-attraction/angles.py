"""Sensitivity of the planned forecast over all preferred phases. See angles.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def forms(test):
    """H and M losses are y*Qy. Solve for every training basis vector."""
    result = []
    expected = test.errors(test.y)
    for j, x in enumerate([test.h, np.column_stack([test.h, test.x])]):
        r = np.eye(len(x), dtype=complex)
        for group in np.unique(test.groups):
            hold = test.groups == group
            fit = ~hold
            wt = score.weights(test.groups[fit], test.days[fit])
            r[np.ix_(hold, fit)] = -score.ridge(
                x[fit], np.eye(fit.sum()), x[hold], wt, False)
        np.testing.assert_allclose(r @ test.y, expected[:, j], atol=1e-10, rtol=0)
        result.append((r.conj().T * test.wt) @ r)
    return result


def split(rows):
    """Bisect the coordinate with the larger term in the displacement bound."""
    columns = np.where(np.sqrt(2)*rows[:, 2] > rows[:, 3], 0, 1)
    idx = np.arange(len(rows))
    rows[idx, columns+2] /= 2
    plus = rows.copy()
    plus[idx, columns] += rows[idx, columns+2]
    rows[idx, columns] -= rows[idx, columns+2]
    return np.vstack([rows, plus])


def search(test, h, m, fixed=None):
    z = np.array([r.z for r in test.cases])
    q = np.abs(z)/(1+np.abs(z))
    centre, radius = (np.pi/4, np.pi/4) if fixed is None else (np.arcsin(fixed), 0.)
    pending = np.array([[centre, np.pi, radius, np.pi]])
    best = -np.inf
    count = 0
    cap = 1_000_000
    cache = None
    while len(pending) and count < cap:
        next_round = []
        for start in range(0, len(pending), 512):
            cells = pending[start:start+min(512, cap-count)]
            if not len(cells):
                break
            count += len(cells)
            alpha, phi, a, p = cells.T
            d = np.sin(alpha) if fixed is None else np.full(len(cells), fixed)
            w, _ = score.plants(z, d[:, None], phi[:, None])
            y = test.y + (w-z)/(1+np.abs(z))
            yh, ym = y @ h.T, y @ m.T
            lh = np.sum(y.conj()*yh, axis=1).real
            lm = np.sum(y.conj()*ym, axis=1).real
            gain = 1-lm/lh
            k = np.argmax(np.where(d < 1, gain, -np.inf))
            if d[k] < 1 and gain[k] > best:
                best, witness = gain[k], (d[k], phi[k])
            # These thresholds never go down, so earlier exclusions remain valid.
            upper = best+.0005
            if best < .02:
                upper = min(upper, .02)
            if upper != cache:
                bound = q @ np.abs(m - (1-upper)*h) @ q
                cache = upper
            radius = np.sqrt(2)*a + p
            lower_h = lh - 2*radius*(np.abs(yh) @ q)
            linear = 2*radius*(np.abs(ym - (1-upper)*yh) @ q)
            lower_gap = lm - (1-upper)*lh - linear - radius**2*bound
            keep = (lower_h <= 1e-9) | (lower_gap <= 1e-9)
            if keep.any():
                next_round.append(split(cells[keep]))
        if count == cap:
            break
        pending = np.vstack(next_round) if next_round else []
    print("d", fixed, "rectangles", count, "witness d,phi", tuple(map(float, witness)))
    print("max gain lower", best, "upper", upper if not len(pending) else "unresolved")
    reset, _ = score.plants(z, *witness)
    observed = score.changed_pitch(test, reset, False)
    lh, lm = test.wt @ (np.abs(test.errors(observed, check=True))**2)
    np.testing.assert_allclose(best, 1-lm/lh, atol=1e-9, rtol=0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: angles.py DATA")
    folder = Path(sys.argv[1])
    score.verify(folder)
    sys.path.insert(0, str(score.ROOT/"tools"))
    panels = score.panels(folder)
    active = score.dates(panels[12, 0]) & score.dates(panels[12, 30])
    cases = score.disjoint([r for r in panels[12, 0] if r.day in active])
    if len(cases) != 292:
        raise ValueError("wrong disjoint panel")
    for excluded in [None] + list(range(len(score.GROUPS))):
        print("omission", "none" if excluded is None else score.GROUPS[excluded])
        test = score.Forecast([r for r in cases if r.group != excluded])
        test.report(False)
        h, m = forms(test)
        for fixed in (.5, .8, None):
            search(test, h, m, fixed)
