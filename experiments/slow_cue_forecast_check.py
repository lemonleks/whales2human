"""Independent SQLite selection; separately weighted augmented SVD fit.
No row IDs or individual results are printed. Same fixed seeds for
the independently computed bootstrap, shuffles and artificial worlds.
"""
import argparse
import csv
import datetime as D
import hashlib
import json
import math
import re
import sqlite3
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import slow_cue_forecast as primary

def b36(s):
    return [int(c,36) for c in s]

def fraction(s,lo,hi):
    sub=s[lo:hi]
    return sum(int(c,36)>=2 for c in sub)/len(sub)

def count(s,lo,hi):
    return sum(b36(s[lo:hi]))

def date_info(name):
    m=re.search(r'(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)(\d\d)',name)
    vals=tuple(map(int,m.groups()))
    t=D.datetime(*vals,tzinfo=D.timezone.utc)
    return t,(t-D.datetime(1970,1,1,tzinfo=D.timezone.utc)).days//7

def contents(folder,name):
    p=Path(folder)/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==primary.HASH[name]
    with p.open(newline='') as f:
        return list(csv.DictReader(f))

def independent_cases(folder):
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    db.create_function('cutoff',1,lambda end:math.floor((end+20)/5)+1)
    db.create_function('sep',2,lambda a,b:180-abs(abs(a-b)%360-180))
    db.create_function('priorcount',2,lambda s,i:sum(b36(s[:i])))
    db.create_function('priorpace',2,lambda s,i:sum(int(v)>0 for v in s.split()[:(5*i)//10]))
    db.executescript('''
      CREATE TABLE rec(name TEXT PRIMARY KEY,season INTEGER,sec INTEGER,stamp TEXT,w INTEGER);
      CREATE TABLE bout(name TEXT,bid INTEGER,begin REAL,end REAL,clicks REAL,gap REAL,
                        scatter REAL,bearing REAL,snr REAL,low REAL,valid INTEGER);
      CREATE TABLE lis(name TEXT,lid INTEGER,bearing REAL,counts TEXT,pace TEXT);
    ''')
    for yr in (2022,2023,2024):
        secs={}
        for r in contents(folder,f'{yr}-recordings.csv'):
            name=r['recording'];t,w=date_info(name);sec=int(r['seconds']);assert sec>0
            secs[name]=sec
            db.execute('INSERT INTO rec VALUES (?,?,?,?,?)',(name,yr,sec,t.isoformat(),w))
        for bid,b in enumerate(contents(folder,f'{yr}-bouts.csv')):
            name=b['recording'];s=secs[name]
            try:
                v=tuple(float(b[k]) for k in ('begin','end','clicks','gap','scatter','bearing','snr','low'))
                valid=(all(math.isfinite(x) for x in v) and 0<=v[0]<v[1]<=s and
                       v[2]>0 and v[3]>0 and v[4]>=0)
            except (ValueError,TypeError):
                valid=False;v=(None,)*8
            db.execute('INSERT INTO bout VALUES (?,?,?,?,?,?,?,?,?,?,?)',(name,bid,*v,int(valid)))
        for lid,r in enumerate(contents(folder,f'{yr}-listeners.csv')):
            name=r['recording'];sec=secs[name]
            if r['who']!='listener':continue
            try:
                a=float(r['bearing']); n=b36(r['clicks_in_5s']);p=list(map(int,r['pace_in_10s_ms'].split()))
                if not (math.isfinite(a) and len(n)>=sec//5 and len(p)>=sec//10
                        and min(p,default=0)>=0):continue
            except (ValueError,TypeError):
                continue
            db.execute('INSERT INTO lis VALUES (?,?,?,?,?)',(name,lid,a,r['clicks_in_5s'],r['pace_in_10s_ms']))
    db.executescript('''
      CREATE TEMP VIEW crossed AS SELECT w FROM rec GROUP BY w HAVING count(DISTINCT season)>1;
      CREATE TEMP VIEW good_bouts AS
          SELECT b.*,r.season,r.sec,r.stamp,r.w,cutoff(b.end) i
          FROM bout b JOIN rec r USING(name)
          WHERE b.valid=1 AND r.w NOT IN (SELECT w FROM crossed)
          AND NOT EXISTS(SELECT 1 FROM bout c WHERE c.name=b.name AND c.valid=0)
          AND cutoff(b.end)>=12 AND 5*(cutoff(b.end)+6)<=r.sec
          AND NOT EXISTS(SELECT 1 FROM bout c WHERE c.name=b.name AND c.bid!=b.bid
                         AND c.begin<5*cutoff(b.end) AND c.end>=b.begin);
      CREATE TEMP VIEW good_listeners AS
          SELECT b.*,l.lid,l.counts,l.pace,sep(b.bearing,l.bearing) angular
          FROM good_bouts b JOIN lis l USING(name)
          WHERE sep(b.bearing,l.bearing)>15 AND length(l.counts)>=b.i+6
           AND priorcount(l.counts,b.i)>=30 AND priorpace(l.pace,b.i)>=2;
      CREATE TEMP VIEW ranked AS SELECT *,dense_rank() OVER(
          PARTITION BY name ORDER BY i,end,begin,bid) rk FROM good_listeners;
      CREATE TEMP TABLE picked AS SELECT x.*,
          NOT EXISTS(SELECT 1 FROM bout b WHERE b.name=x.name AND b.bid!=x.bid
           AND b.begin<5*(x.i+6) AND b.end>5*x.i) quiet
          FROM ranked x WHERE rk=1;
    ''')
    raw=list(db.execute('SELECT * FROM picked ORDER BY season,name,lid'))
    buckets=defaultdict(list)
    for q in raw:buckets[q['name']].append(q)
    rows=[]
    for q in raw:
        t=D.datetime.fromisoformat(q['stamp'])
        i=q['i']; s=q['counts']; dur=q['end']-q['begin']
        other=[fraction(r['counts'],i-6,i) for r in buckets[q['name']] if r['lid']!=q['lid']]
        tod=2*math.pi*(t.hour*3600+t.minute*60+t.second)/86400
        doy=2*math.pi*(t.timetuple().tm_yday-1)/365.25
        X=[fraction(s,i-6,i),fraction(s,i-12,i-6),math.log1p(count(s,i-6,i)),
           math.log1p(count(s,i-12,i-6)),int(s[i-1],36)>=2,fraction(s,0,i),
           len(other),math.fsum(other)/len(other) if other else 0,
           q['angular'],math.log1p(dur),q['snr'],q['low'],q['sec'],i*5/q['sec'],
           math.sin(tod),math.cos(tod),math.sin(doy),math.cos(doy)]
        rows.append(dict(id=(q['season'],q['bid'],q['lid']),name=q['name'],season=q['season'],
                         i=i,week=q['w'],month=t.strftime('%Y-%m'),
                         durbin=sum(dur>=z for z in (30,60,120)),
                         x=X,cue=[q['gap'],q['scatter'],math.log1p(q['clicks'])],
                         y=fraction(s,i,i+6),clear=q['clicks']>=7 and q['scatter']<.05,
                         quiet=bool(q['quiet'])))
    return rows,[q['w'] for q in db.execute('SELECT w FROM crossed ORDER BY w')]


def fit_predict(X,Y,tr,te,weeks):
    # Independent method: weighted augmented design + pseudoinverse (SVD).
    weight=np.array([1/sum(weeks[tr]==w) for w in weeks[tr]])
    weight*=len(tr)/weight.sum()
    trX=X[tr]
    mean=(trX*weight[:,None]).sum(0)/weight.sum()
    std=np.sqrt(((trX-mean)**2*weight[:,None]).sum(0)/weight.sum())
    ok=std>1e-12
    a=np.column_stack([np.ones(len(tr)),(trX[:,ok]-mean[ok])/std[ok]])
    b=np.column_stack([np.ones(len(te)),(X[te][:,ok]-mean[ok])/std[ok]])
    n=a.shape[1]
    penalty=np.eye(n);penalty[0,0]=0
    full=np.vstack([a*np.sqrt(weight[:,None]),penalty])
    targets=np.vstack([Y[tr]*np.sqrt(weight[:,None]),np.zeros((n,Y.shape[1]))])
    # thin SVD; contractions explicitly evaluated independent of primary solve.
    u,s,vh=np.linalg.svd(full,full_matrices=False)
    projection=np.einsum('ij,jk->ik',u.T,targets)/s[:,None]
    coef=np.einsum('ij,jk->ik',vh.T,projection)
    return np.clip(np.einsum('ij,jk->ik',b,coef),0,1)


def group_means(x,group):
    return np.stack([x[group==v].mean(axis=0) for v in sorted(set(group))])


def permuted(rows,cue):
    # Independently assign each selected recording a donor, never split rows.
    by=defaultdict(dict); cues={}
    for r,c in zip(rows,cue):
        by[r['season'],r['month'],r['durbin']][r['name']]=None
        cues[r['name']]=c
    rng=np.random.default_rng(202612254)
    for _ in range(199):
        assigned={}
        for key in sorted(by):
            names=sorted(by[key])
            order=rng.permutation(len(names))
            assigned.update((n,cues[names[j]]) for n,j in zip(names,order))
        yield np.stack([assigned[r['name']] for r in rows])


def artificial(rows,X,cue,tr):
    weeks=sorted({r['week'] for r in rows})
    names=sorted({r['name'] for r in rows})
    rng=np.random.default_rng(202612255)
    wn=dict(zip(weeks,rng.normal(0,.05,(len(weeks),100))))
    rn=dict(zip(names,rng.normal(0,.10,(len(names),100))))
    u=rng.random((len(rows),6,100))
    z=(cue[:,0]-cue[tr,0].mean())/cue[tr,0].std() if cue[tr,0].std()>1e-12 else np.zeros(len(rows))
    z=np.maximum(-2,np.minimum(2,z))
    p=np.stack([.15+.65*x[0]+.10*x[1]+.05*x[7]+wn[r['week']]+rn[r['name']]
                 for r,x in zip(rows,X)])
    return [np.count_nonzero(u<np.clip(p+d*z[:,None],.02,.98)[:,None,:],axis=1)/6
            for d in (0.,.10,.20)]


def cutoff_guard(folder,observed):
    """Post-score guard: keep supplied labels fixed, perturb future valid bins.
    Never changes source files or claims the upstream labels are prospective.
    """
    cold=primary.load(folder)
    cutoffs={q['name']:q['i'] for q in observed}
    listener_store=cold[2]
    for name,i in cutoffs.items():
        replaced=[]
        for ident,az,n,p in listener_store[name]:
            future=[35-c for c in n[i:]]
            # Incomplete ten-second pace bin is not available as of cutoff.
            j=(5*i)//10
            replaced.append((ident,az,n[:i]+future,p[:j]+[0]*(len(p)-j)))
        listener_store[name]=replaced
    old=primary.load
    try:
        primary.load=lambda folder:cold
        changed,_,_=primary.cases(folder)
    finally:
        primary.load=old
    assert len(changed)==len(observed)
    for a,b in zip(observed,changed):
        for k in ('id','name','season','week','i','x','cue','clear','quiet'):
            assert a[k]==b[k],(a['id'],k)
    n=sum(a['y']!=b['y'] for a,b in zip(observed,changed))
    assert n>0
    print(f"Cutoff guard: replaced future click/pace bins in {len(cutoffs)} recordings; {n}/{len(observed)} targets changed, all IDs/cutoffs/features identical (upstream retrospective labels fixed).")


def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('result')
    a=p.parse_args()
    result=json.loads(Path(a.result).read_text())
    rows,excluded=independent_cases(a.input)
    raw,_,ex=primary.cases(a.input)
    assert excluded==ex==result['excluded_cross_season_weeks']
    off=0.
    for left,right in zip(rows,raw):
        for k in ('id','name','i','week','season','month','durbin','clear','quiet','y'):
            assert left[k]==right[k],(k,left['id'])
        for k in ('x','cue'):
            off=max(off,float(np.max(np.abs(np.array(left[k])-right[k]))))
    assert len(raw)==len(rows) and off<1e-12
    print(f"Independent SQLite: {len(rows)} exact selected IDs and outcomes; maximum feature difference {off:.3g}.")
    cutoff_guard(a.input,raw)
    X=np.array([r['x'] for r in rows]);cue=np.array([r['cue'] for r in rows])
    y=np.array([r['y'] for r in rows]); ss=np.array([r['season'] for r in rows])
    ww=np.array([r['week'] for r in rows]);tr=np.where(ss==2023)[0];te=np.where(ss!=2023)[0]
    assert all(len(np.where(ss==s)[0])==result['coverage'][str(s)]['cases'] for s in (2022,2023,2024))
    if not result['coverage_gate']:
        print('Coverage gate failed; no score.')
        return
    Y=np.column_stack([y,*artificial(rows,X,cue,tr)])
    p0=fit_predict(X,Y,tr,te,ww)
    p1=fit_predict(np.column_stack((X,cue)),Y,tr,te,ww)
    e0=np.abs(p0-Y[te]);e1=np.abs(p1-Y[te]);gains=e0-e1
    wg=group_means(gains,ww[te]);g=wg.mean(0)
    m0=group_means(e0,ww[te]).mean(0);m1=group_means(e1,ww[te]).mean(0)
    o=result['observed']; errors=[]
    def same(x,y):
        errors.append(float(np.max(np.abs(np.array(x)-np.array(y)))))
        assert errors[-1]<1e-10
    same([m0[0],m1[0],g[0]],[o['M0_MAE'],o['M1_MAE'],o['gain']])
    same(wg[:,0],[w['gain'] for w in o['weeks']])
    season=[]
    for s in (2022,2024):
        mask=ss[te]==s
        v=group_means(gains[mask],ww[te][mask]).mean(0)
        season.append(v);same(v[0],o['season'][str(s)]['gain'])
    rng=np.random.default_rng(202612253)
    index=rng.integers(len(wg),size=(4000,len(wg)))
    # Alternative bootstrap: index and average week scores, in batches.
    bs=np.concatenate([wg[q].mean(1) for q in np.array_split(index,80)],axis=0)
    bs.sort(axis=0);lo=bs[100];hi=bs[3899]
    same([lo[0],hi[0]],o['CI95'])
    sh=[]
    for c in permuted(rows,cue):
        p=fit_predict(np.column_stack((X,c)),Y,tr,te,ww)
        sh.append(group_means(e0-np.abs(p-Y[te]),ww[te]).mean(0))
    sh=np.array(sh);limit=np.sort(sh,axis=0)[189]
    same(sh[:,0],o['placebo_gains']);same(limit[0],o['placebo_limit'])
    rules=np.stack([g>=.02,lo>0,season[0]>0,season[1]>0,g>limit])
    passed=np.all(rules,axis=0)
    assert bool(passed[0])==o['pass']
    for j,d in enumerate((0.,.1,.2)):
        sub=slice(1+100*j,1+100*(j+1)); r=result['synthetic'][str(d)]
        assert int(passed[sub].sum())==r['passes']
        assert rules[:,sub].sum(1).tolist()==r['criteria_pass_counts']
        same(g[sub].mean(),r['mean_gain'])
    print(f"Alternate weighted augmented SVD: all observed weekly/season/199 placebo gains, bootstrap endpoints and 300 synthetic decisions agree; maximum reported numeric difference {max(errors):.3g}.")
    print("Forecast decision:",o['pass'],"; plant passes:",[result['synthetic'][str(d)]['passes'] for d in (0.,.1,.2)])

if __name__=='__main__':
    main()
