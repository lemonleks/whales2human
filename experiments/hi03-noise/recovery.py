"""Replay the paired HI03 injection test with one FLAC prefix in memory."""
from datetime import date, timedelta
from hashlib import sha256
from io import BytesIO
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
import soundfile as sf

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
BASE = 'sanctsound/audio/hi03/sanctsound_hi03_01/'
DATES = [date(2019, 1, 25) + timedelta(days=i) for i in range(13) if i != 6]
T = np.arange(-24, 24)
PULSE = np.sin(np.pi*T/2) * np.exp(-0.5*(T/5)**2)
PULSE /= np.linalg.norm(PULSE)


def read(day, digest, seen):
    prefix = BASE + 'audio/SanctSound_HI03_01_1208496153_' + day.strftime('%Y%m%dT14')
    query = urlencode(dict(prefix=prefix, fields='items(name,generation),nextPageToken'))
    with urlopen(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + query, timeout=60) as r:
        page = json.load(r)
    assert 'nextPageToken' not in page
    item, = [i for i in page['items'] if i['name'].lower().endswith('.flac')]
    name, gen = item['name'], item['generation']
    url = ROOT + BUCKET + '/' + name + '?generation=' + gen
    with urlopen(Request(url, headers={'Range': 'bytes=0-4194303'}), timeout=60) as r:
        assert r.status == 206 and r.headers['Content-Range'].startswith('bytes 0-4194303/')
        data = r.read()
    assert len(data) == 4194304
    digest.update((name + '\n' + gen + '\n').encode())
    digest.update(data)
    with sf.SoundFile(BytesIO(data)) as f:
        assert f.channels == 1 and f.samplerate == 48000 and f.format == 'FLAC'
        x = f.read(30*48000)[20*48000:].reshape(10000, 48)
    key = sha256(x.astype('<f8').tobytes()).hexdigest()
    assert key not in seen
    seen.add(key)
    print(name.split('_')[-1], gen, key, flush=True)
    return measure(x)


def measure(x):
    z = x @ PULSE
    limit = np.sort(abs(z))[9899]
    scale = np.median(abs(z))
    assert limit > 0 and scale > 0
    blank = abs(z) > limit
    idx = slice(50, None, 100)

    targets = x[idx].copy()

    def hits(a):
        count = np.sum(~blank[idx] & (abs(z[idx]+a) > limit))
        planted = targets + a*PULSE
        explicit = sum(abs(row @ PULSE) <= limit < abs(test @ PULSE)
                       for row, test in zip(targets, planted))
        assert count == explicit
        return count

    return limit, scale, blank.sum(), blank[idx].sum(), hits


def main():
    with urlopen(ROOT + BUCKET + '/' + BASE + 'metadata/SanctSound_HI03_01.json',
                 timeout=60) as r:
        assert sha256(r.read()).hexdigest() == (
            'ce658db5cd55ba97620281fdd222e5d379f6d9dd31f9836b41e1351d59a224cf')
    digest, seen = sha256(), set()
    samples = [read(d, digest, seen) for d in DATES]
    assert digest.hexdigest() == (
        "2495442dcdc2190bb00cf1ae6cba4ae0838e4308a4cde0e6ac3bfbea7b7d7db2")
    rows = []
    for day, jan, feb in zip(DATES[:6], samples[:6], samples[6:], strict=True):
        j, s, n, b, early = jan
        k, t, m, c, late = feb
        a = 1.5*j
        row = [early(a), late(a), late(a*t/s), early(3*a), late(3*a)]
        print(day, n, m, b, c, 'threshold/scale ratios', k/j, t/s, 'hits', *row)
        rows.append(row)
    first, last, scaled, loud1, loud2 = np.array(rows).T
    for label, v in [('loss', first-last), ('scaled absolute gap', abs(first-scaled)),
                     ('triple loss', loud1-loud2)]:
        leave = [np.median(np.delete(v, i)) for i in range(6)]
        print(label, v, np.median(v), 'leave out', min(leave), max(leave))
    print('loss held', np.median(first-last) >= 20 and sum(first > last) >= 5)
    print('scaling sufficient', np.median(abs(first-scaled)) <= 5)


if __name__ == '__main__':
    main()
