"""Plan 3f7e0cf0. Run from repository root with a local input directory."""
import csv, hashlib, json, os, random, runpy, sys, wave
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.signal import welch, find_peaks, resample_poly
from statistics import mean
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
sys.path.insert(0,str(HERE.parent/'s07-join-audit'))
from common import load_dc, load_map, decoy_pool, envelopes, detect, match_counts, pattern
PINS={'DominicaCodas.csv':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45','time.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856','codasp.csv':'770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b','codamd.csv':'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899'}
FS=120000
OFFS=np.arange(.495,.505+.000125,.00025)
SCALES=(.99,1.,1.01)
VARIANTS=('primary','physical512','physical2048','resample512','resample2048')
COMPARE=(('primary','physical512'),('physical512','physical2048'),('physical512','resample512'),('physical2048','resample2048'))

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def keyed(data,key):
    t=defaultdict(list)
    for i,r in enumerate(data,2):
        try:t[int(float(r[key]))].append((i,r))
        except (ValueError,TypeError):continue
    return t
def gaps(r,n):
    try:return [float(r['ICI'+str(k)]) for k in range(1,n)]
    except (ValueError,KeyError,TypeError):return []
def safe_float(v):
    try:return float(v)
    except (TypeError, ValueError):return float('nan')

def prepare(D):
    for n,h in PINS.items():
        assert digest(D/n)==h,n
    manifest=rows(HERE/'wav-sha256.csv')
    wavepins={int(r['clip']):(r['sha256'],int(r['bytes'])) for r in manifest}
    m={c:l for c,l in load_map(str(HERE.parent/'s07-join-audit'/'clip-rows.csv')).items() if 1204<=c<=1422}
    assert set(m)==set(wavepins)
    failures=[]
    for c,(h,n) in wavepins.items():
        p=D/f'{c}.wav'
        if not p.exists() or p.stat().st_size!=n or digest(p)!=h:failures.append(c)
    if failures: raise RuntimeError(f'missing/wrong input clips {len(failures)}: {failures}')
    dcnew=rows(D/'DominicaCodas.csv'); dc=load_dc(str(D/'DominicaCodas.csv')); ts=rows(D/'time.csv')
    dcids=keyed(dcnew,'codaNUM2018'); tids=keyed(ts,'codaNUM2018'); sp=keyed(rows(D/'codasp.csv'),'codanum'); md=keyed(rows(D/'codamd.csv'),'codanum')
    first={}
    for i,r in enumerate(ts[:218],2):first.setdefault(r['REC'],i)
    order=sorted(range(2,220),key=lambda l:(first[ts[l-2]['REC']],int(ts[l-2]['Whale']),l))
    tagmap=dict(zip([c for c in range(1204,1423) if c!=1390],order,strict=True))
    second=runpy.run_path(str(ROOT/'tools/coda_pairs.py'))['second']('S19A')
    tag=ts[0]['Tag']
    tagged=[]
    for l,r in enumerate(ts,2):
        if r['Tag']!=tag:continue
        s=safe_float(r['TsTo']);e=s+safe_float(r['Duration'])
        if np.isfinite(s) and np.isfinite(e):tagged.append((l,s,e))
    return m, tagmap, dc, dcnew, ts, dcids, tids, sp, md, second, tagged, decoy_pool(dc)

def eligibility(c,ctx):
    m,tagmap,dc,dcnew,ts,dcids,tids,sp,md,second,tagged,byn=ctx
    ln=m[c]; l=tagmap[c]; d=dcnew[ln-2]; t=ts[l-2]
    try:k=int(float(d['codaNUM2018']))
    except ValueError:return 'id',None
    if len(dcids[k])!=1 or len(tids[k])!=1 or tids[k][0][0]!=l:return 'id',None
    if not t['Tag'].endswith('061b'):return 'tag',None
    n=int(float(t['nClicks']))
    if n<3 or n!=int(float(d['nClicks'])):return 'count',None
    g=gaps(t,n);gd=gaps(d,n)
    if len(g)!=n-1 or len(gd)!=n-1 or not np.isfinite(g+gd).all() or min(g+gd)<.010 or any(abs(a-b)>.001 for a,b in zip(g,gd)):return 'gaps',None
    if len(sp[k])!=1 or len(md[k])!=1:return 'missing_label',None
    cs=sp[k][0][1];cm=md[k][0][1]
    if cs['focal']!='True' or cm['focal']!='True' or safe_float(t['Focal'])!=1:return 'not_focal',None
    labs=cs['autovpkcodastr']
    if len(labs)!=n or set(labs)-set('ai'):return 'label_length',None
    if l in second:return 'second_view',None
    s=safe_float(t['TsTo']);e=s+safe_float(t['Duration'])
    if not np.isfinite(s) or not np.isfinite(e):return 'time',None
    if any(ol!=l and os<=e+.01 and oe>=s-.01 for ol,os,oe in tagged):return 'overlap',None
    return 'ok',(c, l, k, t['REC'], n, g, labs, s,e,dc[ln],byn,dc)

def read_pcm(p):
    with wave.open(str(p),'rb') as w:
        if w.getsampwidth()!=2 or w.getnchannels()!=2 or w.getframerate()!=FS:return None
        return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2).astype(np.float64)

def anchored(d,pg):
    return max(int(match_counts(d,pg*s,OFFS,.002).max()) for s in SCALES)

def letter(cut,fs,nfft,distance):
    f,p=welch(cut,fs=fs,window='hann',nperseg=len(cut),noverlap=0,nfft=nfft,detrend='constant',return_onesided=True,scaling='density')
    b=p[(f>=1000)&(f<=10000)]
    if not np.isfinite(b).all() or b.max()<=0:raise ValueError('zero/nonfinite spectrum')
    pk=find_peaks(b,height=.25*b.max(),distance=distance)[0]
    return int(len(pk)>=2)

def labels_around(seg):
    assert len(seg)==2400
    v=seg[960:1380] # 1200 - 240, 1200 + 180
    w=resample_poly(seg,25,24,window=('kaiser',5.0),padtype='constant')
    wr=w[1000:1438]
    assert len(wr)==438
    return [letter(v,FS,512,6),letter(v,FS,512,1500/(FS/512)),letter(v,FS,2048,1500/(FS/2048)),letter(wr,125000,512,1500/(125000/512)),letter(wr,125000,2048,1500/(125000/2048))]

def picked(ch,m):
    lo,hi=m-240,m+241
    cut=ch[lo:hi]
    peak=lo+int(np.argmax(np.abs(cut)))
    issue=max(hi,peak+180)
    return peak,lo,hi,issue

def synthetic():
    tt=(np.arange(2400)-1200)/FS
    env=np.exp(-.5*(tt/.0004)**2)
    counts=np.zeros((2,5),int)
    for true in range(2):
        for j in range(16):
            p=2*np.pi*j/16
            x=env*np.cos(2*np.pi*3500*tt+p)
            if true:x+=env*np.cos(2*np.pi*7000*tt+p)
            counts[true]+=np.array(labels_around(x))==true
    return counts

def evaluate(D,case):
    c,l,k,rec,n,g,labs,s,e,dcrow,byn,dc=case
    z=read_pcm(D/f'{c}.wav')
    if z is None or abs(len(z)/FS-1-(e-s))>2/FS+1e-6:return 'format',None
    en=envelopes(z/32768.,FS,.5)[:,0]
    dt,_=detect(en,FS,15,5,.05)
    if anchored(dt,pattern(dcrow['ici']))!=n:return 'join',None
    rng=random.Random(c); pool=[i for i in byn[n] if dc[i]['date']!=dcrow['date']]
    dec=rng.sample(pool,min(40,len(pool)))
    if not dec or mean(anchored(dt,pattern(dc[i]['ici']))/n>=.8 for i in dec)>.25:return 'decoys',None
    ch=z[:,0]
    marks=np.rint((.5+np.r_[0,np.cumsum(g)])*FS).astype(int)
    out=[]
    for j,m in enumerate(marks):
        peak,lo,hi,issue=picked(ch,m)
        if peak<1200 or peak+1200>len(ch) or peak-240<0 or issue>len(ch):return 'window',None
        if any(abs(peak-other)<1200 for a,other in enumerate(marks) if a!=j):return 'near_mark',None
        bg=ch[m-3600:m-600]
        if len(bg)!=3000:return 'background',None
        snr=abs(ch[peak])/max(1.,np.sqrt(np.mean(bg**2)))
        if snr<8:return 'snr',None
        if np.any(np.abs(ch[peak-240:peak+180])>=32767) or np.any(np.abs(ch[lo:hi])>=32767):return 'clipped',None
        try:v=labels_around(ch[peak-1200:peak+1200])
        except ValueError:return 'spectrum',None
        xp=ch[:issue]
        pp,_,_,it=picked(xp,m)
        once=letter(xp[pp-240:pp+180],FS,512,6)
        assert (pp,it,once)==(peak,issue,v[0])
        true=int(labs[j]=='i')
        out.append({'clip':c,'ordinal':j+1,'n':n,'truth_i':true,'errors':[int(a!=true) for a in v],
                    'flips':[int(v[VARIANTS.index(a)]!=v[VARIANTS.index(b)]) for a,b in COMPARE],
                    'copy_error':int(labs[j-1]!=labs[j]) if j else None,
                    'delay_mark_samples':int(issue-m),'delay_peak_samples':int(issue-peak),
                    'mark_sample':int(m),'peak_sample':int(peak),'snr':float(snr)})
    return 'ok', (c,rec,s,e,out)

def aggregate(records,control):
    # connected padded intervals per REC, same tag
    groups={};end={};group_id=0
    for c,rec,s,e,items in sorted(records,key=lambda a:(a[1],a[2],a[0])):
        ll=s-.5; rr=e+.5
        if rec not in end or ll>end[rec][0]:
            group_id+=1; end[rec]=(rr,group_id)
        else:end[rec]=(max(rr,end[rec][0]),end[rec][1])
        groups[c]=end[rec][1]
    allrows=[dict(row,group=groups[c]) for c,_,_,_,items in records for row in items]
    def separate(rs,keys,name):
        if not rs:return {'n':0}
        byc=defaultdict(list);byg=defaultdict(list)
        for r in rs:byc[r['clip']].append(r);byg[r['group']].append(r)
        if name=='errors':f=lambda q:[mean(r[name][i] for r in q) for i in range(len(keys))]
        elif name=='flips':f=lambda q:[mean(r[name][i] for r in q) for i in range(len(keys))]
        else:f=lambda q:[mean(r['errors'][0] for r in q),mean(r['copy_error'] for r in q)]
        return {'n':len(rs),'codas':len(byc),'groups':len(byg),'counts':[round(v*len(rs)) for v in f(rs)],'pooled':dict(zip(keys,f(rs))),
                'equal_coda':dict(zip(keys,np.mean([f(a) for a in byc.values()],axis=0).tolist())),
                'equal_group':dict(zip(keys,np.mean([f(a) for a in byg.values()],axis=0).tolist()))}
    strata={'all':allrows,'nonterminal':[r for r in allrows if r['ordinal']<r['n']],
            'edge':[r for r in allrows if r['ordinal'] in (1,r['n'])],
            'interior':[r for r in allrows if 1<r['ordinal']<r['n']]}
    n_a=sum(any(r['truth_i']==0 for r in a[-1]) for a in records)
    n_i=sum(any(r['truth_i']==1 for r in a[-1]) for a in records)
    asummary={k:{'errors':separate(v,VARIANTS,'errors'),'flips':separate(v,[a+'→'+b for a,b in COMPARE],'flips')} for k,v in strata.items()}
    copy=separate(strata['interior'],['primary','copy'],'copy')
    gate=len(records)>=30 and len(allrows)>=150 and n_a>=10 and n_i>=10 and group_id>=5 and control.min()>=15
    consistency=gate and asummary['nonterminal']['errors']['equal_coda']['primary']<=.05 and copy['equal_coda']['primary']<copy['equal_coda']['copy']
    f=asummary['all']['flips']
    stability=gate and all(f[k][a+'→'+b]<.05 for a,b in COMPARE[1:] for k in ['pooled','equal_coda'])
    timing={}
    if allrows:
        for k in ['delay_mark_samples','delay_peak_samples','snr']:
            v=np.array([r[k] for r in allrows]); timing[k]=[float(v.min()),float(np.median(v)),float(v.max())]
    summary={'codas':len(records),'a_codas':n_a,'i_codas':n_i,'clicks':len(allrows),'groups':group_id,'coverage_gate':bool(gate),'synthetic_correct':control.tolist(),'summary':asummary,'copy':copy,'timing_min_median_max':timing,'consistency_pass':bool(consistency),'stability_pass':bool(stability)}
    return summary,allrows

def main():
    D=Path(sys.argv[1]);out=Path(sys.argv[2])
    ctx=prepare(D);control=synthetic()
    flow=Counter();logs=[];records=[]
    for c in sorted(ctx[0]):
        reason,case=eligibility(c,ctx)
        if reason=='ok':
            reason,record=evaluate(D,case)
            if reason=='ok':records.append(record)
        flow[reason]+=1;logs.append((c,reason))
    summary,raw=aggregate(records,control);summary['flow']=dict(flow);summary['numpy']=np.__version__
    import scipy
    summary['scipy']=scipy.__version__
    out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    with (out/'eligibility.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['clip','reason']);w.writerows(logs)
    # local-only replay records; not distributed because include labels/sample timing.
    (out/'local-replay.json').write_text(json.dumps(raw))
    print(json.dumps(summary,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
