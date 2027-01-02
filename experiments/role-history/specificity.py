"""Score the latest local role against doubling every other role."""

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overlap import counts, contrast, primary, run


def predict(view, training):
    _, cat, b, own, recent, group, roles, _ = view
    prior = 1 + np.bincount(training, minlength=5)
    mass = 4 * prior / prior.sum() + np.bincount(own, minlength=5)
    mass[own[-1]] += 2 if recent else 0.5
    base = mass / mass.sum()
    forecasts = np.array([0.9 * base + 0.1 * hist / hist.sum()
                          for hist in counts(b, group, roles)])
    assert np.allclose(forecasts.sum(1), 1) and np.all(forecasts > 0)
    blind, latest, others = forecasts[:, cat]
    return np.log2([latest / blind, latest / others])


def paired(obs):
    for day, pair in obs:
        common = all(contrast(v[2], v[5], v[6]).any() for v in pair)
        gains = []
        for k, view in enumerate(pair):
            train = [p[k][1] for d, p in obs if run.block(d) != run.block(day)]
            assert train
            gains.append(predict(view, train))
        yield day, common, np.array(gains)


def fmt(a):
    return " ".join(f"{z:+.10f}" for z in a.ravel())


def report(scores):
    print("subset date n a-latest/blind a-latest/others b-latest/blind b-latest/others")
    for common in (False, True):
        panel = [(d, z) for d, changed, z in scores if changed or not common]
        name = "both" if common else "full"
        if not panel:
            print(name, "empty ABSTAIN")
            continue
        days = sorted({d for d, _ in panel})
        means = []
        for day in days:
            z = [v for d, v in panel if d == day]
            means.append(np.mean(z, axis=0))
            print(name, day, len(z), fmt(means[-1]))
        blocks = len({run.block(d) for d in days})
        print(name, "average", len(panel), fmt(np.mean(means, axis=0)))
        print(name, "blocks", blocks, "ABSTAIN" if blocks < 3 else "supported")
        spread = max(abs(z[0, 1] - z[1, 1]) for d, z in panel)
        print(name, "max absolute paired latest/others spread", f"{spread:.10f}")
        if len(days) > 1:
            drops = np.array([np.delete(means, i, axis=0).mean(0) for i in range(len(days))])
            print(name, "drop-date minimum", fmt(drops.min(0)))
            print(name, "drop-date maximum", fmt(drops.max(0)))


if __name__ == "__main__":
    report(list(paired(primary(*sys.argv[1:]))))
