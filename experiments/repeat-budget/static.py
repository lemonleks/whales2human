"""Static control. Reuse T-3462, then check the winner constraint in each sensitivity."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample import opportunities, setup, tables, totals


def check(p, grids, ranges, tally, omit):
    from refine import mean_surface, fit
    from witness import evaluate
    subset = [k for k in p.cases.values() if k.date != omit]
    counts = totals(tally, omit)
    targets = np.array([counts[k+"C"]/counts[k] for k in ("joined", "plain")])
    print(p.name, "all" if omit is None else "omit061")
    for reader in range(2):
        groups = [[], []]
        for k in subset:
            if k.y is not None:
                t, hz = grids[k.line][reader]
                h = np.c_[np.zeros(2), np.cumsum(hz*np.diff(t), axis=1)]
                groups[1-k.cue].append((t, hz, h, -np.expm1(-h[:, -1])))
        if reader == 0:
            # One fit per table and omission, checked on BOTH reconstructions.
            if p.name == "original" and omit is None:
                law = (*p.law, 0.)
            else:
                a, b = [mean_surface(128, g) for g in groups]
                error, _, payload = fit(a, b, targets)
                assert error < 1e-6
                terms = payload["mixture"]
                free = sum(s for s, q in terms if q is None)
                w, pi = zip(*[(s, q) for s, q in terms if q is not None])
                law = np.array(w), np.array(pi), free
        weight, pi, free = law
        n = pi.shape[1]
        assert min(weight) >= 0 and free >= 0 and abs(weight.sum()+free-1) < 1e-12
        assert np.all(np.sort(pi, axis=1) == np.arange(n))
        fractions = []
        for group, target in zip(groups, targets):
            data = [(t, hz.T, h.T) for t, hz, h, _ in group]
            inverse = list(np.argsort(pi, axis=1))+[None]
            x, y = [evaluate(data, n, inverse, j) @ np.r_[weight, free] for j in (6, 10)]
            assert abs(x-y) < 1e-9 and abs(y-target) < 1e-6
            fractions.append(y)
        sums = np.zeros(2)
        for k in subset:
            a, b = [opportunities(grids[k.line][reader], ranges[k.line], law, j)
                    for j in (6, 10)]
            assert max(abs(x-y) for x, y in zip(a, b)) < 1e-9
            sums += b
        print(reader, n, "joined %.12f plain %.12f" % tuple(fractions),
              "independent %.7f witness %.7f" % tuple(sums), flush=True)


if __name__ == "__main__":
    args = setup()
    for p, grids, ranges, tally in tables(args):
        keys = "first joined joinedC plain plainC no9 Cfirst CbyT ineligible end supported".split()
        print(p.name, "retained", len(p.study.codas), "REC", len(p.study.recs),
              "W exclusions", sorted(p.study.tally.items()))
        print("date", *keys)
        for date, data in [*tally.items(), ("all", totals(tally, None)),
                           ("omit061", totals(tally, "061"))]:
            print(date, *(data[k] for k in keys))
            assert data["first"] == sum(data[k] for k in keys[5:])
        for omit in (None, "061"):
            check(p, grids, ranges, tally, omit)
