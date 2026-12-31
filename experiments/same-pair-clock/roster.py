"""Rebuild paired and older donors directly from the three pinned tables."""
import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median, fmean
from typing import NamedTuple

import numpy as np

PINS = {
    '2017-2018': '06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf',
    '2018-2019': '68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c',
    '2019-2020': 'b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be',
}
TRAIN = '2018-2019'


class Row(NamedTuple):
    season:str
    block:str
    rec:str
    target:int
    minute:int
    a:int
    p:float
    y:float
    x:float
    hour:tuple
    earlier:tuple
    weight:float = 0


def stamp(rec):
    return datetime.strptime(rec.split('.')[1], '%Y%m%dT%H%M%SZ')


def tables(folder):
    data = {}
    links, dates = set(), defaultdict(set)
    for name,pin in PINS.items():
        path = folder / (name+'.csv.gz')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==pin
        with gzip.open(path,'rt') as f:
            data[name] = list(csv.DictReader(f))
        for row in data[name]:
            start = stamp(row['recording'])
            finish = start + timedelta(minutes=int(row['minute'])+1)
            dates[name].add(start.date())
            if finish.date()!=start.date() and finish.time()!=datetime.min.time():
                links.add(start.date())
    assert dates[TRAIN].isdisjoint(set.union(*(ds for name,ds in dates.items() if name!=TRAIN)))

    def block(rec):
        day = stamp(rec).date()
        while day-timedelta(days=1) in links:
            day -= timedelta(days=1)
        return day.isoformat()

    curves = {}
    for site in ('ble','sav','wil'):
        xy = [(float(r['range'])/1000,float(r['depth'])) for r in data[TRAIN]
              if r['site']==site and r['depth']]
        curves[site] = np.polyfit(*zip(*xy),2)
    return data,curves,block


def bearing(angles):
    a = sorted(angles)
    if a[-1]-a[0]>180:
        j = max(range(len(a)),key=lambda i:(a[i+1] if i+1<len(a) else a[0]+360)-a[i])
        if j+1<len(a):
            a = a[j+1:] + [x+360 for x in a[:j+1]]
    return median(a)


def window(track, start):
    rows = [track[k] for k in (start,start+1) if k in track]
    return fmean(rows) if rows else None


def older(track,m):
    """Two issue minutes of separation, matching both missingness indicators."""
    mask = [(m-j) in track for j in (2,1)]
    return tuple((k,window(track,k-2)) for k in range(m-1)
                 if [(k-j) in track for j in (2,1)]==mask)


def rebalance(rows):
    donors = Counter((r.rec,r.target,r.minute) for r in rows)
    moments = Counter(key[0] for key in donors)
    return [r._replace(weight=1/(moments[r.rec]*donors[r.rec,r.target,r.minute])) for r in rows]


def cases(data,season,curves,block):
    tracks = defaultdict(dict)
    angles = defaultdict(list)
    for r in data[season]:
        m = int(r['minute'])
        if r['depth'] and 0<=m<30:
            key = r['site'],r['recording'],int(r['whale'])
            z = float(r['depth'])
            if key[0] in curves:
                z -= float(np.polyval(curves[key[0]],float(r['range'])/1000))
            assert m not in tracks[key]
            tracks[key][m] = z
            angles[key].append(float(r['bearing']))
    mid = {k:bearing(v) for k,v in angles.items()}
    sec = {k:(stamp(k[1])-datetime(2017,1,1)).total_seconds() for k in tracks}
    groups = defaultdict(list)
    for k in tracks:
        groups[k[0], k[1].split('.')[0]].append(k)
    mean = {k:fmean(v.values()) for k,v in tracks.items()}
    out,ex = [], Counter()
    for keys in groups.values():
        u = {}
        for k in keys:
            h = sec[k]/3600
            refs = [mean[j] for j in keys if h-720<=sec[j]/3600<h-.000001]
            if len(refs)>=5:
                c = fmean(refs)
                u[k] = {m:z-c for m,z in tracks[k].items()}
        for k in keys:
            far = [j for j in u if abs((mid[j]-mid[k]+180)%360-180)>=15]
            earlier = tuple((j[1], j[2], fmean(u[j].values())) for j in far
                            if 1200<=sec[k]-sec[j]<=5400)
            local = [j for j in far if j[1]==k[1]]
            for m in range(30):
                if window(tracks[k],m-2) is None:
                    continue
                ex['prior'] += 1
                if k not in u:
                    ex['no center'] += 1
                    continue
                if not earlier:
                    ex['no older track'] += 1
                    continue
                donors = [(j,window(u[j],m-2)) for j in local if window(u[j],m-2) is not None]
                if not donors:
                    ex['no companion'] += 1
                    continue
                y = window(u[k],m+1)
                if y is None:
                    ex['no followup'] += 1
                    continue
                ex['retained'] += 1
                for j,x in donors:
                    out.append(Row(season,block(k[1]),k[1],k[2],m,j[2],window(u[k],m-2),
                                   y,x,earlier,older(u[j],m)))
    assert ex['prior']*2==sum(ex.values())
    return rebalance(out),ex
