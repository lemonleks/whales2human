"""Post-score diagnostics only. Which retained misses even reach the threshold?"""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.signal import find_peaks
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from measure import START, FS, energy, template

folder, table = map(Path, sys.argv[1:])
records = {(r['date'], r['role']): r for r in csv.DictReader(table.open())}
donors = {}
reasons = Counter()
pairs = defaultdict(dict)
for row in csv.DictReader((HERE / 'files.csv').open()):
    role, day = row['role'], row['date']
    path = folder / Path(row['object']).name
    if role == 'donor':
        donors[row['panel']] = template(sf.read(path, frames=120 * FS)[0])
        continue
    r = records[day, role]
    pairs[day][role] = (int(r['peaks30']), 100 * (int(r['hits3']) - int(r['hits30'])) / int(r['kept']))
    slots = {k: set(map(int, r[k].split())) for k in ('sham3', 'sham30', 'miss3')}
    missed = slots['miss3'] - slots['sham3'] - slots['sham30']
    if not missed:
        continue
    x = sf.read(path, frames=30 * FS)[0]
    pulse, power, delay = donors[row['panel']]
    scaled = pulse * np.sqrt(np.median(energy(x)) * 10**1.8 / power)
    for k in {i % 4 for i in missed}:
        mix = x.copy()
        for start in START[k::4] * 100:
            mix[start:start + 2000] += scaled
        e = energy(mix)
        med = np.median(e.reshape(-1, 4000), axis=1)
        base = np.interp(np.arange(len(e)), np.arange(2000, len(e), 4000), med)
        ratio = e / (base + 1e-20)
        peaks = find_peaks(ratio, height=10**1.4)[0]
        for i in missed:
            if i % 4 != k:
                continue
            q = START[i] + delay
            if max(ratio[q-2:q+3]) < 10**1.4:
                reasons['below threshold'] += 1
            elif np.any(abs(peaks - q) <= 2):
                reasons['removed by short spacing'] += 1
            else:
                reasons['no local maximum'] += 1

print('Misses at 3 ms', reasons)
for name, subset in [('all', lambda m, c: True), ('any marked peak', lambda m, c: m > 0),
                     ('marked busier', lambda m, c: m > c), ('control busier', lambda m, c: m < c)]:
    changes = [p['marked'][1] - p['control'][1] for p in pairs.values()
               if subset(p['marked'][0], p['control'][0])]
    print(name, len(changes), 'dates, equal-date difference', round(mean(changes), 4))
