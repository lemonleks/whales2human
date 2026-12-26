"""After unblinding: compare coverage, error floor and sampling, then thin to one track/hour."""
import numpy as np
from compass import YEARS, fit, load, wrap
from swing import tracks, design, estimate, score, interval, D

reported = {2023:(123.2,1.9,1),2024:(-142.8,1.3,1)}
blind = {2023:(123.42106558953708,.9362345014176372,1),2024:(-142.2931850248449,.4623606446098855,1)}


def coverage(year):
    allrec = load(year)
    selected = []
    matched = fit(allrec, True)[1]
    for (ship,t,b,ts,e,n),fit_ok in zip(allrec,matched):
        # Undo my propagation delay for the nominal 5-s bin centre, by fixed-point iteration.
        t0 = t
        for i in range(5):
            t0 = t + np.hypot(np.interp(t0,ts,e),np.interp(t0,ts,n))/1500
        assert np.allclose(t0%5,2.5)
        keep = (t0>ts[0]) & (t0<ts[-1])
        if keep.sum()>=8:
            selected.append((ship,t[keep],b[keep],ts,e,n))
        else:
            print('not covered',ship,'of',len(t),'kept',keep.sum(),'blind match',fit_ok)
    for mirrored in (False,True):
        p,g,med,good_med = fit(selected,mirrored)
        print('coverage matched',year,mirrored,'north',p[0],'fits',g.sum(),'of',len(g),'median',med,'accepted median',good_med)


def published_settings(year, data, rng):
    # The table has consecutive minute indices, giving Sxx=n(n²-1)/12.
    h,b,z,n,slope,se = data
    z = np.clip(slope/np.maximum(se, .05/np.sqrt(n*(n*n-1)/12)),-3,3)
    x = design(h,b)
    mat = np.c_[x,z]
    ids = np.unique(h//168,return_inverse=True)[1]
    m = np.stack([mat[ids==i].T@mat[ids==i] for i in range(ids.max()+1)])
    primary = estimate(m.sum(0))
    omit = estimate(m.sum(0)-m[np.bincount(ids).argmax()])
    samples = estimate(m[rng.integers(len(m),size=(4000,len(m)))].sum(axis=1))
    north,e,_ = reported[year]
    print(year,'floor changed tracks',np.count_nonzero(z!=data[2]),'fitted north',primary,'delta',wrap(primary-north),'without',wrap(omit-north))
    return np.r_[primary-north,omit-north,samples-rng.normal(north,e,4000)]


def thin(a):
    # One per occupied UTC hour, prefer longest duration, then earliest midpoint.
    order = np.lexsort((a[0],-a[3],a[0]//1))
    first = np.unique(a[0,order]//1,return_index=True)[1]
    return a[:,order[first]]


if __name__ == '__main__':
    for y in YEARS:
        coverage(y)
    alltracks = {y:tracks(y,1) for y in YEARS}
    rng = np.random.default_rng(0)
    d = np.stack([published_settings(y,alltracks[y],rng) for y in YEARS])
    mean = np.angle(np.exp(1j*d*D).mean(0))/D
    print('matched mean',mean[0], 'CI',interval(mean[0],mean[2:]),'omitted',mean[1])
    print('Exploratory: one track per UTC hour, otherwise blind procedure')
    score({y:thin(a) for y,a in alltracks.items()},blind)
