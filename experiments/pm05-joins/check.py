"""Independent recount of audit.py output using a JSON listing and hex digits."""
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = 'https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
PARAMS = dict(prefix='sanctsound/audio/pm05/sanctsound_pm05_01/audio/',
              fields='nextPageToken,items(name,generation)')
RATE = 48000


def listing():
    params = PARAMS.copy()
    digest = sha256()
    times = []
    while True:
        with urlopen(BASE + urlencode(params), timeout=60) as response:
            page = json.load(response)
        for item in page['items']:
            name = item['name']
            if name.endswith('.flac'):
                digest.update(f"{name} {item['generation']}\n".encode())
                times.append(datetime.strptime(name.split('_')[-1], '%y%m%d%H%M%S.flac'))
        if 'nextPageToken' not in page:
            break
        params['pageToken'] = page['nextPageToken']
    assert digest.hexdigest() == '16dcf0e5b0df1cd3827c75b6e7ae68178fde70aa938753d062e453c9070fd0a0'
    return times


def recount(times, lines):
    assert len(times) == 12127 and len(lines) == len(times) - 1
    gaps = []
    counts = []
    days = defaultdict(list)
    for i, line in enumerate(lines):
        index, start, seconds, word, residual = line.split()
        a, b = times[i:i+2]
        assert int(index) == i and datetime.fromisoformat(start) == a
        elapsed = int((b-a).total_seconds())
        assert elapsed == int(seconds)
        assert word[:7] == '0bb800f' and len(word) == 16
        n = int(word[7:], 16)
        gap = elapsed * RATE - n
        assert round(float(residual) * RATE) == gap
        gaps.append(gap)
        counts.append(n)
        days[a.date()].append((elapsed, gap))

    # With positive gaps, the entire segment maximizes the cumulative error.
    assert min(gaps) > RATE
    worst = times[gaps.index(max(gaps))].date()
    segments = [[], []]
    for a, b, n in zip(times, times[1:], counts):
        if worst not in (a.date(), b.date()):
            segments[int(a.date() > worst)].append((a, b, n))
    for group in [list(zip(times, times[1:], counts)), *segments]:
        if group:
            span = int((group[-1][1] - group[0][0]).total_seconds())
            frames = sum(n for _, _, n in group)
            print('segment', group[0][0], group[-1][1], len(group), span,
                  frames, (span*RATE - frames)/RATE)
    print('duration range', min(counts)/RATE, max(counts)/RATE)
    print('gap extrema', [(times[gaps.index(v)], v/RATE) for v in (min(gaps), max(gaps))])
    print('within 1 s of 900 s off', sum(abs(g - 900*RATE) <= RATE for g in gaps))
    for mode in (False, True):
        subset = [gap for pairs in days.values() for step, gap in pairs
                  if (step == 1800) == mode]
        print('1800 s step', mode, len(subset), min(subset)/RATE, max(subset)/RATE)
    print('by date: left starts, departures from 1800 s, violations, min and max gap in frames')
    for day, pairs in days.items():
        values = [g for step, g in pairs]
        print(day, len(values), sum(step != 1800 for step, g in pairs),
              sum(g > RATE for g in values), min(values), max(values))


if __name__ == '__main__':
    lines = Path(sys.argv[1]).read_text().splitlines()
    assert lines[-4] == 'headers 30b172e39ecec5f410863bee9252ae34606002091d60cce221f3c04a422afa20'
    recount(listing(), lines[3:-4])
