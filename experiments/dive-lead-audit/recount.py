"""Independent reader. Use CSV coordinates, five raw samples and an explicit run.
Compare per row, per offset and per vote before recomputing the date contrast.
"""
from collections import defaultdict
import csv
from fractions import Fraction
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent.parent


def table(path):
    with path.open(newline='', encoding='utf-8-sig') as source:
        return list(csv.reader(source))[1:]


def crossing(p, index):
    # A trailing median <=10 iff at least three input samples are shallow.
    low = np.asarray(p[index - 4:index + 12049] <= 10, dtype=np.int8)
    vote = sum(low[j:j + 12049] for j in range(5))
    if len(vote) != 12049 or vote[0] >= 3:
        raise ValueError('initial depth or coverage')
    run = 0
    for shallow in (vote >= 3).tolist():
        run = run + 1 if shallow else 0
        if run == 50:
            return False
    return True


def depth(p, end):
    return float(median(p[end - 4:end + 1]))


def independent(folder):
    archive = table(folder / 'S01' / 'sperm-whale-dialogues.csv')
    bounds = {name: (int(start) * 10, int(stop) * 10)
              for name, start, stop, *_ in table(ROOT / 'behaviour-labels' / 'deployments.csv')}
    bad = defaultdict(set)
    for name, lo, hi, *_ in table(ROOT / 'pressure-faults' / 'faults.csv'):
        bad[name].update(range(int(Fraction(lo) * 10), int(Fraction(hi) * 10) + 1))
    caps = {'061b': 268000, '078a': 355700, '085a': 342300, '090b': 324550,
            '106a': 306250, '106b': 321450, '114b': 233600, '119a': 334400,
            '119b': 315900}
    baseline, clean, clock = {}, {}, {}
    pool = defaultdict(list)
    for date, tag, ref, *_ in table(ROOT / 'dive-events.csv'):
        pool[date[2:4], tag[2:]].append(int(ref))
    for (year, short), locators in pool.items():
        name = f'sw{year}_{short}'
        stream = loadmat(folder / 'S06' / (name + 'prh10.mat'), variable_names=['p', 'fs'])
        assert stream['fs'].item() == 10
        raw = stream['p'].reshape(-1).astype(float)
        raw[0] = raw[1]
        a, b = bounds[name]
        for ref in locators:
            line = archive[ref - 2]
            assert line[0][:6] == 'sw' + short and line[-2] == '1' and int(line[1]) >= 5
            gaps = list(map(Fraction, line[3:7]))
            start = Fraction(line[-1])
            assert min(gaps) > 0 and start >= 0
            e = round((start - 1) * 10)
            f = int((start + sum(gaps)) * 10)
            assert e >= 54 and f + 12050 <= min(caps.get(short, len(raw)), len(raw))
            fast = sum(gaps) < Fraction(1, 2)
            baseline[ref] = (fast, depth(raw, e) - depth(raw, e - 50) >= 4.5, crossing(raw, f))
            variants = {}
            for shift in (-10, 0, 10):
                left = e + shift - 654
                right = f + shift + 12050
                stop = min(b, caps.get(short, len(raw)), len(raw))
                if short == '078c':
                    stop = min(stop, 163460)
                if left < a or right > stop or any(left <= j < right for j in bad[name]):
                    continue
                if not np.isfinite(raw[left:right]).all() or depth(raw, f + shift) <= 10:
                    continue
                speed, sign = [], []
                for i in range(e + shift, e + shift - 601, -10):
                    change = depth(raw, i) - depth(raw, i - 50)
                    speed.append(change >= 4.5)
                    sign.append(change > 0)
                variants[shift] = (fast, crossing(raw, f + shift), tuple(speed), tuple(sign))
            if 0 in variants:
                clean[ref] = variants[0]
            if len(variants) == 3:
                clock[ref] = variants
    return baseline, clean, clock


def check(folder, primary, rows, offsets):
    base, clean, shifts = independent(folder)
    assert base == primary
    print('Independent nominal decisions', len(base) * 3)
    def packed(r):
        return r.fast, r.away, r.speed, r.direction
    assert clean == {r.anchor.row: packed(r) for r in rows}
    for s, group in offsets.items():
        assert {k: v[s] for k, v in shifts.items()} == {r.anchor.row: packed(r) for r in group}
    print('Independent histories', len(clean), 'clock histories', len(shifts) * 3,
          'speed and direction decisions', (len(clean) + 3 * len(shifts)) * 122)
    deltas = defaultdict(list)
    for date, _, line, *_ in table(ROOT / 'dive-events.csv'):
        if int(line) in clean:
            _, outcome, votes, _ = clean[int(line)]
            deltas[date].append(int(votes[30] != outcome) - int(votes[0] != outcome))
    effects = [Fraction(sum(group), len(group)) for group in deltas.values()]
    # Finite-sample convolution, retaining duplicates for zero effects.
    law = [Fraction(0)]
    for d in effects:
        law = [x + d for x in law] + [x - d for x in law]
    loss = sum(effects) / len(effects)
    tail = sum(x >= sum(effects) for x in law)
    print('Independent loss', loss, 'sign flips', tail, '/', len(law))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import contrast
    import influence
    result = contrast.paired(rows)
    assert sum(result.values()) / len(result) == loss
    assert influence.flip(result.values()) == (tail, len(law))
