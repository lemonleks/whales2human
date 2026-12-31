"""Public SanctSound inventory. Read only the first 42 bytes per FLAC."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from http.client import HTTPException
import json
from pathlib import Path
import re
from time import sleep
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'
API = 'https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
DAY = 86400


# Metadata SHA-256, then sorted inventory with STREAMINFO bytes.
EXPECTED = {
    'HI01': ('bc69034320f58b56c2f0b5fa2be0b3cc47fac4fcba91e2c8fbb6fbad864a0109',
             '1f1f76ee22ae7f5593bf824b7a0dec4042cfee574962f07fd20348bcb51f1064'),
    'HI03': ('ce658db5cd55ba97620281fdd222e5d379f6d9dd31f9836b41e1351d59a224cf',
             '548ce8ca2795de0f717341ba3c8319a7b6c8b644f4c19700b07bffc765fa0575'),
}


def read(url, header=False):
    request = Request(url, headers={'Range': 'bytes=0-41'} if header else {})
    for attempt in range(4):
        try:
            with urlopen(request, timeout=30) as response:
                if header and response.status != 206:
                    raise ValueError('Range ignored')
                return response.read()
        except (OSError, HTTPException):
            if attempt == 3:
                raise
            sleep(2**attempt)


def inventory(station):
    name = f'SanctSound_{station}_01'
    base = f'sanctsound/audio/{station.lower()}/{name.lower()}/'
    metadata = read(ROOT + base + 'metadata/' + name + '.json')
    assert sha256(metadata).hexdigest() == EXPECTED[station][0]
    print(station, 'metadata', sha256(metadata).hexdigest())
    query = dict(prefix=base + 'audio/', fields='items(name,generation),nextPageToken')
    rows = []
    while True:
        page = json.loads(read(API + urlencode(query)))
        for item in page['items']:
            key = item['name']
            if not key.lower().endswith('.flac'):
                continue
            stamp, = re.findall(r"[0-9]{8}T[0-9]{6}Z", Path(key).name)
            start = datetime.strptime(stamp, '%Y%m%dT%H%M%SZ')
            t = int((start - datetime(2018, 11, 15)).total_seconds())
            if 0 <= t < 7 * DAY:
                assert key.endswith(stamp + ".flac")
                rows.append((key, item['generation'], t))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    assert rows and len({key for key, _, _ in rows}) == len(rows)
    return sorted(rows)


def header(row):
    key, version, _ = row
    data = read(ROOT + key + '?generation=' + version, True)
    assert len(data) == 42 and data[:8] == b'fLaC\x00\x00\x00\x22'
    return data


def station_files(station):
    rows = inventory(station)
    digest = sha256()
    files = []
    with ThreadPoolExecutor(4) as pool:
        for (key, version, t), data in zip(rows, pool.map(header, rows)):
            digest.update(f'{key} {version}\n'.encode() + data)
            # Separate byte check of rate and mono flag for the pinned release.
            assert data[18:21].hex() == {'HI01': '177000', 'HI03': '0bb800'}[station]
            bits = int.from_bytes(data[18:26], 'big')
            rate, channels = bits >> 44, 1 + ((bits >> 41) & 7)
            samples = bits & ((1 << 36) - 1)
            assert rate and samples
            files.append((t, t + Fraction(samples, rate), rate, channels))
    assert digest.hexdigest() == EXPECTED[station][1]
    print(station, 'inventory+headers', digest.hexdigest())
    print(Counter((rate, ch) for _, _, rate, ch in files))
    print('starts', [sum(t // DAY == d for t, *_ in files) for d in range(7)])
    print('cross midnight', sum(end > (t // DAY + 1)*DAY for t, end, *_ in files))
    return files


def windows(files, day, high, shift=0):
    spans = []
    for t, end, rate, _ in files:
        a, b = max(0, t-day*DAY), min(DAY, end-day*DAY)
        if b <= a or (high and rate != 96000):
            continue
        a, b = a+shift, b+shift
        if a < DAY:
            spans.append((a, min(b, DAY)))
        if b > DAY:
            spans.append((max(0, a-DAY), b-DAY))
    return spans


def union(spans):
    merged = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    return merged


def joint(left, right):
    total = sum(max(0, min(b, d)-max(a, c))
                for a, b in union(left) for c, d in union(right))
    # Independent sweep over unmerged intervals.
    events = sorted((t, i, sign) for i, group in enumerate((left, right))
                    for a, b in group for t, sign in ((a, 1), (b, -1)))
    active = [0, 0]
    check = last = 0
    for t, i, sign in events:
        if all(active):
            check += t-last
        active[i] += sign
        last = t
    assert check == total
    return total


def report():
    first, second = map(station_files, ('HI01', 'HI03'))
    for high in (True, False):
        print('96 kHz' if high else 'any rate')
        scores = []
        for day in range(7):
            a = windows(first, day, high)
            b = windows(second, day, high)
            score = joint(a, b)
            scores.append(score)
            print(15+day, *(f'{float(x):.6f}' for x in (
                joint(a, a), joint(b, b), score,
                joint(a, windows(second, day, high, 900)))))
        means = [(sum(scores)-x)/6 for x in scores]
        print('total, min/max leave-one-out mean',
              float(sum(scores)), float(min(means)), float(max(means)))


if __name__ == '__main__':
    report()
