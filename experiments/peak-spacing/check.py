"""Recount T-2873 from PCM with FFmpeg, a direct-form filter and greedy suppression."""
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
from statistics import mean
import subprocess
import sys

import numpy as np
from scipy.signal import butter, lfilter


def read(name, seconds):
    proc = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(name), '-t', str(seconds),
                           '-f', 's16le', 'pipe:1'], capture_output=True, check=True)
    pcm = np.frombuffer(proc.stdout, '<i2').reshape(seconds, 200000)
    for sec in pcm:
        key = hashlib.sha256(sec).digest()
        if key in seen:
            raise ValueError(f'Duplicate second in {name.name} and {seen[key]}')
        seen[key] = name.name
    return pcm.ravel() / 32768.


def filter_audio(x):
    b, a = butter(4, [.04, .2], btype='band')
    return lfilter(b, a, x)


def smooth(y):
    p = np.add.reduceat(y * y, np.arange(0, len(y), 100)) / 100
    ans = p * .50
    ans[1:] += .25 * p[:-1]
    ans[:-1] += .25 * p[1:]
    return ans


def peaks(y):
    e = smooth(y)
    levels = [np.median(e[i:i + 4000]) for i in range(0, len(e), 4000)]
    base = np.repeat(levels, 4000)
    for i, (a, b) in enumerate(zip(levels, levels[1:])):
        start = i * 4000 + 2000
        base[start:start + 4000] = np.linspace(a, b, 4000, endpoint=False)
    ratio = e / (base + 1e-20)
    local = np.where((ratio[1:-1] > ratio[:-2]) & (ratio[1:-1] > ratio[2:]) &
                     (ratio[1:-1] >= 10**1.4))[0] + 1
    for spacing in (60, 6):
        blocked = np.zeros(len(y) // 100, bool)
        accepted = set()
        for q in sorted(local, key=ratio.__getitem__, reverse=True):
            if not blocked[q]:
                accepted.add(q)
                blocked[max(0, q - spacing + 1):q + spacing] = True
        yield accepted


def recount(record, x, donor):
    pulse, shift = donor
    raw = filter_audio(x)
    scaled = pulse * np.sqrt(np.median(smooth(raw)) * 10**1.8)
    candidates = list(peaks(raw))
    for i, duration in enumerate(('30', '3')):
        assert len(candidates[i]) == int(record['peaks' + duration])
    hits = [set(), set()]
    blanks = [set(), set()]
    for k in range(4):
        mix = raw.copy()
        # Use linearity and add the filtered impulse response to filtered background.
        for slot in range(k, 200, 4):
            start = 200000 + 28000 * slot
            mix[start:start + scaled.size] += scaled
        for i, detected in enumerate(peaks(mix)):
            for slot in range(k, 200, 4):
                centre = 2000 + 280 * slot + shift
                near = set(range(centre - 2, centre + 3))
                if near & detected:
                    hits[i].add(slot)
                if near & candidates[i]:
                    blanks[i].add(slot)
    all_slots = set(range(200))
    for i, duration in enumerate(('30', '3')):
        for field, observed in [('sham', blanks[i]), ('miss', all_slots - hits[i])]:
            expected = set(map(int, record[field + duration].split()))
            if expected != observed:
                raise ValueError((record['date'], field, duration, expected ^ observed))
    eligible = all_slots.difference(*blanks)
    counts = [len(h & eligible) for h in hits]
    assert [len(eligible)] + counts == [int(record[k]) for k in ('kept', 'hits30', 'hits3')]
    return (counts[1] - counts[0]) / len(eligible)


if __name__ == '__main__':
    folder, table = map(Path, sys.argv[1:])
    seen, donors = {}, {}
    records = {(r['date'], r['role']): r for r in csv.DictReader(table.open())}
    estimates = defaultdict(list)
    for row in csv.DictReader(Path(__file__).with_name('files.csv').open()):
        source = folder / Path(row['object']).name
        panel = row['panel']
        if row['role'] == 'donor':
            x = read(source, 120)
            e = smooth(filter_audio(x))
            start = 100 * (2000 + np.argmax(e[2000:-2000])) - 950
            snippet = x[start:start + 2000]
            del x
            win = np.sin(np.pi * np.arange(2000) / 1999)**2
            tail = filter_audio(np.pad(snippet * win, (0, 18000)))
            p = smooth(tail[:4000])
            donors[panel] = tail / np.sqrt(max(p)), np.argmax(p)
        else:
            r = records.pop((row['date'], row['role']))
            value = recount(r, read(source, 30), donors[panel])
            estimates[row['block']].append(value if row['role'] == 'marked' else -value)
    assert not records and sum(map(len, estimates.values())) == 92
    print('All 18400 slots agree. Distinct one-second PCM chunks:', len(seen))
    print('Extra loss (points):', 200 * mean(mean(v) for v in estimates.values()))
