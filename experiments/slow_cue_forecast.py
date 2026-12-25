"""T-2874: frozen retrospective slow-click cue forecast. Python 3.9/NumPy.
Original tables stay outside the submission; aggregate result only.
"""
import argparse
import collections as C
import csv
import datetime as D
import hashlib
import json
import math
import re
from pathlib import Path
import numpy as np

SEASONS=(2022,2023,2024)
HASH={
'2022-bouts.csv':'878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
'2022-listeners.csv':'01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4',
'2022-recordings.csv':'22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
'2023-bouts.csv':'173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
'2023-listeners.csv':'43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919',
'2023-recordings.csv':'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
'2024-bouts.csv':'65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
'2024-listeners.csv':'9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40',
'2024-recordings.csv':'62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9'}
FEATURES=("recent","earlier","recent_log_count","earlier_log_count","last_active",
          "prior_fraction","n_other","other_recent","angular_sep","log_duration",
          "snr","low","recording_seconds","cutoff_fraction","tod_sin","tod_cos","doy_sin","doy_cos")
CUES=("gap","scatter","log_click_count")
N_BOOT=4000
N_PERM=199
N_SIM=100


def checked_rows(folder,name):
    data=(Path(folder)/name).read_bytes()
    if hashlib.sha256(data).hexdigest()!=HASH[name]:
        raise ValueError("hash differs: "+name)
    return list(csv.DictReader(data.decode().splitlines()))


def stamp(name):
    return D.datetime.strptime(re.search(r'\d{8}T\d{6}',name).group(),'%Y%m%dT%H%M%S').replace(tzinfo=D.timezone.utc)


def week(t):
    return int(t.timestamp()//60)//10080


def activity(s):
    return sum(c>=2 for c in s)/len(s)


def angle(a,b):
    return abs((a-b+180)%360-180)


def load(folder):
    r,b,l={},C.defaultdict(list),C.defaultdict(list)
    counts={s:C.Counter() for s in SEASONS}
    for s in SEASONS:
        for x in checked_rows(folder,f"{s}-recordings.csv"):
            name=x['recording']
            assert name not in r
            t=stamp(name); sec=int(x['seconds'])
            assert sec>0
            r[name]=(s,sec,t,week(t))
            counts[s]['recordings']+=1
        for j,x in enumerate(checked_rows(folder,f"{s}-bouts.csv")):
            name=x['recording']; assert r[name][0]==s
            counts[s]['bouts']+=1
            try:
                v={k:float(x[k]) for k in ('begin','end','clicks','gap','scatter','bearing','snr','low')}
                valid=(all(math.isfinite(a) for a in v.values()) and
                       0<=v['begin']<v['end']<=r[name][1] and
                       v['clicks']>0 and v['gap']>0 and v['scatter']>=0)
            except (ValueError,TypeError):
                valid=False; v={}
            if not valid:
                counts[s]['invalid_bout_rows']+=1
            b[name].append((j,v if valid else None))
        for j,x in enumerate(checked_rows(folder,f"{s}-listeners.csv")):
            name=x['recording']; assert r[name][0]==s
            if x['who']!='listener':
                counts[s]['nonlistener_rows']+=1
                continue
            counts[s]['listener_rows']+=1
            try:
                a=float(x['bearing'])
                n=[int(c,36) for c in x['clicks_in_5s']]
                p=[int(c) for c in x['pace_in_10s_ms'].split()]
                if not (math.isfinite(a) and all(c>=0 for c in p)
                        and len(n)>=r[name][1]//5 and len(p)>=r[name][1]//10):
                    raise ValueError
                l[name].append((j,a,n,p))
            except (ValueError,TypeError):
                counts[s]['invalid_listener_rows']+=1
    return r,b,l,counts


def cases(folder):
    r,b,l,counts=load(folder)
    wseason=C.defaultdict(set)
    for s,_,_,w in r.values(): wseason[w].add(s)
    excluded={w for w,ss in wseason.items() if len(ss)>1}
    out=[]
    for name in sorted(r,key=lambda n:(r[n][0],n)):
        s,seconds,t,w=r[name]; co=counts[s]
        if w in excluded:
            co['cross_season_week_recordings']+=1
            continue
        if not b[name]:
            continue
        co['bout_recordings']+=1
        if any(v is None for _,v in b[name]):
            co['invalid_bout_recordings']+=1
            continue
        opportunities=[]
        for j,v in b[name]:
            i=math.floor((v['end']+20)/5)+1
            if i<12 or 5*(i+6)>seconds:
                co['timing_rejected_bouts']+=1
                continue
            if any(k!=j and u['begin']<5*i and u['end']>=v['begin'] for k,u in b[name]):
                co['overlap_rejected_bouts']+=1
                continue
            co['timing_eligible_bouts']+=1
            opportunities.append((i,v['end'],v['begin'],j,v))
        for i,_,_,j,v in sorted(opportunities,key=lambda q:q[:4]):
            elig=[]
            co['attempted_bouts']+=1
            for ident,a,n,p in l[name]:
                co['attempted_listener_rows']+=1
                sep=angle(a,v['bearing'])
                if sep<=15:
                    co['bearing_rejected']+=1
                elif len(n)<i+6:
                    co['target_bins_missing']+=1
                elif sum(n[:i])<30 or sum(q>0 for q in p[:(5*i)//10])<2:
                    co['prior_support_rejected']+=1
                else:
                    elig.append((ident,sep,n,activity(n[i-6:i])))
            if not elig:
                co['no_supported_listener_bouts']+=1
                continue
            co['selected_recordings']+=1
            co['cases']+=len(elig)
            dur=v['end']-v['begin']
            tod=(t.hour*3600+t.minute*60+t.second)*2*math.pi/86400
            doy=(t.timetuple().tm_yday-1)*2*math.pi/365.25
            quiet=not any(k!=j and u['begin']<5*(i+6) and u['end']>5*i
                          for k,u in b[name])
            clear=v['clicks']>=7 and v['scatter']<.05
            for ident,sep,n,recent in elig:
                other=[q[3] for q in elig if q[0]!=ident]
                x=[recent,activity(n[i-12:i-6]), math.log1p(sum(n[i-6:i])),
                   math.log1p(sum(n[i-12:i-6])),float(n[i-1]>=2),activity(n[:i]),
                   len(other),sum(other)/len(other) if other else 0.,sep,
                   math.log1p(dur),v['snr'],v['low'],seconds,5*i/seconds,
                   math.sin(tod),math.cos(tod),math.sin(doy),math.cos(doy)]
                cue=[v['gap'],v['scatter'],math.log1p(v['clicks'])]
                out.append(dict(season=s,name=name,week=w,month=t.strftime('%Y-%m'),
                                durbin=sum(dur>=z for z in (30,60,120)), id=(s,j,ident),
                                i=i,x=x,cue=cue,y=activity(n[i:i+6]),clear=clear,quiet=quiet))
            break
    return out,{str(s):dict(c) for s,c in counts.items()},sorted(excluded)


def group_arrays(rows):
    X=np.array([q['x'] for q in rows],float)
    CUE=np.array([q['cue'] for q in rows],float)
    Y=np.array([q['y'] for q in rows],float)
    seasons=np.array([q['season'] for q in rows],int)
    weeks=np.array([q['week'] for q in rows],int)
    tr=np.flatnonzero(seasons==2023)
    te=np.flatnonzero(seasons!=2023)
    return X,CUE,Y,seasons,weeks,tr,te


def strata(rows):
    by=C.defaultdict(set)
    for q in rows:
        by[(q['season'],q['month'],q['durbin'])].add(q['name'])
    return {k:sorted(v) for k,v in sorted(by.items())}


def shuffle_maps(rows):
    st=strata(rows)
    names=sorted({q['name'] for q in rows})
    name_index={n:j for j,n in enumerate(names)}
    row_rec=np.array([name_index[q['name']] for q in rows],int)
    first={q['name']:i for i,q in reversed(list(enumerate(rows)))}
    first_ix=np.array([first[n] for n in names])
    rng=np.random.default_rng(202612254)
    maps=[]
    for _ in range(N_PERM):
        donor=np.arange(len(names))
        for v in st.values():
            ix=np.array([name_index[n] for n in v],int)
            donor[ix]=rng.permutation(ix)
        maps.append(first_ix[donor[row_rec]])
    return maps


def weights(weeks):
    n=C.Counter(weeks.tolist())
    return np.array([len(weeks)/(len(n)*n[x]) for x in weeks],float)


def mm(a,b):
    # Explicit contraction avoids spurious floating-point status warnings
    # from the first host BLAS matmul run; the equations are unchanged.
    out=np.einsum("ij,jk->ik" if b.ndim==2 else "ij,j->i",a,b,optimize=False)
    if not np.isfinite(out).all():
        raise ArithmeticError("nonfinite matrix product")
    return out


def predict(X,Y,tr,te,weeks):
    """All target columns together, training-only weighted normal equations."""
    train,test=X[tr],X[te]
    w=weights(weeks[tr])
    mu=np.average(train,axis=0,weights=w)
    sd=np.sqrt(np.average((train-mu)**2,axis=0,weights=w))
    good=sd>1e-12
    a=(train[:,good]-mu[good])/sd[good]
    b=(test[:,good]-mu[good])/sd[good]
    target=Y[tr,:]
    center=np.average(target,axis=0,weights=w)
    coef=np.linalg.solve(mm(a.T,w[:,None]*a)+np.eye(a.shape[1]),
                        mm(a.T,w[:,None]*(target-center)))
    return np.clip(mm(b,coef)+center,0,1)


def matrix(weeks):
    u=np.unique(weeks)
    a=(u[:,None]==weeks[None,:]).astype(float)
    return u,a/a.sum(axis=1)[:,None]


def boot_weights(n):
    rng=np.random.default_rng(202612253)
    picks=rng.integers(n,size=(N_BOOT,n))
    return np.array([np.bincount(p,minlength=n)/n for p in picks])


def plant(rows,X,CUE,tr,weeks):
    wnames=sorted(set(weeks)); rnames=sorted({q['name'] for q in rows})
    windex={w:i for i,w in enumerate(wnames)}
    rindex={r:i for i,r in enumerate(rnames)}
    rng=np.random.default_rng(202612255)
    wnoise=rng.normal(0,.05,(len(wnames),N_SIM))
    rnoise=rng.normal(0,.10,(len(rnames),N_SIM))
    uniform=rng.random((len(rows),6,N_SIM))
    probability=(.15+.65*X[:,0]+.10*X[:,1]+.05*X[:,7])[:,None]
    probability=probability+wnoise[[windex[w] for w in weeks]]+rnoise[[rindex[q['name']] for q in rows]]
    gap=CUE[:,0]; sd=gap[tr].std()
    z=np.clip((gap-gap[tr].mean())/sd,-2,2) if sd>1e-12 else np.zeros(len(rows))
    return [np.mean(uniform<np.clip(probability+d*z[:,None],.02,.98)[:,None,:],axis=1)
            for d in (0.,.10,.20)]


def wilson(k,n):
    z=1.959963984540054
    p=k/n
    g=1+z*z/n
    center=(p+z*z/(2*n))/g
    half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/g
    return [max(0,center-half),min(1,center+half)]


def score(rows,counts,excluded):
    X,cue,y,seas,weeks,tr,te=group_arrays(rows)
    st=strata(rows)
    coverage={}
    for s in SEASONS:
        ids=np.flatnonzero(seas==s)
        names={rows[i]['name'] for i in ids}
        move=sum(len(v) for k,v in st.items() if k[0]==s and len(v)>=2)
        coverage[str(s)]={'cases':len(ids),'recordings':len(names),
                          'weeks':len(set(weeks[ids])),'shuffleable_recordings':move}
    tw=set(weeks[te]); trainweeks=set(weeks[tr])
    assert not (tw&trainweeks)
    testnames=sum(coverage[str(s)]['recordings'] for s in (2022,2024))
    testmove=sum(coverage[str(s)]['shuffleable_recordings'] for s in (2022,2024))
    trnames=coverage['2023']['recordings']
    gate=(len(tr)>=100 and len(te)>=100 and len(trainweeks)>=12 and len(tw)>=12
          and min(coverage['2022']['weeks'],coverage['2024']['weeks'])>=5
          and coverage['2023']['shuffleable_recordings']>=.5*trnames
          and testmove>=.5*testnames)
    result={'source_sha256':HASH,'counts':counts,'excluded_cross_season_weeks':excluded,
            'coverage':coverage,'coverage_gate':bool(gate),'features':FEATURES,'cues':CUES}
    if not gate:
        result['verdict']='Coverage failed, no models or plants scored.'
        return result
    Y=np.column_stack([y,*plant(rows,X,cue,tr,weeks)])
    Yt=Y[te]
    p0=predict(X,Y,tr,te,weeks)
    p1=predict(np.column_stack((X,cue)),Y,tr,te,weeks)
    e0=np.abs(p0-Yt)
    e1=np.abs(p1-Yt)
    gain=e0-e1
    wu,A=matrix(weeks[te])
    gweek=mm(A,gain)
    m0=mm(A,e0); m1=mm(A,e1)
    g=gweek.mean(axis=0)
    season_g=[]
    season_results={}
    for s in (2022,2024):
        mask=seas[te]==s
        _,B=matrix(weeks[te][mask])
        gm=(mm(B,gain[mask])).mean(axis=0)
        season_g.append(gm)
        season_results[str(s)]={'cases':int(mask.sum()),'weeks':len(B),'M0_MAE':float((mm(B,e0[mask,0])).mean()),
                                'M1_MAE':float((mm(B,e1[mask,0])).mean()),'gain':float(gm[0])}
    bw=boot_weights(len(wu))
    samples=np.sort(mm(bw,gweek),axis=0)
    lo,hi=samples[100],samples[3899]
    null=[]
    for k,ix in enumerate(shuffle_maps(rows)):
        p=predict(np.column_stack((X,cue[ix])),Y,tr,te,weeks)
        null.append((mm(A,e0-np.abs(p-Yt))).mean(axis=0))
    null=np.array(null)
    limit=np.sort(null,axis=0)[189]
    criteria=np.array([g>=.02,lo>0,season_g[0]>0,season_g[1]>0,g>limit])
    passed=np.all(criteria,axis=0)
    sim={}
    for j,d in enumerate((0.,.10,.20)):
        sl=slice(1+j*N_SIM,1+(j+1)*N_SIM)
        n=int(passed[sl].sum())
        sim[str(d)]={'passes':n,'trials':N_SIM,'rate':n/N_SIM,'wilson95':wilson(n,N_SIM),
                     'mean_gain':float(g[sl].mean()),
                     'criteria_pass_counts':criteria[:,sl].sum(axis=1).tolist()}
    omit=(gweek[:,0].sum()-gweek[:,0])/(len(wu)-1)
    n_per=np.array([(weeks[te]==w).sum() for w in wu])
    sensitivity={}
    for k in ('clear','quiet'):
        mask=np.array([rows[j][k] for j in te],bool)
        if mask.any():
            _,B=matrix(weeks[te][mask])
            sensitivity[k]={'cases':int(mask.sum()),'weeks':len(B),
                            'M0_MAE':float((mm(B,e0[mask,0])).mean()),
                            'M1_MAE':float((mm(B,e1[mask,0])).mean()),
                            'gain':float((mm(B,gain[mask,0])).mean())}
        else:
            sensitivity[k]={'cases':0,'weeks':0}
    result.update(observed={'M0_MAE':float(m0[:,0].mean()),'M1_MAE':float(m1[:,0].mean()),
                           'gain':float(g[0]),'CI95':[float(lo[0]),float(hi[0])],
                           'pooled_M0':float(e0[:,0].mean()),'pooled_M1':float(e1[:,0].mean()),
                           'season':season_results,'placebo_limit':float(limit[0]),
                           'placebo_gains':null[:,0].tolist(),
                           'placebo_as_good':int((null[:,0]>=g[0]).sum()),
                           'criteria':dict(zip(['gain_ge_.02','CI_lower_gt_0','2022_positive','2024_positive','above_placebo'],
                                               criteria[:,0].tolist())),
                           'pass':bool(passed[0]),'omit_range':[float(omit.min()),float(omit.max())],
                           'largest_week_cases':int(n_per.max()),'omit_largest_gain':float(omit[np.argmax(n_per)]),
                           'case_improve_worsen_tie':[int((gain[:,0]>1e-12).sum()),
                                                      int((gain[:,0]<-1e-12).sum()),
                                                      int((abs(gain[:,0])<=1e-12).sum())],
                           'weeks':[{'week':int(w),'cases':int(n),
                                     'M0_MAE':float(a),'M1_MAE':float(b),'gain':float(c)}
                                    for w,n,a,b,c in zip(wu,n_per,m0[:,0],m1[:,0],gweek[:,0])]},
                  sensitivity=sensitivity,synthetic=sim,
                  verdict='Forecast criterion passed (exploratory only).' if passed[0] else 'Forecast criterion failed; no biological absence claim.')
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument('input')
    p.add_argument('--out',required=True)
    args=p.parse_args()
    rows,counts,excluded=cases(args.input)
    result=score(rows,counts,excluded)
    Path(args.out).write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ('coverage','coverage_gate','verdict')},indent=2))
    if result['coverage_gate']:
        q=result['observed']
        print(json.dumps({k:q[k] for k in ('M0_MAE','M1_MAE','gain','CI95','season','placebo_limit','criteria','pass')},indent=2))
        print(json.dumps(result['synthetic'],indent=2))


if __name__=='__main__':
    main()
