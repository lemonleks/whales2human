"""Check archived HI03 levels. Only the current FLAC prefix stays in memory."""
from argparse import ArgumentParser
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
API = ROOT + 'storage/v1/b/' + BUCKET + '/o?'
BANDS = [(100, 1000), (1000, 8000), (8000, 20000)]


def inventory(slots):
    meta = ROOT + BUCKET + '/' + BASE + 'metadata/SanctSound_HI03_01.json'
    with urlopen(meta, timeout=30) as response:
        assert sha256(response.read()).hexdigest() == (
            'ce658db5cd55ba97620281fdd222e5d379f6d9dd31f9836b41e1351d59a224cf')
    query = dict(prefix=BASE + 'audio/', fields='items(name,generation),nextPageToken')
    rows = []
    while True:
        with urlopen(API + urlencode(query), timeout=30) as response:
            page = json.load(response)
        for item in page['items']:
            key = item['name']
            if not key.lower().endswith('.flac'):
                continue
            stamp = key.split('_')[-1][:15]
            if stamp.startswith('201901'):
                slot = int(stamp[6:8]), int(stamp[9:11])
                if slot in slots:
                    rows.append((slot, key, item['generation']))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    assert sorted(s for s, _, _ in rows) == slots
    return sorted(rows)


def levels(key, version, digest):
    url = ROOT + BUCKET + '/' + key + '?generation=' + version
    with urlopen(Request(url, headers={'Range': 'bytes=0-2097151'}), timeout=60) as r:
        assert r.status == 206
        data = r.read()
    assert len(data) == 2097152
    digest.update((key + '\n' + version + '\n').encode())
    digest.update(data)
    with sf.SoundFile(BytesIO(data)) as f:
        assert f.channels == 1 and f.samplerate == 48000
        x = f.read(576000)[96000:].reshape(100, 4800)
    w = np.hanning(4800)
    y = (x - x.mean(axis=1, keepdims=True)) * w
    p = abs(np.fft.rfft(y)) ** 2 * 2 / (4800 * (w @ w))
    power = np.array([p[:, a//10:b//10].sum(axis=1) for a, b in BANDS])
    # Independent full complex transform with both frequency signs.
    hz = abs(np.fft.fftfreq(4800) * 48000).round()
    full = abs(np.fft.fft(y)) ** 2 / (4800 * sum(w*w))
    for band, (a, b) in zip(power, BANDS):
        check = full[:, (hz >= a) & (hz < b)].sum(axis=1)
        np.testing.assert_allclose(check, band, rtol=1e-9, atol=0)
    stats = np.array([np.sort(power)[:, 9], np.median(power, axis=1)])
    assert np.all(stats > 0)
    return 10*np.log10(stats)


def report(v):
    pairs = np.array([[v[d+7, 20]-v[d, 20], v[d+8, 14]-v[d+1, 14]]
                      for d in range(12, 19)])
    blocks = pairs.mean(axis=1)
    leave = np.array([np.median(np.delete(blocks, i, axis=0), axis=0)
                      for i in range(7)])
    changes = np.array([v[d, 20]-v[d, 14] for d in range(12, 26)])
    print('pairs', pairs, 'blocks', blocks)
    print('median', np.median(blocks, axis=0), 'positive', (blocks > 0).sum(axis=0))
    print('omit one', leave.min(axis=0), leave.max(axis=0))
    # Post hoc: January 24 contributes to two adjacent blocks.
    print('omit Jan 24 blocks', np.median(np.delete(blocks, [4, 5], axis=0), axis=0))
    print('changes', changes, 'boundary', changes[7],
          'other max', np.delete(changes, 7, axis=0).max(axis=0))


slots = [(d, h) for d in range(12, 26) for h in (14, 20)] + [(26, 14)]
if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--review', action='store_true', help='compare January 31 with January 30')
    review = parser.parse_args().review
    if review:
        slots = [(d, h) for d in (30, 31) for h in (14, 20)]
    digest = sha256()
    values = {}
    np.set_printoptions(precision=3, suppress=True)
    for s, key, version in inventory(slots):
        values[s] = levels(key, version, digest)
        print(key.split('_')[-1], values[s][0], flush=True)
    if review:
        assert digest.hexdigest() == (
            "ef55a187cf4661fdadba8f9c9b835ed286eeb4da917cc30650b088588134ac36")
        print(digest.hexdigest())
        for hour in (14, 20):
            print(hour, 'quiet and median changes', values[31, hour] - values[30, hour])
        raise SystemExit
    assert digest.hexdigest() == (
        'b70a726441d3602c0d18ba34b7cb53621d0055ce4d26022d1b605b8dcc7f8fae')
    print(digest.hexdigest())
    for i in (0, 1):
        report({s: v[i] for s, v in values.items()})
