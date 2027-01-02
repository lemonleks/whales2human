"""python3 score.py score | after : the rows of plan.md, once; then the checks without a vote"""
import csv,gzip,hashlib,re,shutil,subprocess,sys,tempfile
from pathlib import Path
import numpy as np
import pairs as P
say=lambda *a:print(*a,flush=True)
def show(name,r): say(f"{name:66s} {r['v']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), {r['pairs']} pairs, {r['trains']} trains, {r['weeks']} weeks worth {r['worth']:.0f}, error {r['se']:.3f}"); return r
def setup():
    T=P.Trains(P.load()); i,j,c=T.once(); cs=T.clear&T.sure; return T,i,j,c,np.where(T.firm,T.less(T.y,T.firm),np.nan),np.where(T.clear,T.less(T.y,T.clear),np.nan),np.where(cs,T.less(T.y,cs),np.nan)
def near(T,sp,differ=.15,lags=P.NEAR):
    a,b=T.apart(lags,~np.isnan(sp)); k=abs(sp[a]-sp[b])>=differ; return a[k],b[k]
def forecast(T,use=None,keep=True):
    """T-5150's score.py, unchanged, on our table"""
    use=T.clear if use is None else use
    root=Path(tempfile.mkdtemp()); (root/'experiments/next-train-pace').mkdir(parents=True); (root/'experiments/pace-hours-canada').mkdir()
    src=P.H.parent/'next-train-pace/score.py'; shutil.copy(src,root/'experiments/next-train-pace/score.py'); t=root/'experiments/pace-hours-canada/clear-trains.csv.gz'
    rows=['recorder,file,hour,start,end,clicks,pace,jitter,level,meanwhile,all_clicks,noise,spacing,peak,second']
    for k in np.flatnonzero(use):
        r,o=T.row[k],T.files[T.file[k]]; a,b=r['t'][0],r['t'][-1]; q=o['q']*2e-4+1e-4
        rows.append(f"{T.names[T.rec[k]]},{o['path'].split('/')[-1]},{T.h[k]:.4f},{a:.1f},{b:.1f},{len(r['t'])},{r['pace']:.4f},{r['jit']:.4f},{np.median(r['a']):.1f},{((q>=a-1e-3)&(q<=b+1e-3)).sum()},{o['n']},{o['noise']:.1f},{r['r1'][0]:.3f},{r['r1'][1]:.1f},{r['r1'][2]:.1f}")
    data=gzip.compress(('\n'.join(rows)+'\n').encode(),mtime=0); t.write_bytes(data)
    if keep: (P.H/'our-clear-trains.csv.gz').write_bytes(data)
    (root/'experiments/next-train-pace/inputs.sha256').write_text(hashlib.sha256(data).hexdigest()+'  experiments/pace-hours-canada/clear-trains.csv.gz\n')
    p=subprocess.run([sys.executable,'-I',str(root/'experiments/next-train-pace/score.py'),'--rows',str(root/'rows.csv')],capture_output=True,text=True); say(p.stdout[-6000:],p.stderr[-800:]); shutil.rmtree(root); return p.stdout
def score():
    T,i,j,c,z,zc,zs=setup(); k=~T.copies(i,j,c); a,b=i[k],j[k]
    n,d=near(T,T.sp),near(T,T.sp,lags=P.DAYS); R=show('R   different spacing, 0.5 to 3.1 h apart',P.like(T,zc,n)); RD=show('    that less 24 to 72 h apart',P.like(T,zc,n,d))
    sp=np.where(T.sure,T.sp,np.nan); n,d=near(T,sp),near(T,sp,lags=P.DAYS); RS=show('RS  the same, sure trains only',P.like(T,zs,n)); RSD=show('    that less 24 to 72 h apart',P.like(T,zs,n,d))
    say('--- F, output of T-5150 score.py on our table'); out=forecast(T); say('---')
    f=forecast_rule(out); cs=T.clear&T.sure; o1=T.otherday(np.r_[a,b],T.firm); own=np.load(P.SCAN/'company.npz'); own=(float(own['v']),own['V']); T0=show('T1 before our own part is taken off',P.like(T,z,(a,b))); say(f'    our own part, made-up company {own[0]:+.3f}'); T1=show('T1  two animals at once',P.like(T,z,(a,b),off=own)); show('    control: one of them and trains of other days, same hour',P.like(T,z,o1)); D1=show('    T1 less the control',P.like(T,z,(a,b),o1,off=own))
    v={'R':P.verdict('R',(R,RD)),'RS':P.verdict('RS',(RS,RSD)),'F':f,'T1':P.verdict('T1',(T1,D1,T0)),'T2':'no vote'}; t2=T.third(a,b)
    if len(t2[0])>=20: o2=T.otherday(t2[0],cs); T2=show('T2  one of them and a train that reads like the other',P.like(T,zs,t2)); show('    control',P.like(T,zs,o2)); D2=show('    T2 less the control',P.like(T,zs,t2,o2)); v['T2']=P.verdict('T2',(T2,D2))
    else: say('T2:',len(t2[0]),'pairs')
    say('ROWS',v,'(a row whose gate failed has no vote, see gates.txt)')
def forecast_rule(out):
    """saving S and its 95% interval as printed by T-5150's program"""
    S=float(re.search(r'^test( \S+){6} (\S+) \S+$',out,re.M)[2]); lo,hi=map(float,re.search(r'intervals 7 \d+ \[\((\S+), (\S+?)\)',out).groups()); say(f'F   saving {S:.2%} ({lo:.2%} to {hi:.2%})'); return 'yes' if S>=.01 and lo>0 else 'no' if S<=0 else 'undecided'
def after():
    T,i,j,c,z,zc,zs=setup(); k=~T.copies(i,j,c); a,b=i[k],j[k]; t2=T.third(a,b); L=lambda n,z,p,**q:show(n,P.like(T,z,p,**q)) if len(p[0])>=20 else say(f'{n:66s} only {len(p[0])} pairs')
    for lab,zz,p in (('T1',z,(a,b)),('T2',zs,t2),('R',zc,near(T,T.sp))):
        v=[(P.like(T,zz,tuple(x[T.rec[p[0]]!=r] for x in p)),T.names[r]) for r in range(len(T.names))]; lo,hi=min(v,key=lambda x:x[0]['v']),max(v,key=lambda x:x[0]['v']); show(f'{lab} without {lo[1]} (lowest)',lo[0]); show(f'{lab} without {hi[1]} (highest)',hi[0])
        for r in range(len(T.names)): L(f'   {lab} {T.names[r]} alone',zz,tuple(x[T.rec[p[0]]==r] for x in p))
        st=np.array([int(re.search(r'stn(\d+)',T.names[r])[1]) for r in T.rec]); L(f'{lab}, whole stations drawn',zz,p,unit=st); L(f'{lab}, 28 days drawn',zz,p,unit=T.rec*1000+(T.h//672).astype(int))
    def hours(use):
        g=T.rec*24+(T.h%24).astype(int); return T.y-(np.bincount(g[use],T.y[use],g.max()+1)/np.maximum(1,np.bincount(g[use],minlength=g.max()+1)))[g]
    def slow(use,w):
        g=np.unique(T.rec*10000+(T.h//w).astype(int),return_inverse=True)[1]; return T.y-(np.bincount(g[use],T.y[use],g.max()+1)/np.maximum(1,np.bincount(g[use],minlength=g.max()+1)))[g]
    al=T.firm; L('T1 less the mean of deployment and hour',hours(al),(a,b)); L('T2 less the mean of deployment and hour',hours(T.clear&T.sure),t2); L('T1 less the mean of 28 days',slow(al,672),(a,b))
    for m in (.35,.4): L(f'T1, copies from {m} at any pace',z,(i[c<m],j[c<m]))
    L('copies alone',z,(i[~k],j[~k])); both=T.clear[a]&T.clear[b]; d=abs(T.sp[a]-T.sp[b]); q=lambda m:(a[m],b[m])
    for n,m in (('within 0.15 ms',both&(d<=.15)),('0.15 to 1 ms',both&(d>.15)&(d<1)),('1 ms or more',both&(d>=1)),('not clear in one or both',~both)): L('T1, spacing '+n,z,q(m))
    lv=np.array([np.median(r['a']) for r in T.row]); dl=abs(lv[a]-lv[b]); num=np.bincount(T.file[T.firm])[T.file[a]]
    for n,m in (('up to 3 dB',dl<=3),('3 to 7 dB',(dl>3)&(dl<=7)),('more than 7 dB',dl>7)): L('T1, levels apart '+n,z,q(m))
    for n,m in (('two',num==2),('three',num==3),('four or more',num>=4)): L(f'T1, {n} firm trains in the file',z,q(m))
    dr=abs(np.log(T.pace[a]/T.pace[b])); say('T1 pairs by ratio of the paces: within 3%',f'{(dr<.03).mean():.1%}','10%',f'{(dr<.1).mean():.1%}','double within 5%',f'{(abs(dr-np.log(2))<.05).mean():.1%}')
    L('T1 without paces within 3% of each other',z,q(dr>=.03)); L('T1, paces 0.45 to 1.0 s only',z,q((T.pace[a]>.45)&(T.pace[a]<1)&(T.pace[b]>.45)&(T.pace[b]<1)))
    dbl=np.array([r['double'] for r in T.row]); L('T1, both with under 10% missed clicks',z,q((dbl[a]<.1)&(dbl[b]<.1)))
    for lo,hi in ((.5,1.6),(1.6,3.1),(3.1,6.1),(6.1,12),(12,24),(24,72)):
        u=T.apart((lo,hi),T.clear); g=abs(T.sp[u[0]]-T.sp[u[1]])>=.15; L(f'R at {lo} to {hi} h',zc,(u[0][g],u[1][g]))
    L('R, spacings within 0.15 ms',zc,(lambda u:tuple(x[abs(T.sp[u[0]]-T.sp[u[1]])<.15] for x in u))(T.apart(P.NEAR,T.clear)))
    L('R, 1 ms or more apart',zc,near(T,T.sp,1.)); s2=~np.isnan(T.sp2); L('R, second spacing',np.where(s2,T.less(T.y,s2),np.nan),near(T,T.sp2))
    sp=np.where(s2&T.clear&(abs(T.sp-T.sp2)<=.15),T.sp,np.nan); L('R, both spacings agree',zc,near(T,sp))
    L('T2, limits 0.5 and 0.15',zs,T.third(a,b,.5)); L('T2, limits 1.0 and 0.10',zs,T.third(a,b,1.,.10))
    # T2 pairs: does Y add to X?
    yx={};
    for x,y in list(zip(a,b))+list(zip(b,a)):
        if T.clear[x] and T.clear[y] and abs(T.sp[x]-T.sp[y])>=.5: yx.setdefault(y,[]).append(x)
    if len(t2[0])<20: t2=T.third(a,b,.5)
    Q=[(y,x,e) for y,e in zip(*t2) for x in yx[y] if abs(T.sp[e]-T.sp[x])<=.15]; Q=np.array(Q)
    L('companion X itself with B (probably one whale)',zs,(Q[:,1],Q[:,2])); M=np.linalg.lstsq(np.column_stack([zs[Q[:,0]],zs[Q[:,1]]]),zs[Q[:,2]],rcond=None)[0]; say(f'slopes of the pace of B on Y {M[0]:+.2f} and on X {M[1]:+.2f} together')
    # the table of the first program, its own overlaps, without a copy rule
    R=list(csv.DictReader(gzip.open(P.H.parent/'pace-hours-canada/clear-trains.csv.gz','rt'))); rec=np.unique([r['recorder'] for r in R],return_inverse=True)[1]; y=np.log([float(r['pace']) for r in R]); y=y-(np.bincount(rec,y)/np.bincount(rec))[rec]; by={}
    for n,r in enumerate(R): by.setdefault(r['file'],[]).append(n)
    W=type('W',(),{})(); W.h=np.array([float(r['hour']) for r in R]); W.week=rec*1000+(W.h//168).astype(int); I=[(u,v) for g in by.values() for x,u in enumerate(g) for v in g[:x] if min(float(R[u]['end']),float(R[v]['end']))-max(float(R[u]['start']),float(R[v]['start']))>=10]; I=np.array(I); ds=np.array([abs(float(R[u]['spacing'])-float(R[v]['spacing'])) for u,v in I])
    for n,m in (('all',ds>=0),('1 ms or more apart',ds>=1)): show('first program: trains that overlap 10 s, copies not removed, '+n,P.like(W,y,(I[m,0],I[m,1])))
    day=np.unique(T.rec*10000+(T.h//24).astype(int),return_inverse=True)[1]; key=day*100000+np.round(T.pace*1e4); u,n=np.unique(key,return_counts=True); rep=np.isin(key,u[n>=5]); reg=np.array([r['jit']<.002 for r in T.row]); say('trains whose pace repeats five times in a day:',rep.sum(),'; step below 0.002:',reg.sum()); bad=rep|reg; L('T1 without them',z,q(~bad[a]&~bad[b]))
def more():
    """added after the score"""
    T,i,j,c,z,zc,zs=setup(); say('F with sure trains only'); forecast_rule(forecast(T,T.clear&T.sure,False))
    k=~T.copies(i,j,c); a,b=i[k],j[k]; lv=np.array([np.median(r['a']) for r in T.row]); dl=abs(lv[a]-lv[b]); num=np.bincount(T.file[T.firm],minlength=len(T.files))[T.file[a]]; dr=abs(np.log(T.pace[a]/T.pace[b]))
    say('T1 less the control, our own part not taken off')
    for n,m in (('all',dl>=0),('levels up to 3 dB apart',dl<=3),('levels more than 3 dB apart',dl>3),('levels more than 7 dB apart',dl>7),('two firm trains in the file',num==2),('three or more',num>2),('paces not within 3%',dr>=.03)):
        show('   '+n,P.like(T,z,(a[m],b[m]),T.otherday(np.r_[a[m],b[m]],T.firm)))
    show('firm trains 0.5 to 3.1 h apart, any spacing',P.like(T,z,T.apart(P.NEAR,T.firm)))
    sp=np.where(T.clear&~T.sure,T.sp,np.nan); zu=np.where(~np.isnan(sp),T.less(T.y,~np.isnan(sp)),np.nan); show('R with the trains that are not sure',P.like(T,zu,near(T,sp))); show('    that less 24 to 72 h apart',P.like(T,zu,near(T,sp),near(T,sp,lags=P.DAYS)))
if __name__=='__main__': {'score':score,'after':after,'more':more}[sys.argv[1]]()
