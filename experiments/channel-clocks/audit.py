"""Fetch only STREAMINFO prefixes and test whole-second start labels."""
import csv
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'


def read(url, partial=False):
    headers = {'Range': 'bytes=0-41'} if partial else {}
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=45) as response:
                if partial:
                    data = response.read(43)
                    if response.status != 206 or len(data) != 42:
                        raise ValueError(url)
                    return data, response.headers['x-goog-generation']
                return response.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def header(item):
    stamp, name, generation = item
    data, version = read(ROOT + BUCKET + '/' + name, True)
    fields = int.from_bytes(data[18:26], 'big')
    count = fields % 2**36
    if (version != generation or data[:4] != b'fLaC' or data[4] & 127
            or int.from_bytes(data[5:8], 'big') != 34 or fields >> 44 != 96000
            or (fields >> 41) & 7 or not count):
        raise ValueError(name)
    return stamp, name, generation, count, hashlib.sha256(data).hexdigest()


def fetch(station):
    base = f'sanctsound/audio/{station.lower()}/sanctsound_{station.lower()}_01/'
    meta = read(ROOT + BUCKET + '/' + base + f'metadata/SanctSound_{station}_01.json')
    print(station, hashlib.sha256(meta).hexdigest(), file=sys.stderr, flush=True)
    query = dict(prefix=base + 'audio/', fields='nextPageToken,items(name,generation)')
    items = []
    while True:
        page = json.loads(read(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(query)))
        for obj in page['items']:
            name = obj['name']
            if name.endswith('.flac'):
                stamp = name.split('_')[-1][:-5]
                datetime.strptime(stamp, '%Y%m%dT%H%M%SZ')
                if '20181101' <= stamp < '20181130':
                    items.append((stamp, name, obj['generation']))
        if 'nextPageToken' not in page:
            break
        query['pageToken'] = page['nextPageToken']
    print(station, len(items), file=sys.stderr, flush=True)
    with ThreadPoolExecutor(4) as pool:
        yield from pool.map(header, sorted(items))


def bounds(rows):
    points = []
    x = 0
    for row in rows:
        t = datetime.strptime(row['stamp'], '%Y%m%dT%H%M%SZ')
        if points and t <= points[-1][0]:
            raise ValueError(t)
        points.append((t, x))
        x += int(row['samples'])
    if len(points) < 2:
        raise ValueError('too few starts')
    pairs = []
    for i, j in combinations(range(len(points)), 2):
        a, u = points[i]
        b, v = points[j]
        d = int((b - a).total_seconds())
        # Express seconds per sample relative to nominal, in ppm.
        lo, hi = [10**6 * (Fraction(96000 * (d+k), v-u) - 1) for k in (-1, 1)]
        pairs.append((lo, hi, a.day, b.day, i, j))
    return pairs


def fit(pairs, detail=False):
    lower = max(pairs, key=lambda p: p[0])
    upper = min(pairs, key=lambda p: p[1])
    misses = sum(not lo <= 0 <= hi for lo, hi, *_ in pairs)
    if detail:
        print(len(pairs), 'nominal misses', misses)
        for k, pair in enumerate((lower, upper)):
            print(round(float(pair[k]), 6), 'ppm at rows', pair[-2:])
    return lower[0] <= upper[1], misses


def score(station, rows):
    print(station, len(rows))
    pairs = bounds(rows)
    fit([p for p in pairs if p[5] == p[4]+1], True)
    fit(pairs, True)
    # Post-score check using the spread of implied time origins.
    x = [0]
    times = []
    for row in rows:
        x.append(x[-1] + int(row['samples']))
        t = datetime.strptime(row['stamp'], '%Y%m%dT%H%M%SZ')
        times.append(int((t - datetime(2018, 11, 1)).total_seconds()))
    rate = (Fraction(times[122]-times[16], x[122]-x[16]) if station == 'CI01'
            else Fraction(999945745, 96000 * 10**9))
    for scale in (Fraction(1, 96000), rate):
        origins = [t - n*scale for t, n in zip(times, x)]
        print('spread (s)', float(max(origins)-min(origins)))
    print('day, daily (fit, nominal misses), remaining (fit, nominal misses)')
    for day in range(1, 30):
        daily = [p for p in pairs if p[2] == p[3] == day]
        rest = [p for p in pairs if day not in p[2:4]]
        print(day, fit(daily) if daily else None, fit(rest))


if __name__ == '__main__':
    if sys.argv[1:] == ['fetch']:
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['stamp', 'name', 'generation', 'samples', 'sha256'])
        for station in ('CI01', 'CI02'):
            writer.writerows(fetch(station))
    else:
        path = Path(sys.argv[1])
        digest = '42f4eea5de87d90ce058614c8a75d14d77f3b9feb7d99adf3c581b071aac3f4b'
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('inventory or headers changed')
        with path.open() as f:
            rows = list(csv.DictReader(f))
        for station in ('CI01', 'CI02'):
            score(station, [r for r in rows if f'_{station}_' in r['name']])
