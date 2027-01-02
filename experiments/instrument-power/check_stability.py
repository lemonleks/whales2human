"""Independent score differences, decimal coverage and Wilson boundary checks."""
from decimal import Decimal as D, localcontext
from math import comb, isclose
from pathlib import Path
import sys

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ceiling
import stability

TASKS = (143, 144, 145, 146)
NAMES = ("aid_clock", "aids", "omit")


def tail(n, minimum, p):
    return sum(comb(n, k)*p**k*(1-p)**(n-k) for k in range(minimum, n+1))


def errors(q, bundle):
    return (D(14)/101, (D(131)/290)**(1 + int(bundle)),
            D(0) if bundle else D(60)/290,
            {145: D(21 if bundle else 42)/100,
             146: D(16 if bundle else 498)/512}.get(q, D(0)))


def boundaries():
    with localcontext() as ctx:
        ctx.prec = 100
        for q in TASKS:
            for name in NAMES:
                t, d, _, o = errors(q, name != "aid_clock")
                pair = (1-t)*(1-d)*(1-o)
                group = tail(24, 4, pair)
                hit = tail(64, 52 + int(name == "omit"), group)
                for a, b in zip(ceiling.coverage(q, name), (pair, group, hit)):
                    assert isclose(a, float(b), rel_tol=1e-10)
    z = norm.ppf(.975)
    for n in (2000, 20000):
        a, b = ceiling.thresholds(n)
        assert stability.interval(a-1, n)[0] < .80 <= stability.interval(a, n)[0]
        assert stability.interval(b, n)[1] <= .05 < stability.interval(b+1, n)[1]
        assert (a-.8*n)/np.sqrt(.16*n) >= z
        assert (.05*n-b)/np.sqrt(.0475*n) >= z
    assert sum(comb(64, k) for k in range(42, 65))*80 <= 2**64
    assert sum(comb(64, k) for k in range(41, 65))*80 > 2**64


def votes(q, labels, keep):
    # For each arm, compare fitted losses at the observed fraction of successes.
    train = keep[:, :20]
    n = train.sum((1, 2))[:, None]
    counts = [(train & y[:, :20]).sum((1, 2))[:, None] for y in labels]
    base = (counts[0]+counts[1]+.5)/(2*n+1)
    sizes = keep[:, 20:].sum(2)
    improvement = 0
    for y, k in zip(labels, counts):
        p = (k+.5)/(n+1)
        rate = (keep[:, 20:] & y[:, 20:]).sum(2)/np.maximum(sizes, 1)
        if q in (143, 146):
            improvement += rate*np.log(p/base) + (1-rate)*np.log((1-p)/(1-base))
        else:
            improvement += (2500 if q == 144 else 1)*(p-base)*(2*rate-p-base)
    win = (sizes >= 4) & (improvement > 2*(2.5 if q == 144 else .001))
    trained = (counts[1] > counts[0]).ravel()
    return sizes, win, trained


def score(q, j):
    rng = np.random.default_rng(195000 + j*1000 + q)
    u, v, t, lost, s, o = [rng.random((2000, 84, 24)) for _ in range(6)]
    a, b = ((.40,.60), (.40,.60), (.10,.20), (.25,.40))[q-143]
    results = []
    for bundle in (False, True):
        clock, loss, swap, onset = map(float, errors(q, bundle))
        mask = (t >= clock) & (lost >= loss) & (o >= onset)
        mask &= mask.sum(2, keepdims=True) >= 4
        scores = []
        omitted = []
        for p, r in (((a+b)/2, (a+b)/2), (a, b)):
            labels = [np.where(s < swap, v < r, u < p), np.where(s < swap, u < p, v < r)]
            sizes, win, ok = votes(q, labels, mask)
            covered = (sizes > 0).sum(1)
            total = win.sum(1)
            scores.append(ok & (covered >= 52) & (total >= 42))
            # Dropping one held group can only lose votes. Never refit.
            cost = win[np.arange(len(win)), sizes.argmax(1)]
            omitted.append(ok & (covered >= 53) & (total-cost >= 42))
        results.append(scores)
        if bundle:
            results.append(omitted)
    return np.array(results)


if __name__ == "__main__":
    boundaries()
    lines = (HERE/"stability.txt").read_text().splitlines()
    for j in range(11):
        simulated = np.stack([score(q, j) for q in TASKS])
        assert not (simulated[:, 2] & ~simulated[:, 1]).any()
        for i, name in enumerate(NAMES):
            family = simulated[:, i, 0].any(0).sum()
            power = simulated[:, i, 1].sum(1)
            assert lines[1+3*j+i].split() == list(map(str, (j, name, family, *power)))
    print("12 coverage bounds, both Wilson gates, 33 family and 132 power counts agree")
