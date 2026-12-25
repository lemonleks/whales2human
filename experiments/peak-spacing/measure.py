"""T-2873. Print a complete per-file missed-pulse ledger on stdout."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
FS = 200_000
FILTER = signal.butter(4, [4000, 20000], 'bandpass', fs=FS, output='sos')
START = 2000 + np.arange(200) * 280


def energy(x):
    y = signal.sosfilt(FILTER, x)
    bins = np.mean(np.square(y.reshape(-1, 100)), axis=1)
    return np.convolve(bins, [.25, .5, .25], 'same')


def template(x):
    q = 2000 + np.argmax(energy(x)[2000:238000])
    mid = q * 100 + 50
    pulse = x[mid - 1000:mid + 1000] * np.hanning(2000)
    e = energy(np.pad(pulse, (0, 2000)))
    print(f'Donor sample {mid}, peak bin {e.argmax()}, P {e.max():.10g}', file=sys.stderr)
    return pulse, e.max(), e.argmax()


def picks(e, targets):
    med = np.median(e.reshape(-1, 4000), axis=1)
    base = np.interp(np.arange(e.size), 2000 + 4000 * np.arange(med.size), med)
    with np.errstate(divide='ignore'):
        level = 10 * np.log10(e / (base + 1e-20))
    for distance in (60, 6):
        peaks, _ = signal.find_peaks(level, height=14, distance=distance)
        found = np.searchsorted(peaks, targets + 3) > np.searchsorted(peaks, targets - 2)
        yield found, len(peaks)


def slots(mask):
    return ' '.join(map(str, np.flatnonzero(mask)))


def measure(x, donor):
    pulse, power, delay = donor
    e = energy(x)
    add = pulse * np.sqrt(np.median(e) * 10**1.8 / power)
    targets = START + delay
    (s30, n30), (s3, n3) = picks(e, targets)
    keep = ~(s30 | s3)
    hits = np.zeros((2, 200), bool)
    clipped = []
    for phase in range(4):
        part = slice(phase, None, 4)
        mix = x.copy()
        for start in START[part] * 100:
            mix[start:start + len(add)] += add
        clipped.append(np.max(np.abs(mix)) >= .98)
        for i, (hit, _) in enumerate(picks(energy(mix), targets[part])):
            hits[i, part] = hit
    long, short = hits
    return [n30, n3, int(np.max(np.abs(x)) >= .98), sum(clipped), keep.sum(),
            (long & keep).sum(), (short & keep).sum(),
            (keep & ~long & short).sum(), (keep & long & ~short).sum(),
            slots(s30), slots(s3), slots(~long), slots(~short)]


def main(folder):
    pins = {}
    for manifest in ['labels.sha256', 'prefixes.sha256']:
        for line in (HERE / manifest).read_text().splitlines():
            digest, key = line.split()
            path = folder / Path(key).name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f'Wrong input {path.name}')
            pins[key] = path
    rows = list(csv.DictReader((HERE / 'files.csv').open()))
    donors = {}
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('panel block date role peaks30 peaks3 raw98 mixes98 kept hits30 hits3 '
                    'gained lost sham30 sham3 miss30 miss3'.split())
    for row in rows:
        donor = row['role'] == 'donor'
        frames = (120 if donor else 30) * FS
        x, sr = sf.read(pins[row['object']], frames=frames)
        if sr != FS or x.shape != (frames,):
            raise ValueError(row['object'])
        if donor:
            donors[row['panel']] = template(x)
        else:
            writer.writerow([row[k] for k in ('panel', 'block', 'date', 'role')] +
                            measure(x, donors[row['panel']]))
            sys.stdout.flush()


if __name__ == '__main__':
    main(Path(sys.argv[1]))
