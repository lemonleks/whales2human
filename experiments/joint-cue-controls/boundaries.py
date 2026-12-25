"""Post hoc T-269. Change REC for draws alone, holding all forecast inputs fixed."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import tempo_following as m


def draws(rows, cyclic, n=10000):
    """Vectorize the same calls to integers as m.rotate. Keep C in native order."""
    rng = np.random.default_rng(m.SEED)
    out = np.empty((n, len(rows)), int)
    if cyclic:
        blocks = audit.groups(rows, ("rec", "role"))
        lengths = np.array([len(ix) for ix in blocks])
        shifts = rng.integers(lengths, size=(n, len(blocks)))
        for i, ix in enumerate(blocks):
            out[:, ix] = np.array(ix)[(np.arange(len(ix))-shifts[:, i, None]) % len(ix)]
    else:
        cells = audit.groups(rows, ("rec", "role", "k"))
        for o in out:
            for ix in cells:
                o[ix] = rng.permutation(ix)
    check = m.rotate if cyclic else audit.sampler(rows, None, False)
    rng = np.random.default_rng(m.SEED)
    for o in out[:10]:
        np.testing.assert_array_equal(o, check(rows, rng))
    return out


def gains(fs, orders):
    """Batched normal equations. Orders never change the training cue multiset."""
    scores = []
    for rows, tr, te, baseline in fs.values():
        y = np.array([c["y"] for c in rows])
        x = np.column_stack(([c["base"] for c in rows], m.cue_values(rows)))
        z = m.standardize(x, x[tr])[0]
        pen = np.eye(z.shape[1])
        pen[0, 0] = 0
        split = np.zeros(len(rows), bool)
        split[te] = True
        assert split[orders[:, te]].all() and not split[orders[:, tr]].any()
        gram = np.tile(z[tr].T @ z[tr] + pen, (len(orders), 1, 1))
        rhs = np.tile(z[tr].T @ y[tr], (len(orders), 1))
        f = z[orders, -1]
        gram[:, -1, :-1] = gram[:, :-1, -1] = f[:, tr] @ z[tr, :-1]
        rhs[:, -1] = f[:, tr] @ y[tr]
        w = np.linalg.solve(gram, rhs[..., None])[..., 0]
        pred = w[:, :-1] @ z[te, :-1].T + w[:, -1:] * f[:, te]
        scores.append(baseline.mean() - np.square(y[te] - pred).mean(axis=1))
    return np.mean(scores, axis=0)


def run(paths):
    sources = [audit.load(m, Path(p), bool(i)) for i, p in enumerate(paths)]
    rec = [{c["row"]: r for r, vc in s.items() for c in vc} for s in sources]
    for a, source in enumerate(sources):
        rows = m.collect(source, m.DEV, m.frequencies(source), Counter())
        fs = m.folds(dict.fromkeys(m.DEV, rows))
        observed = m.mean_gain(m.lodo(fs))
        for b, names in enumerate(rec):
            for cyclic in (False, True):
                controls = [dict(c, rec=names[c["row"]]) for c in rows]
                orders = draws(controls, cyclic)
                null = gains(fs, orders)
                for j in (0, 9, 999, 9999):
                    assert abs(null[j] - m.mean_gain(m.lodo(fs, orders[j]))) < 1e-12
                assert np.min(np.abs(null - observed)) > 1e-12
                counts = [1 + int((null[:n] >= observed).sum()) for n in (1000, 10000)]
                print(a, b, len(rows), f"{observed:+.8f}", "R" if cyclic else "C", *counts)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("supply the original dialogue CSV then the #2623 split CSV")
    print("cases groups (0 original, 1 split) N gain control numerator/1001 /10001")
    run(sys.argv[1:])
