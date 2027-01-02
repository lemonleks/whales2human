"""T-5521. Compare two listings and two ways of counting paired starts."""
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

bucket = 'noaa-passive-bioacoustic'
host = 'https://storage.googleapis.com/'
root = host + bucket + '/'
begin = datetime(2020, 10, 2)
end = datetime(2021, 7, 9)
days = (end - begin).days
pins = Path(__file__).with_name('pins.txt').read_text().splitlines()


def read(url, header=False):
    req = Request(url, headers={'Range': 'bytes=0-41'} if header else {})
    with urlopen(req, timeout=60) as r:
        if header:
            assert r.status == 206
        return r.read()


def inventory(prefix, xml):
    params = dict(prefix=prefix)
    rows = []
    while True:
        if xml:
            params['list-type'] = '2'
            tree = ET.fromstring(read(root + '?' + urlencode(params)))
            for item in tree.findall('{*}Contents'):
                rows.append((item.findtext('{*}Key'), item.findtext('{*}Generation')))
            if tree.findtext('{*}IsTruncated') == 'false':
                break
            token = tree.findtext('{*}NextContinuationToken')
            assert token
            params['continuation-token'] = token
        else:
            params['fields'] = 'nextPageToken,items(name,generation)'
            page = json.loads(read(host + 'storage/v1/b/' + bucket + '/o?' + urlencode(params)))
            rows.extend((x['name'], x['generation']) for x in page['items'])
            if 'nextPageToken' not in page:
                break
            params['pageToken'] = page['nextPageToken']
    return sorted((k, g) for k, g in rows if k.endswith('.flac'))


def station(site):
    base = f'sanctsound/audio/{site.lower()}/sanctsound_{site.lower()}_02/'
    meta = read(root + base + f'metadata/SanctSound_{site}_02.json')
    rows = inventory(base + 'audio/', False)
    assert rows and rows == inventory(base + 'audio/', True)
    digest = sha256(''.join(k+' '+g+'\n' for k, g in rows).encode()).hexdigest()
    times = sorted((datetime.strptime('20'+k.split('_')[-1][:-5], '%Y%m%d%H%M%S'), k, g)
                   for k, g in rows)
    sample = [(t, k, g) for t, k, g in times if begin <= t < end]
    print(site, len(rows), len(sample), sum(t < begin for t, _, _ in times))
    headers = b''
    for t, key, gen in (sample[0], sample[-1]):
        data = read(root + key + '?generation=' + gen, True)
        assert len(data) == 42 and data[:4] == b'fLaC' and data[4] & 127 == 0
        word = int.from_bytes(data[18:26], 'big')
        print(t, word >> 44, 1 + ((word >> 41) & 7), 1 + ((word >> 36) & 31))
        headers += data
    pin = ' '.join([site, sha256(meta).hexdigest(), digest, sha256(headers).hexdigest()])
    print(pin)
    assert pin in pins
    return [int((t-begin).total_seconds()) for t, _, _ in sample]


def score(a, b):
    bins = [{} for _ in range(2)]
    for site, starts in zip(bins, (a, b)):
        for s in starts:
            i, offset = divmod(s, 1800)
            site.setdefault(i, []).append(offset)
        print('empty, multiple', days*48-len(site), sum(len(v)>1 for v in site.values()))
    # Post-score diagnostics for the transition and sensitivity to binning.
    for site in bins:
        print("multiple", [(begin+timedelta(seconds=i*1800), v)
                           for i, v in site.items() if len(v) > 1])
    print("exact starts in common", len(set(a) & set(b)))
    print("ordered offsets in seconds", Counter(y-x for x, y in zip(a, b, strict=True)))
    counts = Counter()
    misses = Counter()
    worst = -1
    differences = Counter()
    for i in range(days*48):
        x, y = (site.get(i, []) for site in bins)
        if len(x) == len(y) == 1:
            u, v = x[0], y[0]
            differences[v-u] += 1
            error = max(abs(u-2), abs(v-2))
            if error > worst:
                worst = error
                example = (begin+timedelta(seconds=i*1800), u, v)
            if error > 1 and not counts["first"]:
                print("first singleton miss", begin+timedelta(seconds=i*1800), u, v)
                counts["first"] = 1
            counts['aligned'] += abs(u-v) <= 1
            for c in (2, 38, 46):
                counts[c] += max(abs(u-c), abs(v-c)) <= 1
            if error <= 1:
                continue
        misses[(begin+timedelta(days=i//48)).date()] += 1
    print("singleton PM02 minus PM01", differences)
    print(counts, 'worst', example if worst >= 0 else None)
    for date, n in sorted(misses.items()):
        print(date, n)
    left = [counts[2]-48+misses[(begin+timedelta(days=d)).date()] for d in range(days)]
    print('leave one out', min(left), max(left), (days-1)*48)
    # Direct intersection, excluding every non-singleton half hour.
    def eligible(starts):
        freq = Counter(s//1800 for s in starts)
        return {s-d for s in starts if freq[s//1800] == 1 for d in (1, 2, 3)}
    assert len(set(range(0, days*86400, 1800)) & eligible(a) & eligible(b)) == counts[2]


if __name__ == '__main__':
    score(station('PM01'), station('PM02'))
