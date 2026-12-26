import csv
import gzip
import json
from datetime import datetime
from collections import defaultdict
import numpy as np
from compass import BASE, D, YEARS, compass, wrap

EXP = BASE
TIDES = json.loads((EXP/'tide/tides.json').read_text())
M2 = np.array([TIDES[k]['M2'] for k in ('u','v')])
GRID = 31.99*D  # put in on 26 December, after both scores: the table counts along the axes of the model's grid, which lie turned by this at the station (@abarsegov)
M2 = np.array([[np.cos(GRID),-np.sin(GRID)],[np.sin(GRID),np.cos(GRID)]])@M2


def tracks(year, mirror):
    groups = defaultdict(list)
    with gzip.open(EXP/f'whale-minutes/minutes/{year}.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            if r['bearing']:
                groups[(r['recording'],r['whale'])].append((int(r['minute']),float(r['bearing'])))
    data = []
    for (name,_), rows in groups.items():
        if len(rows)<4:
            continue
        t,b = np.array(sorted(rows)).T
        if mirror:
            b = 90-b
        b = np.unwrap(b,period=360)
        days = datetime.strptime(name,'%Y%m%dT%H%M%SZ')-datetime(2020,1,1)
        hours = days.total_seconds()/3600+(t.mean()+.5)/60
        t -= t.mean()
        slope = (t@b)/(t@t)
        r = b-b.mean()-slope*t
        err = np.sqrt((r@r)/((len(t)-2)*(t@t)))
        z = np.clip(slope/err,-3,3) if err else 3*np.sign(slope)
        data.append((hours,b.mean(),z,len(t),slope,err))
    assert len(data)=={2023:1388,2024:931}[year]
    return np.array(data).T


def design(h,b):
    phase = h*2*np.pi/12.4206012
    cs = np.stack((np.cos(phase), np.sin(phase)))
    u,v = M2@cs
    x,y = np.cos(b*D),np.sin(b*D)
    # True azimuth b-N: transverse current is u cos(b-N) - v sin(b-N).
    return np.column_stack((np.ones_like(x),x,y,cs.T,u*x-v*y,u*y+v*x))


def estimate(m):
    beta = np.linalg.solve(m[..., :-1,:-1],m[..., :-1,-1:])[...,0]
    return np.arctan2(beta[..., -1],beta[..., -2])/D


def interval(a,draws):
    return a+np.percentile(wrap(draws-a),[2.5,97.5])


def one(year,data,cal,rng):
    north,se,mirror = cal
    h,b,z = data[:3]
    x = design(h,b)
    mat = np.column_stack((x,z))
    weeks,ix,count = np.unique(h//168,return_inverse=True,return_counts=True)
    week = np.stack([m.T@m for i in range(len(weeks)) for m in (mat[ix==i],)])
    total = week.sum(0)
    point = wrap(estimate(total)-north)
    omitted = wrap(estimate(total-week[count.argmax()])-north)
    repeats = rng.multinomial(len(weeks),np.full(len(weeks),1/len(weeks)),size=4000)
    draws = wrap(estimate(np.einsum('ij,jkl->ikl',repeats,week))-rng.normal(north,se,4000))
    def rss(x):
        r = z-x@np.linalg.lstsq(x,z,rcond=None)[0]
        return r@r
    pct = 100*(rss(x[:,:-2])-rss(x))/np.sum((z-z.mean())**2)
    print(year,'tracks',len(h),'weeks',len(count),'busiest',weeks[count.argmax()],max(count),'fitted north',estimate(total),'delta',point,'CI',interval(point,draws),'omitted',omitted,'extra R2 %',pct)
    return np.r_[point,omitted,draws]


def score(datasets,cal):
    rng = np.random.default_rng(0)
    both = np.stack([one(year,datasets[year],cal[year],rng) for year in YEARS])
    mean = np.angle(np.exp(1j*D*both).mean(axis=0))/D
    a,omit = mean[:2]
    ci = interval(a,mean[2:])
    answer = 'cannot tell'
    for target,label in ((0,'same'),(180,'opposite')):
        d = wrap(a-target)
        if abs(d)<=45 and np.max(np.abs(ci-a+d))<=90 and np.all(abs(wrap(both[:,0]-target))<=90) and abs(wrap(omit-target))<=90:
            answer = label
    print('mean',a,'CI',ci,'omitted',omit,'rule',answer)


if __name__ == '__main__':
    # Synthetic north at 132 degrees, on the same measurement axes.
    x = design(np.arange(100),np.arange(100)*17)
    synth = np.c_[x,x[:, -2:]@np.array([np.cos(132*D),np.sin(132*D)])]
    assert abs(estimate(synth.T@synth)-132)<1e-8
    cal = {year:compass(year) for year in YEARS}
    score({y:tracks(y,cal[y][2]) for y in YEARS},cal)
