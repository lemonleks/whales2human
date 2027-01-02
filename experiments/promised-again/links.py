"""Which recordings do tests of different owners share? Six links that @storozhukkk found in review, recounted.

links.py REPO    prints links.csv; REPO is a clone that holds main at ceccb33f59

Reads the published tables of the studies and compares names of recordings. Other links are not searched.
Only the standard library.
"""
import csv, gzip, io, math, subprocess, sys
from collections import defaultdict
from datetime import datetime

AT = 'ceccb33f59'


def rows(repo, name):
    b = subprocess.run(['git', '-C', repo, 'show', f'{AT}:experiments/{name}'], capture_output=True, check=True).stdout
    return list(csv.DictReader(io.StringIO((gzip.decompress(b) if name.endswith('.gz') else b).decode())))


def key(place, stamp):
    """BLE2017-501, 20171207T165231Z and ble501, 20171207T165231 are one recording"""
    p = place.lower()
    return (p[:3] + p.split('-')[-1] if '-' in p else p), stamp.rstrip('Zz').upper()


def apart(a, b):
    d = abs(float(a) - float(b)) % 360
    return min(d, 360 - d)


def spot(r):
    x = math.radians(float(r['bearing']))
    return float(r['range']) * math.cos(x), float(r['range']) * math.sin(x)


def hours(stamp):
    return datetime.strptime(stamp, '%Y%m%dT%H%M%S').timestamp() / 3600


def gulf(repo):
    known = {(r['place'], int(r['day'])) for r in rows(repo, 'deep-gulf/known-days.csv')}
    T = [r for r in rows(repo, 'deep-gulf/trains.csv.gz')
         if r['recorder'][:5] in ('dep02', 'dep03', 'dep04') and not (r['recorder'] == 'dep04_s9' and r['file'] >= '20200402')
         and (r['recorder'].split('_')[1], int(float(r['hour']) // 24)) not in known
         and float(r['jitter']) < .045 and float(r['pace']) < 1.2]
    a14 = {(r['recorder'], r['file']) for r in T}
    clear = defaultdict(list)
    for n, r in enumerate(T):
        if r['spacing'] and 2.2 < float(r['spacing']) < 7 and float(r['peak']) > max(5, 1.3 * float(r['second'])):
            clear[r['recorder']].append((float(r['hour']), float(r['spacing']), r['file'], n))
    pairs, used = 0, set()
    for c, v in clear.items():
        v.sort()
        for i, x in enumerate(v):
            for y in v[i + 1:]:
                if y[0] - x[0] >= 3.1:
                    break
                if y[0] - x[0] >= .5 and abs(x[1] - y[1]) >= .15:
                    pairs += 1
                    used |= {(c, *x[2:]), (c, *y[2:])}
    print(f'A14 {len(T)} trains in {len(a14)} recordings; A19 {pairs} pairs of {len(used)} trains', file=sys.stderr)
    return a14, {u[:2] for u in used}


def slope(repo):
    R = [dict(r, k=key(r['deployment'], r['file']), at=spot(r), h=hours(r['file'])) for r in rows(repo, 'depth-elsewhere/elsewhere.csv')]
    one, two, n = set(), set(), [0, 0]
    for i, x in enumerate(R):
        for y in R[i + 1:]:
            if x['deployment'][:3] != y['deployment'][:3] or apart(x['bearing'], y['bearing']) < 15:
                continue
            if x['k'] == y['k']:
                n[0] += 1
                one |= {x['k']}
            elif x['deployment'] == y['deployment'] and 720 <= round(abs(x['h'] - y['h']) * 3600) <= 5400 \
                    and math.dist(x['at'], y['at']) >= max(2400, 2 * abs(x['h'] - y['h']) * 3600):
                n[1] += 1
                two |= {x['k'], y['k']}
    print(f'A21 {n[0]} pairs in {len(one)} recordings; A22 {n[1]} pairs in {len(two)} recordings', file=sys.stderr)
    return one, two


def adeon(repo):
    by = defaultdict(list)
    for r in rows(repo, 'depth-by-distance/whales.csv'):
        if r['deployment'] not in ('ble384', 'ble705'):         # its development seasons
            by[key(r['deployment'], r['file'])].append(r)
    far = set()
    for k, v in by.items():
        for i, x in enumerate(v):
            for y in v[i + 1:]:
                d = math.dist(spot(x), spot(y))
                if min(float(x['last']), float(y['last'])) - max(float(x['first']), float(y['first'])) >= 30 \
                        and apart(x['bearing'], y['bearing']) >= 15 and (d < 2000 or d >= 3000):
                    far.add(k)
    return {'A13': {key(r['lander'], r['recording']) for r in rows(repo, 'click-pitch/tracks.csv') if r['told'] == '1' and r['lander'].startswith('BLE')},
            'A20': far,
            'A37': {key(r['recorder'], r['recording']) for r in rows(repo, 'heard-click/results/pairs.csv.gz')},
            'A42': {key(r['recorder'], r['recording']) for r in rows(repo, 'near-starts/cases.csv')},
            'A52': {key(r['recorder'], r['stamp']) for r in rows(repo, 'one-against-four/new/cleaned.csv') if int(r['lines']) or int(r['straight'])}}


def main(repo):
    s = adeon(repo)
    s['A14'], s['A19'] = gulf(repo)
    s['A21'], s['A22'] = slope(repo)
    print('a,b,recordings_a,recordings_b,both')
    for a, b in (('A14', 'A19'), ('A21', 'A22'), ('A13', 'A37'), ('A20', 'A37'), ('A37', 'A42'), ('A37', 'A52')):
        print(a, b, len(s[a]), len(s[b]), len(s[a] & s[b]), sep=',')


if __name__ == '__main__':
    main(sys.argv[1]) if len(sys.argv) == 2 else print(__doc__)
