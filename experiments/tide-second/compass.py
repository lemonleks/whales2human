import csv
import gzip
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

BASE = Path(__file__).resolve().parent.parent
SHIPS = BASE / 'whale-minutes/gulf/ours'
YEARS = (2023, 2024)
D = np.pi/180


def wrap(a):
    return (a + 180) % 360 - 180


def load(year):
    assert year in YEARS
    ais = defaultdict(list)
    audio = defaultdict(list)
    with gzip.open(SHIPS/'ships-passed.csv.gz', 'rt') as f:
        for r in csv.DictReader(f):
            if r['recorder'] == str(year):
                ais[r['recording']].append(tuple(float(r[k]) for k in ('second','east','north','ship')))
    with gzip.open(SHIPS/'ships-heard.csv.gz', 'rt') as f:
        for r in csv.DictReader(f):
            if r['recorder'] == str(year) and float(r['agree']) > .65:
                audio[r['recording']].append(tuple(float(r[k]) for k in ('second','x','y','up')))
    out = []
    for key in sorted(audio):
        t,x,y,z = np.array(audio[key]).T
        if year == 2023:
            # Rotate the measured vertical onto +z, before changing handedness.
            a = 115*D
            dr = (x*np.cos(a)+y*np.sin(a))*(np.cos(6.1*D)-1)-z*np.sin(6.1*D)
            x += dr*np.cos(a)
            y += dr*np.sin(a)
        b = np.arctan2(y,x)/D
        ts,e,n,ids = np.array(sorted(ais[key])).T
        assert np.all(np.diff(ts)>0) and np.all(ids==ids[0])
        # Propagation delay estimated at listed position; extrapolate the few incomplete AIS paths.
        t -= np.hypot(np.interp(t,ts,e), np.interp(t,ts,n))/1500
        out.append((int(ids[0]), t, b, ts, e, n))
    print(year, 'recordings: listed, with audio',len(ais),len(out))
    return out


def fit(records, mirror):
    heard = np.concatenate([r[2] for r in records])
    if mirror:
        heard = 90-heard
    count = np.array([len(r[1]) for r in records])
    weights = np.repeat(4/count, count)  # effective independent observations per recording
    # Put all AIS paths on disjoint time segments so a single search finds velocities.
    raw, ticks, east, north, first, last = [], [], [], [], [], []
    start = 0
    for i,(_,t,b,ts,e,n) in enumerate(records):
        raw.append(t+10000*i)
        ticks.append(ts+10000*i)
        east.append(e)
        north.append(n)
        first.extend([start]*len(t))
        last.extend([start+len(ts)-2]*len(t))
        start += len(ts)
    raw, ticks, east, north = map(np.concatenate,(raw,ticks,east,north))
    first,last = np.array(first),np.array(last)
    ve,vn = np.diff(east)/np.diff(ticks), np.diff(north)/np.diff(ticks)

    def objective(p, errors=False):
        a,dt,dx,dy = p
        t = raw + 60*dt
        i = np.clip(np.searchsorted(ticks,t)-1,first,last)
        e = east[i]+ve[i]*(t-ticks[i])-300*dx
        n = north[i]+vn[i]*(t-ticks[i])-300*dy
        res = wrap(heard-a-np.arctan2(e,n)/D)
        if errors:
            return res
        # Cauchy core plus uniform contamination for other sources of sound.
        q = 1+(res/4)**2
        cost = np.sum(weights*np.log(q/(1+.02*q))) + .5*(p[1:]@p[1:])
        g = weights*res/(8*q*(1+.02*q))
        h = g/(D*(e*e+n*n))
        grad = np.array([-g.sum(),dt-60*h@(n*ve[i]-e*vn[i]),dx+300*h@n,dy-300*h@e])
        return cost, grad

    initial = objective(np.zeros(4),True)
    grid = np.arange(-180,180,3)
    q = 1+(wrap(initial[None,:]-grid[:,None])/4)**2
    cost = np.log(q/(1+.02*q))@weights
    candidates = []
    for j in np.argsort(cost):
        if all(abs(wrap(grid[j]-a))>=20 for a in candidates):
            candidates.append(grid[j])
            if len(candidates)==4:
                break
    opt = min((minimize(objective,[a,0.,0.,0.],jac=True,method='BFGS',tol=1e-6) for a in candidates),key=lambda o:o.fun)
    p = opt.x*np.array([1,60,300,300])
    p[0] = wrap(p[0])
    errors = abs(objective(opt.x,True))
    rec = np.split(errors,np.cumsum(count)[:-1])
    good = np.array([np.median(err)<=15 for err in rec])
    return p,good,np.median(errors),np.median(np.concatenate([v for v,k in zip(rec,good) if k])) if good.any() else np.inf


def compass(year):
    records = load(year)
    options = []
    for mirror in (False,True):
        p,good,med,inlier_med = fit(records,mirror)
        ids = sorted({r[0] for r,ok in zip(records,good) if ok})
        print('mirror',mirror,'N, seconds, E, N',p, 'fits',good.sum(),'ships',ids,'median all/fit',med,inlier_med)
        options.append((p,good,med,ids))
    best = int(options[1][1].sum() > options[0][1].sum())
    p,good,med,ids = options[best]
    all_ids = sorted({r[0] for r in records})
    leaves = np.array([fit([r for r in records if r[0]!=ship], best)[0][0] for ship in all_ids])
    delta = wrap(leaves-p[0])
    se = np.std(delta)*np.sqrt(len(leaves)-1)
    passes = lambda p,g,m,ships: len(ships)>=3 and 2*g.sum()>len(g) and m<=3 and abs(p[1])<=90
    print('leave ships',all_ids,'north changes',delta,'jackknife SE',se,'max abs',max(abs(delta)))
    assert passes(*options[best]) and not passes(*options[1-best]) and se<=3 and good.sum()>options[1-best][1].sum()
    return p[0],se,best


if __name__ == '__main__':
    for year in YEARS:
        print(year,compass(year))
