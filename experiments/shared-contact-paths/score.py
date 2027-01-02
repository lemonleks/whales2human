import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import combinations, product
import os
from pathlib import Path
import wave

for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'

import numpy as np

FS = 120000
CENTER = 240
BINS = np.arange(8, 121)
DELAY = sorted(np.arange(-64, 65) / 16, key=lambda x: (abs(x), x))
SHIFT = sorted(range(-120, 121, 2), key=lambda x: (abs(x), x))
MANIFEST = Path(__file__).resolve().parents[1] / 'stereo-caller-label.sha256'


@dataclass
class Row:
    line: int
    rec: str
    role: int
    start: Decimal
    times: tuple
    duration: Decimal
    clip: int = 0


def load(wav_dir, retag):
    pins = dict((name, digest) for digest, name in map(str.split, MANIFEST.read_text().splitlines()))
    assert sha256(retag.read_bytes()).hexdigest() == pins['S19A/dswp-2014-2016-retagged-maor-2025.csv']
    with retag.open(newline='', encoding='utf-8-sig') as source:
        records = list(csv.DictReader(source))[:218]
    groups = list(dict.fromkeys(raw['REC'] for raw in records))
    rows = []
    for line, raw in enumerate(records, 2):
        assert raw['Tag'].strip() == 'sw061b'
        start = Decimal(raw['TsTo'])
        times = [start]
        try:
            for ordinal in range(1, int(raw['nClicks'])):
                gap = Decimal(raw.get(f'ICI{ordinal}', ''))
                if not gap.is_finite() or gap <= 0:
                    raise InvalidOperation
                times.append(times[-1] + gap)
        except InvalidOperation:
            times = []
        rows.append(Row(line, raw['REC'], int(raw['Whale']), start, tuple(times), Decimal(raw['Duration'])))
    ordered = sorted(rows, key=lambda row: (groups.index(row.rec), row.role, row.line))
    for row, clip in zip(ordered, (i for i in range(1204, 1423) if i != 1390), strict=True):
        row.clip = clip
    pcm = {}
    for clip in range(1204, 1423):
        path = wav_dir / f'{clip}.wav'
        assert sha256(path.read_bytes()).hexdigest() == pins[f'S07/{clip}.wav']
        with wave.open(str(path)) as audio:
            assert (audio.getframerate(), audio.getnchannels(), audio.getsampwidth(), audio.getcomptype()) == (
                FS, 2, 2, 'NONE',
            )
            pcm[clip] = np.frombuffer(audio.readframes(audio.getnframes()), dtype='<i2').reshape(-1, 2)
    return rows, pcm


def index(row, ordinal):
    return 60000 + round(FS * (row.times[ordinal] - row.start))


def exact_offsets(a, b, pcm):
    xa, xb = pcm[a.clip], pcm[b.clip]
    if any(abs(len(pcm[r.clip]) - FS * (r.duration + 1)) > 1 for r in (a, b)):
        return []
    approx = round(FS * (b.start - a.start))
    matches = []
    for offset in range(approx - 2, approx + 3):
        left, right = max(offset, 0), min(len(xa), len(xb) + offset)
        if right - left >= 6000 and np.array_equal(xa[left:right], xb[left-offset:right-offset]):
            matches.append((offset, left, right))
    return matches


def inventory(rows, pcm):
    groups = defaultdict(list)
    for row in rows:
        groups[row.rec].append(row)
    offsets, neighbors, contacts = {}, defaultdict(set), []
    for group in groups.values():
        marks = [(row.line, i, t) for row in group for i, t in enumerate(row.times)]
        for a, b in combinations(group, 2):
            key = (a.line, b.line)
            offsets[key] = exact_offsets(a, b, pcm)
            if len(offsets[key]) == 1:
                neighbors[a.line].add(b.line)
                neighbors[b.line].add(a.line)
            if a.role == b.role or not a.times or not b.times:
                continue
            diff, i, j = min((abs(t - u), i, j) for i, t in enumerate(a.times) for j, u in enumerate(b.times))
            if diff <= Decimal('.001'):
                contacts.append((a, b, i, j, marks, offsets[key]))
                neighbors[a.line].add(b.line)
                neighbors[b.line].add(a.line)
    components = {}
    for row in rows:
        if row.line in components:
            continue
        stack = [row.line]
        while stack:
            line = stack.pop()
            if line not in components:
                components[line] = row.line
                stack.extend(sorted(neighbors[line]))
    return contacts, components


def geometry(contact, pcm):
    a, b, i, j, marks, offsets = contact
    use = {(a.line, i), (b.line, j)}
    if any((line, k) not in use and min(abs(t - a.times[i]), abs(t - b.times[j])) <= Decimal('.003')
           for line, k, t in marks):
        return 'third-mark', None
    if len(offsets) != 1:
        return 'overlap', None
    offset, left, right = offsets[0]
    frame_a, frame_b = index(a, i), index(b, j) + offset
    center = round(Decimal(frame_a + frame_b) / 2)
    if abs(frame_a - frame_b) > 120 or not left <= center - CENTER < center + CENTER <= right:
        return 'contact-address', None
    target = window(pcm[a.clip], center)
    if target is None:
        return 'contact-window', None
    selected = []
    for row, ordinal in ((a, i), (b, j)):
        t = row.times[ordinal]
        nearest = sorted((abs(u - t), k) for k, u in enumerate(row.times)
                         if k != ordinal and abs(u - t) <= 1)[:3]
        if len(nearest) != 3:
            return 'three-anchors', None
        for _, k in nearest:
            if any((line, other) != (row.line, k) and abs(u - row.times[k]) <= Decimal('.006')
                   for line, other, u in marks):
                return 'anchor-overlap', None
        selected.append([k for _, k in nearest])
    return 'geometry', (target, selected)


def window(samples, center):
    if center < CENTER or center > len(samples) - CENTER:
        return None
    cut = samples[center-CENTER:center+CENTER].astype(float)
    if np.max(np.abs(cut)) >= 32735:
        return None
    return cut


def spectrum(samples):
    return np.fft.rfft(samples - samples.mean(axis=0), axis=0)[BINS]


def anchor(samples, nominal):
    if nominal < 120 or nominal + 120 >= len(samples):
        return None
    region = samples[nominal-120:nominal+121].astype(float)
    peak = nominal - 120 + int(np.argmax(np.sum(region**2, axis=1)))
    cut = window(samples, peak)
    if cut is None:
        return None
    central = cut[CENTER-60:CENTER+61]
    outside = np.concatenate((cut[:30], cut[-30:]))
    rms = np.sqrt(np.mean(central**2, axis=0))
    if np.any((rms <= 0) | (rms < 5 * np.sqrt(np.mean(outside**2, axis=0)))):
        return None
    pulse = np.zeros_like(cut)
    pulse[CENTER-60:CENTER+61] = (central - cut.mean(axis=0)) * np.hanning(121)[:, None]
    return pulse, spectrum(pulse)


def phase(shifts, bins=BINS):
    return np.exp(-2j * np.pi * np.asarray(shifts)[..., None] * bins / 480)


def gain(predictor, response):
    denominator = np.sum(np.abs(predictor)**2, axis=-1)
    numerator = np.real(np.sum(predictor.conj() * response, axis=-1))
    return np.maximum(0, np.divide(numerator, denominator, out=np.zeros_like(numerator), where=denominator > 0))


def transfer(template, direction):
    x, y = template[:, direction], template[:, 1-direction]
    phases = phase(DELAY)
    model = phases * x
    g = gain(model, y)
    best = int(np.argmin(np.sum(np.abs(y - g[:, None] * model)**2, axis=1)))
    return DELAY[best], phases[best] * g[best]


def cross_error(x, y, models):
    output = np.sum(np.abs(y)**2)
    if output == 0:
        return float('inf')
    error = 0.0
    for parity in (0, 1):
        fit = BINS % 2 == parity
        best = (float('inf'), None)
        for h, second in models:
            baseline = h * x
            residual = y - baseline
            g = gain(second[:, fit], residual[fit])
            costs = np.sum(np.abs(residual[fit] - g[:, None] * second[:, fit])**2, axis=1)
            index = int(np.argmin(costs))
            if costs[index] < best[0]:
                best = (costs[index], residual - g[index] * second[index])
        error += np.sum(np.abs(best[1][~fit])**2)
    return float(error / output)


def errors(samples, fitted, direction):
    data = spectrum(samples)
    x, y = data[:, direction], data[:, 1-direction]
    single, echo, dual = [], [], []
    shifts = phase(SHIFT)
    for primary in (0, 1):
        for h, own in fitted[primary]:
            single.append((h, np.zeros((1, len(BINS)))))
            for alt, other in fitted[1-primary]:
                mixer = shifts * (alt - h)
                echo.append((h, mixer * own))
                dual.append((h, mixer * other))
    return [cross_error(x, y, models) for models in (single, echo, dual)]


def classify(samples, fits):
    if np.max(np.abs(samples)) >= 32735:
        return 'unresolved', []
    scores = [errors(samples, fits[d], d) for d in (0, 1)]
    if not np.all(np.isfinite(scores)):
        return 'unresolved', scores
    margins = [min(single, echo) - dual for single, echo, dual in scores]
    if all(margin >= .05 for margin in margins):
        return 'dual', scores
    if all(row[0] <= .20 and margin < .05 for row, margin in zip(scores, margins)):
        return 'single', scores
    return 'unresolved', scores


def shift(samples, amount):
    out = np.zeros_like(samples)
    if amount >= 0:
        out[amount:] = samples[:len(samples)-amount]
    else:
        out[:amount] = samples[-amount:]
    return out


def controls(reserved, fitted, delays):
    negatives = list(reserved)
    for side in (0, 1):
        pulse = reserved[side]
        paths = [transfer(template, 0) for template in delays[1-side]]
        path = phase(np.median([delay for delay, _ in paths]))
        path *= np.median([abs(h[0]) for _, h in paths])
        echo_fft = np.zeros(241, dtype=complex)
        echo_fft[BINS] = np.fft.rfft(pulse[:, 0])[BINS] * path
        echo = np.column_stack((pulse[:, 0], np.fft.irfft(echo_fft, n=480)))
        negatives.extend(pulse + .5 * shift(echo, delay) for delay in (-60, -30, 30, 60))
    positive = defaultdict(list)
    for separation in (-60, -30, 0, 30, 60):
        for weak, ratio in product((0, 1), (.5, 1)):
            a, b = [p.copy() for p in reserved]
            parts = [a, b]
            rms = [np.linalg.norm(p[:, 0]) for p in parts]
            parts[weak] *= ratio * rms[1-weak] / rms[weak]
            mixture = shift(a, -(separation // 2)) + shift(b, separation // 2)
            positive[separation].append(classify(mixture, fitted)[0] == 'dual')
    rejected = sum(
        np.max(np.abs(samples)) < 32735 and classify(samples, fitted)[0] != 'dual'
        for samples in negatives
    )
    recovered = sum(map(sum, positive.values()))
    total = sum(map(len, positive.values()))
    signs = [sum(sum(v) for t, v in positive.items() if np.sign(t) == sign) for sign in (-1, 0, 1)]
    passing = recovered * 4 >= 3 * total and rejected * 10 >= 9 * len(negatives) and all(signs)
    return passing, (recovered, total, rejected, len(negatives), signs)


def evaluate(contact, pcm):
    a, b, _, _, _, _ = contact
    status, record = geometry(contact, pcm)
    if record is None:
        return status, None
    target, selected = record
    anchors = [[anchor(pcm[r.clip], index(r, k)) for k in ks] for r, ks in zip((a, b), selected)]
    if any(pulse is None for train in anchors for pulse in train):
        return 'anchor-signal', None
    fits = []
    for direction in (0, 1):
        fits_d, delays = [], []
        for train in anchors:
            out = [transfer(spec, direction) for _, spec in train]
            delays.append([value for value, _ in out])
            fits_d.append([(h, spec[:, direction]) for (_, h), (_, spec) in zip(out[:2], train[:2])])
        if any(np.ptp(ds) > .5 for ds in delays) or abs(np.median(delays[0]) - np.median(delays[1])) < .5:
            return 'anchor-path', delays
        fits.append(fits_d)
    key = [[spec for _, spec in train[:2]] for train in anchors]
    passing, calibration = controls([t[2][0] for t in anchors], fits, key)
    if not passing:
        return 'calibration', calibration
    classification, compared = classify(target, fits)
    swapped, swapped_errors = classify(target[:, ::-1], fits[::-1])
    if swapped != classification or not np.allclose(swapped_errors[::-1], compared, atol=.005, rtol=0):
        return 'channel-replay', (calibration, compared)
    return classification, (calibration, compared)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('wav_dir', type=Path)
    parser.add_argument('retag', type=Path)
    args = parser.parse_args()
    rows, pcm = load(args.wav_dir, args.retag)
    contacts, components = inventory(rows, pcm)
    counts, checked = Counter(), defaultdict(list)
    print('verified 219 WAVs and retag; joined rows', len(rows))
    for contact in contacts:
        a, b, i, j, _, _ = contact
        result, detail = evaluate(contact, pcm)
        counts[result] += 1
        if result in ('single', 'dual', 'unresolved'):
            checked[components[a.line]].append(result)
        print('contact', a.line, b.line, i + 1, j + 1, 'component', components[a.line], result, detail)
    print('contacts', len(contacts), 'counts', dict(sorted(counts.items())))
    print('calibrated-components', len(checked), 'minimum', 3)
    if len(checked) >= 3:
        shares = {k: v.count('dual')/len(v) for k, v in checked.items()}
        full = np.mean(list(shares.values()))
        deleted = [np.mean([f for k, f in shares.items() if k != omit]) for omit in shares]
        print('dual-share, equal component; deletion range', full, (min(deleted), max(deleted)))
    else:
        print('verdict inconclusive')


if __name__ == '__main__':
    main()
