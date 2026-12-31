"""Sensitivity checks proposed after the T-4928 scores. No refitting on test dates."""
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import transfer


def support(rows, pressure):
    print("Historical: depth cut, supported marks, conditional expectation")
    for cut in (10, 20, 50, 100, 200):
        values, events = {}, set()
        for (b, a, now), (y, h, focal, _, eta) in rows.items():
            end = now - round(audit.ADD[a]) + 1
            deep = max(pressure[a][0][max(0, end-60):end]) >= cut
            if y:
                events.add((b[:3], deep))
            values[b, a, now] = y, h, focal, deep, eta
        n = sum(h and (b[:3], deep) in events
                for (b, _, _), (_, h, _, deep, _) in values.items())
        print(cut, n, f"{audit.expected(values, True):.6f}")


def check(rows):
    day = np.array([b[:3] for b, _, _ in rows])
    y = np.array([labels[0] for labels, _ in rows.values()], float)
    h = np.array([labels[2] for labels, _ in rows.values()])
    x = np.array([features for _, features in rows.values()])
    assert (len(x), int(y.sum()), int(h.sum())) == (2454, 35, 41)
    models = [x[:, :12], x, np.column_stack((x, h))]
    limits = ("none", "shallow", "all")
    logits = np.zeros((3, len(x), 3))
    print("Forward: day, longest shallow seconds on test and in training, frequency loss")
    for d in np.unique(day):
        test = day == d
        p = (.5 + y[~test].sum()) / (1 + (~test).sum())
        rate_loss = -np.log2(np.where(y[test], p, 1-p)).sum()
        print(d, *(round(np.expm1(x[v, 9].max())) for v in (test, ~test)), f"{rate_loss:.6f}")
        for j, design in enumerate(models):
            train = design[~test]
            b, alt = transfer.fit(train, y[~test], np.zeros(len(train)))
            z = design[test]
            bounded = np.clip(z, train.min(0), train.max(0))
            one = z.copy()
            one[:, 9] = bounded[:, 9]
            for i, inputs in enumerate((z, one, bounded)):
                logits[i, test, j] = inputs @ b
                np.testing.assert_allclose(expit(inputs @ b), expit(inputs @ alt),
                                           atol=1e-6, rtol=0)
    print("limit day | loss B movement refit | gain marked unmarked | expected B movement refit")
    for label, eta in zip(limits, logits, strict=True):
        loss = np.logaddexp(0, (1-2*y[:, None])*eta) / np.log(2)
        gain = loss[:, 1] - loss[:, 2]
        for d in [*np.unique(day), "total"]:
            v = (day == d) if d != "total" else np.ones(len(y), bool)
            scores = [*loss[v].sum(0), gain[v].sum(), gain[v & h].sum(),
                      gain[v & ~h].sum(), *expit(eta[v]).sum(0)]
            print(label, d, *(f"{s:.6f}" for s in scores))
        if label == "none":
            np.testing.assert_allclose(loss.sum(0), [645.829398, 742.882393, 733.544118],
                                       atol=1e-6, rtol=0)


if __name__ == "__main__":
    marks, prior, parts = audit.read(Path(sys.argv[1]))
    support(audit.past(marks, prior), prior)
    check(audit.forward(marks, parts)[0])
