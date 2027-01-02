#!/usr/bin/env python3
"""Synthetic fitted-slowness rows through actual T-2986 tracker/table producer."""
import argparse, csv, hashlib, io, json, math, sys, pathlib, tempfile
from collections import Counter
import numpy as np

PIN='a355e81065eacbe2079f581d4552664d733478e7'
SEC=540
PHASES=(180,195,210,225)
CONTEXTS={'clean':(0,), 'noisy':(0,1,2), 'gap':(0,1,2), 'nearby':(0,1,2)}
TYPES=('ramp','20','30','60','120')
SRC_NAMES=('R','N','C')

def circ(x): return (x+180)%360-180

def plant(t,t0,sign,kind):
    z=np.asarray(t,dtype=float)-t0
    if kind=='null': return np.zeros_like(z)
    if kind=='ramp': return sign*2*np.maximum(z,0)/60
    D=int(kind)
    return sign*2*np.maximum(0,1-abs(2*z/D-1))

def generator(t0,context,seed,kind,sign,cal):
    starts=[.20,t0+.57,.43]
    cadence=[.83,1.07,.91]
    center=[-70.,20.,-64.]
    count=3 if context=='nearby' else 2
    a=np.cross(cal['up'],[1,0,0]);a/=np.linalg.norm(a)
    b=np.cross(cal['up'],a)
    inv=np.linalg.inv(cal['T'].T)
    tables=[]; labels=[]; truth={}; scheduled={}; removed={}
    for i in range(count):
        t=np.arange(starts[i],SEC,cadence[i],dtype=float)
        n=len(t);scheduled[SRC_NAMES[i]]=n
        rng=np.random.default_rng(1000*i+seed)
        az_noise=rng.normal(0,.4,n) if context!='clean' else np.zeros(n)
        el_noise=rng.normal(0,.3,n) if context!='clean' else np.zeros(n)
        keep=rng.random(n)>=.1 if context!='clean' else np.ones(n,bool)
        if context=='gap' and i==0:keep &= ~((t>=t0+10)&(t<t0+40))
        shift=plant(t,t0,sign,kind) if i==0 else np.zeros(n)
        az=np.deg2rad(center[i]-90+shift+az_noise);el=np.deg2rad(8+el_noise)
        u=np.cos(el)[:,None]*(np.cos(az)[:,None]*a+np.sin(az)[:,None]*b)+np.sin(el)[:,None]*cal['up']
        d=np.column_stack([t,np.full(n,19 if i==2 else 20.),u@inv,np.full(n,-60.),np.full(n,.1),np.full(n,.9),np.full(n,3.),np.full(n,.7)]).astype('f4')
        removed[SRC_NAMES[i]]=int((~keep).sum())
        tables.append(d[keep]);labels.append(np.full(keep.sum(),i,dtype=int))
    d=np.concatenate(tables);owners=np.concatenate(labels)
    o=np.argsort(d[:,0],kind='stable');d,owners=d[o],owners[o]
    collided=Counter()
    while True:
        close=np.flatnonzero(np.diff(d[:,0])<.008)
        if not len(close):break
        gone=np.unique(np.where(d[close,1]<d[close+1,1],close,close+1))
        collided.update(owners[gone].tolist())
        d,owners=np.delete(d,gone,axis=0),np.delete(owners,gone)
    assert len(np.unique(d[:,0]))==len(d)
    for i in range(count):truth[SRC_NAMES[i]]=d[owners==i,0].astype(float)
    return d,truth,scheduled,removed,{SRC_NAMES[i]:collided[i] for i in range(count)}

def parse(lines, cols): return list(csv.DictReader(io.StringIO(','.join(cols)+'\n'+'\n'.join(lines))))

def run_scene(t0,context,seed,kind,sign,cal,staging,listen,tables,lander):
    d,truth,sched,drop,coll=generator(t0,context,seed,kind,sign,cal)
    u=lander.usable(d)
    assert np.array_equal(u,d),'generated rows filtered by usable'
    rowtruth={k:set(v.tolist()) for k,v in truth.items()}
    sceneid=f'{context}-{seed}-{t0}-{kind}-{sign:+d}'
    np.savez(staging,d=d,noise=np.full(SEC,-60,dtype='f4'),background=np.full((SEC//60,9),-60,dtype='f4'))
    out,every,bymin=tables.one(('2022','SYNTH.20990101T000000Z',staging))
    whales=tables.alone(listen.whales(d,cal,SEC))
    wrows=parse(out['whales'],tables.COLUMNS['whales']);mrows=parse(out['minutes'],tables.COLUMNS['minutes'])
    rec=parse(out['recordings'],tables.COLUMNS['recordings'])[0]
    assert len(whales)==len(wrows)==int(rec['whales'])
    trace=[];claims={};member={};ties={}
    for i,(s,g,t) in enumerate(whales):
        times=set(t.astype('f4').astype(float).tolist());member[i]=times
        bearing=tables.compass(lander.azel(g,cal['up'])[0])
        ms={int(x['minute']):[float(x['bearing']),int(x['clicks'])] for x in mrows if int(x['whale'])==i}
        cols=[int(wrows[i]['whale']),int(wrows[i]['first']),int(wrows[i]['last'])]
        assert cols==[i,int(s[0]),int(s[-1])]
        # independently cross-check producer's interpolation & rounding from actual tracked knots
        interp=np.interp(np.array(list(ms))*60+30,s,np.unwrap(lander.azel(g,cal['up'])[0],period=360))
        expected=tables.compass(interp)
        for (mid,(b,_)),exp in zip(ms.items(),expected):
            assert abs(circ(b-exp))<=.05000001,(sceneid,mid,b,exp)
        trace.append({'idx':i,'first':float(s[0]),'last':float(s[-1]),'n':len(times),
                      'overlaps':{k:len(times&v) for k,v in rowtruth.items()},
                      'knots':{str(int(x)):float(y) for x,y in zip(s,bearing)},
                      'minutes':{str(k*60+30):v for k,v in ms.items()}})
    # output label verification: producer every_click assigns the later track when a click in >1.
    for i,t in enumerate(every['second']):
        assert int(every['whale'][i])==max((j for j,v in member.items() if float(t) in v),default=-1)
    for k,v in rowtruth.items():
        av=[(len(v&times),i) for i,times in member.items()];best=max((z[0] for z in av),default=0)
        winners=[i for n,i in av if n==best and n>0]
        if not winners:claims[k]={'status':'no-overlap','idx':None,'overlap':0,'recall':0.,'precision':0.};continue
        idx=winners[0];prec=best/len(member[idx]);recall=best/len(v) if len(v) else 0.
        status='matched' if len(winners)==1 and min(prec,recall)>=.5 else ('tie' if len(winners)>1 else 'below-mutual-half')
        claims[k]={'status':status,'idx':idx if status=='matched' else None,'best_idx':idx,'overlap':best,'recall':recall,'precision':prec,'scheduled_recall':best/sched[k]}
    good=[(k,v['idx']) for k,v in claims.items() if v['status']=='matched']
    for k,i in good:
        if sum(j==i for _,j in good)>1:
            claims[k]['status']='shared-match';claims[k]['idx']=None
    # store truth source times only for synthetic clean rows; independent recount can regenerate others.
    return {'id':sceneid,'context':context,'seed':seed,'t0':t0,'kind':kind,'sign':sign,'fit':float(rec['fit']) if rec['fit'] else None,
            'd_n':len(d),'retained':{k:len(v) for k,v in truth.items()},'scheduled':sched,'dropped':drop,'collision':coll,'matches':claims,'tracks':trace,
            'clean_R_times':truth['R'].tolist() if context=='clean' else [],'first_click_N':float(truth['N'][0]) if len(truth['N']) else None}

def tr(sc,k):
    m=sc['matches'][k];return sc['tracks'][m['idx']] if m['idx'] is not None else None

def mapstage(sc,k,stage):
    w=tr(sc,k)
    if w is None:return {}
    if stage=='knots':return {int(t):float(b) for t,b in w['knots'].items()}
    return {int(t):float(x[0]) for t,x in w['minutes'].items() if x[1]>0}

def parent_scores(sc,minute):
    r=mapstage(sc,'R','minutes');n=mapstage(sc,'N','minutes')
    mid=60*minute+30;times=[mid+60*j for j in range(-2,3)]
    if mid not in n or not all(t in r for t in times):return None,'missing-clicked-minute'
    gaps=[abs(circ(n[mid]-r[t])) for t in times]
    if gaps[2]<15 or any(not 8<=x<=172 for x in gaps):return None,'gap-screen'
    return (-(gaps[1]-2*gaps[2]+gaps[3]),(gaps[3]-gaps[4])-(gaps[0]-gaps[1])),''

def ideal_scores(t0,kind,s,minute):
    t=np.array([60*(minute+j)+30 for j in range(-2,3)])
    g=90-plant(t,t0,s,kind)
    return (-(g[1]-2*g[2]+g[3]),(g[3]-g[4])-(g[0]-g[1]))

def pair_score(sc,base):
    t0=sc['t0'];sign=sc['sign'];kind=sc['kind']
    row={'id':sc['id'],'context':sc['context'],'seed':sc['seed'],'t0':t0,'kind':kind,'sign':sign,'status':'ok','parent_status':'unavailable',
         'fit':sc['fit'],'tracks_plant':len(sc['tracks']),'tracks_null':len(base['tracks'])}
    for label,q in [('plant',sc),('null',base)]:
        for src in ('R','N','C'):
            if src in q['matches']:
                x=q['matches'][src];row[f'{label}_{src}_status']=x['status'];row[f'{label}_{src}_precision']=x['precision'];row[f'{label}_{src}_recall']=x['recall'];row[f'{label}_{src}_scheduled_recall']=x.get('scheduled_recall',0)
    if any((q['fit'] or -1)<70 for q in (sc,base)):row['status']='fit-screen';return row
    if any(tr(q,k) is None for q in (sc,base) for k in ('R','N')):row['status']='missing-or-ambiguous-source';return row
    for stage,grid,first in [('knots',30,30),('minutes',60,30)]:
        current=mapstage(sc,'R',stage);before=mapstage(base,'R',stage)
        expected=[t for t in range(first,SEC,grid) if t0-30<=t<=t0+180]
        ticks=[t for t in expected if t in current and t in before]
        row[f'{stage}_expected']=len(expected);row[f'{stage}_common']=len(ticks)
        row[f'{stage}_ideal_full']=max(sign*plant(np.array(expected),t0,sign,kind),default=np.nan)
        if not ticks:continue
        vals=np.array([sign*circ(current[t]-before[t]) for t in ticks]);x=np.array(ticks)
        ideal=sign*plant(x,t0,sign,kind)
        row[f'{stage}_peak']=float(vals.max());row[f'{stage}_ideal_common']=float(ideal.max());row[f'{stage}_preabs']=max(map(abs,vals[x<t0]),default=0.)
        if kind!='ramp':
            row[f'{stage}_half_hit']=int(vals.max()>=1-1e-10)
            row[f'{stage}_material']=int(ideal.max()-vals.max()>=.25-1e-10)
        else:
            use=(x>=t0+60)&(x<=t0+180)
            if use.sum()>=2:row[f'{stage}_ramp_slope']=float(np.polyfit(x[use]/60,vals[use],1)[0])
        if sc['context']=='clean' and stage=='knots' and kind!='ramp':
            D=int(kind);pred=2*np.maximum(0,1-np.maximum(30,2*abs(x-(t0+D/2)))/D)
            row['clean_continuous_oracle_error']=float(np.max(abs(pred-vals)))
            # Exact discrete scalar bearing median on retained synthetic click rows in actual beam window.
            # The actual tracker uses componentwise medians; comparison tolerance as in plan.
            rr=np.array(sc['clean_R_times']);rb=np.array(base['clean_R_times']);assert np.array_equal(rr,rb)
            rrangle=sign*plant(rr,t0,sign,kind)
            dm=np.array([np.median(rrangle[(rr>=t-30)&(rr<t+30)]) for t in x])
            row['clean_discrete_oracle_error']=float(np.max(abs(dm-vals)))
    pn=tr(sc,'N')['first'];bn=tr(base,'N')['first'];row.update(first_N_plant=pn,first_N_null=bn,first_N_physical_click=sc['first_click_N'])
    if min(pn,bn)<90:row['parent_status']='newcomer-too-early';return row
    m=int(pn//60)
    if pn%60!=bn%60 or m!=int(bn//60):row['parent_status']='nominal-phase-changed';return row
    if SEC<60*(m+3):row['parent_status']='short-recording';return row
    p,err=parent_scores(sc,m);q,err2=parent_scores(base,m)
    if p is None or q is None:row['parent_status']=err or err2;return row
    ideal=ideal_scores(t0,kind,sign,m)
    row.update(parent_status='ok',parent_minute=m,original_raw_plant=p[0],original_raw_null=q[0],separated_raw_plant=p[1],separated_raw_null=q[1],
               original_signed=sign*(p[0]-q[0]),separated_signed=sign*(p[1]-q[1]),original_ideal=sign*ideal[0],separated_ideal=sign*ideal[1])
    return row

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path);args=ap.parse_args()
    import subprocess
    actual=subprocess.check_output(['git','-C',str(args.repo),'rev-parse','HEAD'],text=True).strip();assert actual==PIN,actual
    sys.path.insert(0,str(args.repo/'experiments/whale-minutes'))
    import listen,tables,lander,numba,llvmlite,scipy
    print('versions',sys.version.split()[0],np.__version__,scipy.__version__,numba.__version__,llvmlite.__version__,flush=True)
    assert numba.__version__=='0.63.1' and llvmlite.__version__=='0.46.0'
    cal=listen.array('2022','20990101T000000Z')
    args.out.mkdir(parents=True,exist_ok=False)
    rows=[];scene_count=0;status=Counter()
    with tempfile.TemporaryDirectory(dir=args.out) as temp, (args.out/'scenes.jsonl').open('w') as f:
        staging=pathlib.Path(temp)/'synthetic.npz'
        for context,seeds in CONTEXTS.items():
            for seed in seeds:
                for t0 in PHASES:
                    base=run_scene(t0,context,seed,'null',0,cal,staging,listen,tables,lander)
                    f.write(json.dumps(base,separators=(',',':'),allow_nan=False)+'\n');f.flush();scene_count+=1
                    for kind in TYPES:
                        for sign in (-1,1):
                            sc=run_scene(t0,context,seed,kind,sign,cal,staging,listen,tables,lander)
                            f.write(json.dumps(sc,separators=(',',':'),allow_nan=False)+'\n');scene_count+=1
                            row=pair_score(sc,base);rows.append(row);status[row['status']]+=1
                            if scene_count%22==0:print('scenes',scene_count,'pair statuses',dict(status),flush=True)
                    f.flush()
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with (args.out/'pairs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
    assert scene_count==440 and len(rows)==400
    print('complete',scene_count,len(rows),status,flush=True)

if __name__=='__main__':main()
