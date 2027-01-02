"""Check the first fit using standardized ridge and compute population gains."""
from collections import defaultdict
from csv import DictReader
from itertools import product
from math import sqrt
from statistics import mean, pstdev
import sys


def fit(rows, p):
    losses = []
    for day in range(8):
        train = [r for r in rows if r[0] != day]
        test = [r for r in rows if r[0] == day]
        columns = list(zip(*train))[2:2+p]
        centers = list(map(mean, columns))
        scales = list(map(pstdev, columns))

        def features(r):
            return [1.] + [(x-m)/s if s > 1e-12 else 0
                           for x, m, s in zip(r[2:], centers, scales)]

        design = [features(r)+[r[1]] for r in train]
        mat = [[sum(r[i]*r[j] for r in design)+5*(i == j != 0)
                for j in range(p+2)] for i in range(p+1)]
        for i in range(p+1):
            pivot = [v/mat[i][i] for v in mat[i]]
            for j, row in enumerate(mat):
                if i != j:
                    mat[j] = [v-row[i]*w for v, w in zip(row, pivot)]
            mat[i] = pivot

        def error(r):
            pred = sum(x*w[-1] for x, w in zip(features(r), mat))
            return (min(1, max(0, pred))-r[1])**2
        losses.append(mean(map(error, test)))
    return mean(losses)


def prob(x, p):
    return p if x else 1-p


def oracle(fraction, d, flip, shared):
    # Average conditional Bernoulli variance before and after observing tempo.
    groups = [defaultdict(float), defaultdict(float)]
    for f, h, z, y in product(range(2), repeat=4):
        risk = .08 + d*((h-.1)/.8 if shared else f)
        mass = (prob(f, fraction)*prob(h, .1+.8*f) *
                prob(z != h, flip)*prob(y, risk))
        groups[0][z, y] += mass
        groups[1][2*z+f, y] += mass

    def loss(group):
        return sum(group[k, 1]*group[k, 0]/(group[k, 1]+group[k, 0])
                   for k in {a for a, _ in group})
    gain = loss(groups[0])-loss(groups[1])
    # Within each proxy stratum, gain = var(F|Z) times squared risk contrast.
    check = 0
    for z in range(2):
        a, b = prob(z, .1+.8*flip), prob(z, .9-.8*flip)
        contrast = d*flip*(1-flip)/(a*b) if shared else d
        check += fraction*(1-fraction)*a*b*contrast**2/((1-fraction)*a+fraction*b)
    assert abs(gain-check) < 1e-12
    return check


def interval(k):
    z, n = 1.96, 400
    p = k/n
    center = (p+z*z/(2*n))/(1+z*z/n)
    half = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return f"{100*p:.2f}% [{100*(center-half):.2f}, {100*(center+half):.2f}]"


expected = list(map(float, input().split()[1:]))
rows = [list(map(float, line.split())) for line in sys.stdin]
for p, target in zip([8, 9], expected):
    value = fit(rows, p)
    print("Brier", p, value)
    assert abs(value-target) < 1e-12
for d in [.1, .3]:
    for noise in [.5, .2, 0]:
        print("Oracle", d, noise, [round(mean(oracle(f, d, noise, s)
              for f in [1/13, 1/5, 2/7, 5/12]), 7) for s in [False, True]])
with open("results.csv") as handle:
    for row in DictReader(handle):
        a, b, c, e = (int(row[k]) for k in
                      ["direct", "shared", "direct_only", "shared_only"])
        assert a-c == b-e and 0 <= a-c <= a+e <= 400-int(row["unsupported"])
        print(row["days"], row["effect"], row["mode"], interval(a), interval(b))
