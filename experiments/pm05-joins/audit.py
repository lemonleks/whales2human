"""Audit nominal time only. The archive requests never need audio frames."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlencode
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPSConnection, HTTPException
from threading import local
from time import sleep

worker = local()

ROOT = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'
PREFIX = 'sanctsound/audio/pm05/sanctsound_pm05_01/audio/'
STEM = PREFIX + 'SanctSound_PM05_01_671125544_'
RATE = 48000


def inventory():
    rows = []
    marker = ''
    while True:
        query = urlencode(dict(prefix=PREFIX, marker=marker))
        with urlopen(ROOT + '?' + query, timeout=60) as response:
            page = ET.parse(response)
        for item in page.findall('{*}Contents'):
            key = item.findtext('{*}Key')
            if key.endswith('.flac'):
                assert re.fullmatch(STEM + r'[0-9]{12}\.flac', key)
                rows.append((key, item.findtext('{*}Generation')))
        if page.findtext('{*}IsTruncated') == 'false':
            return sorted(rows)
        new = page.findtext('{*}NextMarker')
        assert new > marker
        marker = new


def header(row):
    key, generation = row
    path = '/noaa-passive-bioacoustic/' + key + '?generation=' + generation
    for attempt in range(4):
        if not getattr(worker, 'conn', None):
            worker.conn = HTTPSConnection('storage.googleapis.com', timeout=30)
        try:
            worker.conn.request('GET', path, headers={'Range': 'bytes=0-41'})
            with worker.conn.getresponse() as response:
                if response.status != 206:
                    raise OSError(response.status)
                data = response.read()
            break
        except (OSError, HTTPException):
            worker.conn.close()
            if attempt == 3:
                raise
            sleep(2**attempt)
    assert len(data) == 42 and data[:4] == b'fLaC'
    assert data[4] & 127 == 0 and int.from_bytes(data[5:8], 'big') == 34
    return data


def samples(data):
    word = int.from_bytes(data[18:26], 'big')
    assert word >> 36 == (RATE << 8 | 15)  # rate, channels minus one, bits minus one
    count = word % (1 << 36)
    assert count > 0
    return count


def report(label, residuals):
    # Prefix extrema give the greatest absolute sum over consecutive joins.
    low = high = total = best = 0
    for i, value in sorted(residuals.items()):
        if i - 1 not in residuals:
            low = high = total = 0
        total += value
        low, high = min(low, total), max(high, total)
        best = max(best, high - low)
    vals = residuals.values()
    if not vals:
        print(label, 'no joins')
        return
    print(label, len(vals), 'violations', sum(abs(x) > RATE for x in vals),
          'range', min(vals)/RATE, max(vals)/RATE, 'max run', best/RATE)


def main():
    rows = inventory()
    digest = sha256(''.join(f'{k} {g}\n' for k, g in rows).encode())
    print('inventory', len(rows), digest.hexdigest(), flush=True)
    assert digest.hexdigest() == '16dcf0e5b0df1cd3827c75b6e7ae68178fde70aa938753d062e453c9070fd0a0'
    starts = [datetime.strptime('20' + k[-17:-5], '%Y%m%d%H%M%S') for k, g in rows]
    steps = [int((b-a).total_seconds()) for a, b in zip(starts, starts[1:])]
    assert min(steps) > 0
    print(starts[0], starts[-1], len({t.date() for t in starts}), Counter(steps).most_common(10))
    controls = Path(__file__).parents[1] / 'click-letters/sanctsound.sha256'
    assert sha256(controls.read_bytes()).hexdigest() == '3cc09a9ee950d13e96e7a5a4bb53c3ace95a209e79d2d441c2e0df565c359ee6'
    used = {PREFIX + line.split()[1] for line in controls.read_text().splitlines()}
    assert len(used) == 12 and used <= {k for k, g in rows}
    monthly = Counter()
    selected = []
    for i, step in enumerate(steps):
        month = starts[i].strftime('%Y-%m')
        monthly[month] += 1
        if step != 900 or monthly[month] <= 12 or rows[i][0] in used:
            selected.append(i)
    print('selected', len(selected), flush=True)
    digest = sha256()
    errors = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, data in zip(selected, pool.map(header, (rows[i] for i in selected))):
            digest.update(data)
            errors[i] = steps[i]*RATE - samples(data)
            print(i, starts[i].isoformat(), steps[i], data[18:26].hex(), errors[i]/RATE, flush=True)
    print('headers', digest.hexdigest())
    assert digest.hexdigest() == '30b172e39ecec5f410863bee9252ae34606002091d60cce221f3c04a422afa20'
    day = starts[max(errors, key=lambda i: abs(errors[i]))].date()
    report('all', errors)
    report('ordinary', {i: e for i, e in errors.items() if steps[i] == 900})
    report(f'without {day}', {i: e for i, e in errors.items()
                              if day not in (starts[i].date(), starts[i+1].date())})


if __name__ == '__main__':
    main()
