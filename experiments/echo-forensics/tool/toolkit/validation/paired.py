"""Paired scoring on a locked, complete reference manifest. See SAVEWHALES.md."""
import csv
import math
import sys
from statistics import mean, median


def load(stream, truth=False):
    reader = csv.DictReader(stream)
    if reader.fieldnames != ['event', 'track', 'east_m', 'north_m']:
        raise ValueError('expected event,track,east_m,north_m')
    data = {}
    for row in reader:
        event, track, x, y = row.values()
        if not event or not track or event in data:
            raise ValueError('missing key or duplicate event')
        pos = None if x == y == '' else (float(x), float(y))
        if (truth and pos is None) or (pos and not all(map(math.isfinite, pos))):
            raise ValueError('invalid position')
        data[event] = (track, pos)
    if not data:
        raise ValueError('empty manifest')
    return data


def compare(ref, a, b):
    for predictions in (a, b):
        if predictions.keys() != ref.keys() or any(predictions[k][0] != ref[k][0] for k in ref):
            raise ValueError('event or track mismatch, use blank coordinates for abstentions')
    common = [k for k in ref if a[k][1] and b[k][1]]
    tracks = {}
    for k, (track, _) in ref.items():
        tracks.setdefault(track, []).append(k)
    out = {'events': len(ref), 'tracks': len(tracks), 'paired': len(common)}
    for name, pred in [('Echo', a), ('SAvEWhales', b)]:
        d = {k: math.dist(ref[k][1], v) for k, (_, v) in pred.items() if v}
        out[name] = dict(estimated=len(d),
                         track_mean_success=mean(mean(d.get(k, math.inf) < 200 for k in ids)
                                                 for ids in tracks.values()),
                         paired_median_m=median(d[k] for k in common) if common else None)
    return out


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit('usage: paired.py reference.csv echo.csv savewhales.csv')
    with open(sys.argv[1]) as r, open(sys.argv[2]) as a, open(sys.argv[3]) as b:
        print(compare(load(r, True), load(a), load(b)))
