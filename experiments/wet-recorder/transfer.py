"""Post-score challenge. No calibration with the scored date's event total."""
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study


def features(x, segments):
    """Return the full movement design from prefixes ending at t-1."""
    import risk
    ticks = {}
    for tag, lo, z, ends, _ in segments:
        for t, start, back, peak, dry in risk.issue(z):
            wet = z[t-60:t]
            earlier = np.count_nonzero((ends > t-301) & (ends <= t-61))
            ticks[tag, lo+t] = [1., np.log((t-back)/600), np.log((back-start)/1800),
                                peak/500, z[t-1]/10, (z[t-1]-z[t-31])/30,
                                np.mean(wet >= 2), np.mean(z[t-300:t] >= 2),
                                np.mean(wet >= 5), np.log1p(dry),
                                float(study.has(ends, t-1)), min(10, earlier)/10]
    design = []
    for r in x.itertuples():
        b = ticks[r.b, r.t]
        assert b[-2] == r.local
        last = r.t - 1 + study.offset(r.b, r.lo)
        matches = []
        for tag, lo, z, _, _ in segments:
            if tag != r.a:
                continue
            j = int(np.floor(last - (lo + study.offset(tag, lo))))
            if 60 <= j < len(z):
                deep = max(z[j-59:j+1]) >= 50
                moving = (z[j] >= 10 and min(z[max(0, j-120):j]) < 10
                          and z[j] - z[j-5] > 1.5)
                matches.append(b + [float(deep), float(moving)])
        assert len(matches) == 1
        design.append(matches[0])
    return np.array(design)


def fit(x, y, offset):
    penalty = np.ones(x.shape[1])
    penalty[0] = 1e-6

    def score(b):
        return x.T @ (expit(offset + x @ b) - y) + penalty * b

    # Newton with a line search, then separate trust-region least squares
    # on the Bernoulli deviance residuals and the penalty residuals.
    def loss(b):
        u = (1 - 2*y) * (offset + x @ b)
        return np.logaddexp(0, u).sum() + .5 * np.dot(b, penalty*b)

    b = np.zeros(x.shape[1])
    for _ in range(80):
        p = expit(offset + x @ b)
        step = np.linalg.solve(x.T @ ((p*(1-p))[:, None]*x) + np.diag(penalty), score(b))
        if np.max(abs(step)) < 1e-10:
            break
        while loss(b-step) > loss(b) + 1e-12:
            step /= 2
        b -= step
    assert np.max(abs(score(b))) < 1e-7

    def residuals(beta):
        u = (1 - 2*y) * (offset + x @ beta)
        return np.r_[np.sqrt(2*np.logaddexp(0, u)), np.sqrt(penalty) * beta]

    def jac(beta):
        u = (1 - 2*y) * (offset + x @ beta)
        deriv = (1 - 2*y) * expit(u) / np.sqrt(2*np.logaddexp(0, u))
        return np.vstack((deriv[:, None]*x, np.diag(np.sqrt(penalty))))
    alt = least_squares(residuals, np.zeros_like(b), jac=jac, gtol=1e-13,
                        ftol=None, xtol=1e-13)
    assert alt.success
    return b, alt.x


def compare(rows, baseline, motion, offset):
    y = rows.event.to_numpy(float)
    day = rows.date.to_numpy()
    marked = rows.recent.to_numpy()
    print("date A>=50 ticks events cued hits")
    for (date, depth), r in rows.groupby(["date", "deep_a"]):
        print(date, int(depth), *study.describe(r))
    designs = [baseline, motion] + [np.c_[motion, rows[k].to_numpy(float)]
                                    for k in ("recent", "focal", "older")]
    out = np.zeros((len(y), len(designs)))
    err = 0.
    for date in sorted(set(day)):
        v = day == date
        for j, x in enumerate(designs):
            b, alt = fit(x[~v], y[~v], offset[~v])
            out[v, j] = offset[v] + x[v] @ b
            err = max(err, max(abs(expit(out[v, j])-expit(offset[v]+x[v] @ alt))))
    assert err < 1e-6
    score = -np.logaddexp(0, (1-2*y[:, None])*out)/np.log(2)
    increments = score - score[:, [0, 0, 1, 1, 1]]
    print("models: baseline motion recent focal earlier. First two gains vs baseline, rest vs motion")
    print("max absolute probability difference between solvers <1e-6")

    def show(name, values):
        print(name, *(f"{v:.6f}" for v in values))

    expected = expit(out[marked]).sum(axis=0)
    show("predicted events on recent rows", expected)
    show("total log score (bits)", score.sum(axis=0))
    show("gains (bits)", increments.sum(axis=0))
    daily = []
    for d in sorted(set(day)):
        show(d, increments[day == d].sum(axis=0))
        daily.append(1000 * increments[day == d].mean(axis=0))
    show("equal date gain/1000 ticks", np.mean(daily, axis=0))
    return expected[1] <= .5 * expected[0] and increments[:, 1].sum() > 0


def main(root):
    study.verify(study.EXP.parent, HERE / "repo.sha256")
    paths = study.verify(root, HERE / "inputs.sha256")
    x = study.historical(root)
    print("HISTORICAL held-out calibration on conditional rows")
    one = np.ones((len(x), 1))
    ok = compare(x, one, np.c_[one, x.deep_a], x.eta.to_numpy())
    print("A depth alone passes predictive check", ok)
    seg = list(study.segments(root, paths))
    t = study.ticks(seg).dropna(subset=["event"])
    r = study.pairs(t, seg)
    r = r[r.wet].copy()
    m = features(r, seg)
    r["date"], r["deep_a"] = r.b.str[:8], m[:, -2]
    print("FORWARD held-out deep crossings on paired wet rows")
    compare(r, m[:, :-2], m, np.zeros(len(r)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
