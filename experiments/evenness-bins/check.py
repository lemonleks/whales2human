"""Recompute the ten fixed-window scores from MAT samples and CSV locators."""
from collections import Counter, defaultdict
import csv
from itertools import product
from math import dist, floor, fsum
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def measure(data, last, phase):
    w = [0.0]*5
    for j in range(50):
        i = last-50+j
        w[((j-phase)//10) % 5] += dist(data[i], data[i+1])
    return fsum(w)**2 / fsum(z*z for z in w)


def independent(cases, directory):
    # Share the selection, then go back to the original rows and triples.
    path = directory / 'dswp-2014-2016-retagged-maor-2025.csv'
    with path.open(newline='') as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    sensor = {}
    verified = {}
    groups = defaultdict(list)
    counts = Counter(c.tag[:3] for c in cases)
    for j, c in enumerate(cases):
        pair = []
        for line, delay in zip(c.lines, (0, 1)):
            r = rows[line]
            tag = r['Tag'][2:]
            if tag not in sensor:
                sensor[tag] = loadmat(directory / f'sw15_{tag}prh10.mat', variable_names=['A'])['A']
            gaps = [float(r[f'ICI{i}']) for i in range(1, 5)]
            if delay == 0:
                assert (gaps[1] > gaps[0]) == c.slow and r['Focal'] == '1.0'
            else:
                assert tag == c.tag and r['Focal'] == '0.0'
            pair.append((sensor[tag], floor(10*(float(r['TsTo'])+sum(gaps)+delay))))
        (a, s), (b, t) = pair
        groups[c.tag].append((t, j))
        for p in range(10):
            values = [measure(d, end, p) for d, end in
                      [(a, s-50), (b, t-50), (a, s), (b, t), (b, t+50)]]
            verified[j, p] = values
            np.testing.assert_allclose(c.windows[:, p], values, rtol=0, atol=1e-12)
    e, _, _, tail, n = score.evaluate(cases)
    options = []
    for tag, events in sorted(groups.items()):
        ids = [j for _, j in sorted(events)]
        potential = []
        for i, j in enumerate(ids):
            gain = []
            for p in range(10):
                _, _, a, b, y = verified[j, p]
                base = .75*b + .25*a
                raised = .75*base + 1.25
                forecasts = [base, raised if cases[j].slow else base, b, raised,
                             raised if cases[ids[i-1]].slow else base]
                errors = [abs(v-y) for v in forecasts]
                np.testing.assert_allclose(e[j, p], errors, rtol=0, atol=1e-12)
                gain.append((errors[0]-errors[3]) / counts[tag[:3]] / len(counts))
            potential.append(gain)
        # Move each slow flag's contribution to its destination.
        options.append([[fsum(potential[(i+k) % len(ids)][p] for i, j in enumerate(ids)
                              if cases[j].slow) for p in range(10)] for k in range(len(ids))])
    total = 0
    hits = [0]*11
    for combo in product(*options):
        gains = list(map(fsum, zip(*combo)))
        gains.append(fsum(gains)/10)
        if total == 0:
            reference = gains
        for i, v in enumerate(gains):
            hits[i] += v >= reference[i]-1e-12
        total += 1
    assert total == n and hits == tail.tolist()
    print('verified cases, partitions, rotations, tails:', len(cases), 10, total, *hits)


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    cases = score.roster(directory)
    independent(cases, directory)
    independent([c for c in cases if not c.flags], directory)
