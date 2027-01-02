"""Replay OC01 in memory. Print derived rows with --extract."""
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import numpy as np

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
BASE = 'sanctsound/audio/oc01/sanctsound_oc01_01/'
URL = ROOT + BUCKET + '/' + BASE
TABLE = Path(__file__).with_name('levels.csv')


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--retry', '3', '--max-time', '90',
                                    '--max-filesize', '2097152', *args, url])


def inventory():
    meta = fetch(URL + 'metadata/SanctSound_OC01_01.json')
    assert sha256(meta).hexdigest() == '2820dc78f2ad5bcd7ec6ab9bcedf65ba6f5b5ac734db445def4eda2fafcbbf65'
    query = dict(prefix=BASE + 'audio/', fields='items(name,generation),nextPageToken')
    files = {}
    while True:
        page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for item in page['items']:
            name = item['name'].split('/')[-1]
            if name.lower().endswith('.flac'):
                stamp = datetime.strptime(name.split('_')[-1], '%Y%m%dT%H%M%SZ.flac')
                assert stamp not in files
                files[stamp] = name, item['generation']
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    selected = []
    for day in range(21):
        for offset in (0, 98):
            noon = datetime(2019, 3, 10, 12) + timedelta(days=day + offset)
            start = min(files, key=lambda t: (abs(t - noon), t))
            assert abs(start - noon) <= timedelta(hours=1)
            selected.append(files[start])
    assert len(set(selected)) == 42
    return selected


def measure(job):
    (name, generation), pin = job
    data = fetch(URL + 'audio/' + name + '?generation=' + generation, '-r', '0-2097151')
    assert len(data) == 2097152 and data[:4] == b'fLaC'
    digest = sha256(data).hexdigest()
    if pin:
        assert [name, generation, digest] == pin[:3]
    assert int.from_bytes(data[18:26], 'big') >> 36 == (48000 << 8) + 15
    raw = subprocess.check_output(['flac', '-d', '--totally-silent', '--force-raw-format',
                                   '--endian=little', '--sign=signed', '--until=576000',
                                   '-c', '-'], input=data)
    assert len(raw) == 1152000
    x = np.frombuffer(raw, '<i2')[96000:].reshape(100, 4800) / 32768
    window = np.hanning(4800)
    spectrum = abs(np.fft.rfft((x - x.mean(axis=1, keepdims=True)) * window)) ** 2
    powers = np.column_stack([spectrum[:, a:b].sum(axis=1) for a, b in [(10, 100), (800, 2000)]])
    powers *= 2 / (4800 * sum(window ** 2))
    assert np.all(powers > 0)
    levels = 10 * np.log10(np.r_[np.sort(powers, axis=0)[9], np.median(powers, axis=0)])
    if pin:
        np.testing.assert_allclose(levels, np.array(pin[3:], float), atol=1e-5, rtol=0)
    return [name, generation, digest, *['%.6f' % v for v in levels]]


def report(rows):
    changes = np.array([r[3:] for r in rows], float)
    delta = changes[1::2] - changes[::2]
    for label, pair in zip(('quiet', 'median'), np.hsplit(delta, 2)):
        low, high = pair.T
        errors = np.column_stack((abs(high - low), abs(high)))
        print(label, 'median shifts', np.median(pair, axis=0), 'misses >3 dB',
              np.flatnonzero(errors[:, 0] > 3) + 1)
        for omit in (-1, 0, 1, 2):
            print('omit', omit, 'corrected / unchanged', np.median(errors[np.arange(21)//7 != omit], axis=0))


if __name__ == '__main__':
    if sys.argv[1:] == ['--extract']:
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['file', 'generation', 'sha256', 'low', 'high', 'median_low', 'median_high'])
        with ThreadPoolExecutor(3) as pool:
            writer.writerows(pool.map(measure, [(f, None) for f in inventory()]))
    else:
        with TABLE.open() as stream:
            rows = list(csv.reader(stream))[1:]
        if sys.argv[1:] != ['--offline']:
            with ThreadPoolExecutor(3) as pool:
                rows = list(pool.map(measure, zip(inventory(), rows, strict=True)))
        assert len(rows) == 42
        report(rows)
