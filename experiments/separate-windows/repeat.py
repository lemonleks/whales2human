"""Independent rerun of T-5318 from CSV tables. No parent code imports."""
from collections import Counter, defaultdict
import csv
import datetime
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
from itertools import combinations
from math import comb, fsum
from pathlib import Path
import random
import re
import statistics

ROOT = Path('.')
GROUP = ROOT/'experiments/group-turns'
FULL = [m for m in range(-2880,3241,180) if abs(m)>=900]


def hashes():
    checked=0
    for key in ['dual-echo-dive','echo-opportunities']:
        plan=(ROOT/'experiments'/key/'plan.md').read_text(encoding='utf8')
        for h,p in re.findall(r'(?m)^([0-9a-f]{64})  (\S+\.csv)$',plan):
            path=(ROOT if key=='dual-echo-dive' else GROUP/'known')/p
            assert hashlib.sha256(path.read_bytes()).hexdigest()==h
            checked+=1
    assert checked==9,checked
    print('file hashes',checked)


def table(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def dates(rows):
    # Connected groups are runs of overlapping day spans in date order.
    groups=[]
    last=None
    for k in sorted(rows,key=lambda v:rows[v]['time']):
        t=rows[k]['time']
        left=(t-4080)//86400
        right=(t+4320)//86400
        if last is None or left>last:
            groups.append([])
        groups[-1].append(k)
        last=right
    return sorted([sorted(g) for g in groups])


def keep(depth,y,w):
    # y in tenths of a millisecond, w in tenths of ms/s.
    if w<3:return False
    h=depth-10
    a,b=y-30*w,y+30*w
    if a<=30 or b-a<=60 or (b+30)*1450>=20000*h:return False
    with localcontext() as ctx:
        ctx.prec=50
        margin=2*h*((Decimal(b-30)/Decimal(a+30)).ln())-Decimal(120*1450)/1448
        assert abs(margin)>Decimal('1e-32')
        return margin>0


def load():
    depths={r['deployment']:int(r['depth_m']) for r in table(ROOT/'experiments/gulf-fast-start/deployments.csv')}
    depths['dep01_s6']=685
    labels={r['deployment']:r['instrument'] for r in table(ROOT/'experiments/deep-gulf/positions.csv')}
    rows={}
    for p in ['new','known']:
        for r in table(GROUP/p/'encounters.csv'):
            k=p,int(r['encounter'])
            d=r['deployment']
            assert k not in rows and not r['holes'].strip()
            t=F(r['clock'])
            stop=datetime.date(1970,1,1)+datetime.timedelta(days=(t+4320)//86400)
            assert 's9' not in d or stop<datetime.date(2020,4,2)
            rows[k]={'time':t,'fits':[],'tags':(d,labels[d],d.split('_')[1]),'depth':depths[d]}
        slots=Counter((int(r['encounter']),int(r['moment']),r['whole']) for r in table(GROUP/p/'moments.csv'))
        assert slots==Counter((k[1],m,'1') for k in rows if k[0]==p for m in FULL+[0])
        for r in table(GROUP/p/'pieces.csv'):
            rec=rows[p,int(r['encounter'])]
            t=int(r['at'])
            y,w=Decimal(r['ms'])*10,Decimal(r['way'])*10
            assert int(y)==y and int(w)==w and -4050<=t<=4290
            rec['fits'].append((t,int(y),int(w),keep(rec['depth'],int(y),int(w))))
    drop={v for g in dates(rows) if any(x[0]=='new' for x in g) for v in g if v[0]=='known'}
    print('exclusions',sorted(k[1] for k in drop))
    return {k:r for k,r in rows.items() if k not in drop}


def history(fits,m):
    ids=[j for j,(t,*_) in enumerate(fits) if 0<=m-t-30<900]
    a=sum(1 if fits[j][2]>=3 else -1 if fits[j][2]<=-3 else 0 for j in ids)
    b=sum(m-fits[j][0]<390 for j in ids)
    return set(ids),(F(a,len(ids)+3),F(b))


def graph(fits,m):
    all_={j for j,(t,*_) in enumerate(fits) if m+360<t<=m+1080}
    used={j for j in all_ if fits[j][-1]}
    v=sorted(fits[j][:3] for j in used)
    conflicts=[0]*len(v)
    for i,j in combinations(range(len(v)),2):
        t,a,u=v[i]
        T,b,w=v[j]
        start=max(T-30,m+360)
        stop=min(t+30,m+1080)
        if stop-start<30:continue
        test=lambda x:a+u*(x-t)-b-w*(x-T)
        if min(test(start),test(stop))>280 or max(test(start),test(stop))< -280:
            conflicts[j]|=1<<i
    return all_,used,conflicts


def edge_probability(conflicts,k):
    if k<2 or not any(conflicts):return F(0)
    # Frontier DP. The retained bitset only includes selected vertices
    # with at least one possible subsequent incompatible neighbour.
    n=len(conflicts)
    state={(0,0):1}
    future=[0]*(n+1)
    for i in range(n-1,-1,-1):future[i]=future[i+1]|conflicts[i]
    for j,bad in enumerate(conflicts):
        nxt=defaultdict(int)
        for (active,num),cnt in state.items():
            if num+n-j-1>=k:
                nxt[active & future[j+1],num]+=cnt
            if num<k and not bad&active:
                nxt[(active | (1<<j)) & future[j+1],num+1]+=cnt
        state=nxt
    return 1-F(state.get((0,k),0),comb(n,k))


def tests():
    for n in range(6):
        graph=list(combinations(range(n),2))
        for mask in range(1<<len(graph)):
            bad=[0]*n
            for j,(x,y) in enumerate(graph):
                if mask & (1<<j):bad[y]|=1<<x
            for k in range(n+1):
                p=sum(any(bad[v] & (1<<u) for u,v in combinations(ids,2))
                      for ids in combinations(range(n),k))
                assert F(p,comb(n,k))==edge_probability(bad,k)


def ci(groups,votes):
    # The same deterministic Python random sequence as the designated replay.
    rng=random.Random(43864404)
    totals=[float(sum(votes[k] for k in g)) for g in groups]
    n=len(groups)
    draws=[]
    for _ in range(20000):
        ids=[rng.randint(0,n-1) for _ in range(n)]
        draws.append(100*fsum(totals[i] for i in ids)/sum(len(groups[i]) for i in ids))
    quant=statistics.quantiles(draws,n=40,method='inclusive')
    return quant[0],quant[-1]


def panel_rows(ref, panel):
    header = 'panel design '+panel+' 2160'
    lines = ref.splitlines()
    assert lines.count(header)==1
    lines = lines[lines.index(header)+1:]
    lines = lines[:next((i for i,line in enumerate(lines)
                        if line.startswith('panel design ')),len(lines))]
    start = lines.index('ID group earlier later Qdifferences and mean in points')+1
    stop = next(i for i,line in enumerate(lines) if i>=start and line.startswith('D lower upper '))
    rows = lines[start:stop]
    keyed = {int(row.split()[0]):row for row in rows}
    assert len(keyed)==len(rows)
    return keyed


def run(rows):
    split={p:{k:r for k,r in rows.items() if k[0]==p}for p in ['new','known']}
    H={(k,m):history(r['fits'],m)for k,r in rows.items()for m in FULL+[0]}
    G={(k,m):graph(r['fits'],m) for k,r in rows.items()for m in FULL+[0]}
    designs={'old':FULL,'distance':[m for m in FULL if abs(m)>=2160]}
    for shift in [2160,2340,2520,2700]:
        design=[-shift-180,-shift,shift,shift+180]
        designs[shift]=design
        # Inclusive intervals for entire minutes. Weakly stronger than the
        # half-open design because the shores are separated by positive gaps.
        windows=design+[0]
        nearest=min(abs((rows[k]['time']+m)-(rows[j]['time']+v+1200))
                    for k in rows for j in rows if rows[k]['tags'][0]==rows[j]['tags'][0]
                    for m in windows for v in windows)
        # m-v in [330,2070] permits overlap, centred at 1200 with radius 870.
        assert nearest>870
        print('grid seconds',shift,'minimum clearance s',float(nearest-870))
    ref=(Path(__file__).with_name('results.txt')).read_text(encoding='utf8')
    for p,data in split.items():
        saved = panel_rows(ref,p)
        assert set(saved)=={k[1] for k in data}
        groups=dates(data)
        times=[datetime.datetime.fromtimestamp(r['time'].numerator/r['time'].denominator,datetime.timezone.utc) for r in data.values()]
        print('panel',p,len(data),len(groups),min(times).date(),max(times).date())
        for scenario,offsets in designs.items():
            scale=[statistics.pvariance(H[k,m][1][j] for k in split['new'] for m in offsets) for j in (0,1)]
            supported=0
            ties=0
            votes={}
            reuse=Counter()
            last=0
            earlier,later=[],[]
            lower,upper,flip,alter=[],[],[],0
            for k in data:
                dist={m:sum((a-b)**2/c for a,b,c in zip(H[k,m][1],H[k,0][1],scale) if c)
                      for m in offsets}
                ranked=sorted(offsets,key=lambda m:(dist[m],m))
                if isinstance(scenario,int):
                    chosen=[min((m for m in offsets if m*sign>0),key=lambda m:(dist[m],m))
                            for sign in (-1,1)]
                    ties+=sum(sum(dist[a]==dist[v] and a*v>0 for a in offsets)>1 for v in chosen)
                else:
                    chosen=ranked[:3]
                values=[]
                for m in chosen:
                    left,right=G[k,0][-1],G[k,m][-1]
                    n=min(len(left),len(right))
                    supported+=n>=2
                    delta=edge_probability(left,n)-edge_probability(right,n)
                    values.append(delta)
                    if scenario==2160:
                        alternative=[o for o in offsets if o*m>0 and dist[o]==dist[m] and o!=m]
                        extra=delta
                        if alternative:
                            assert len(alternative)==1
                            next_right=G[k,alternative[0]][-1]
                            nn=min(len(left),len(next_right))
                            extra=edge_probability(left,nn)-edge_probability(next_right,nn)
                        flip.append(extra)
                        lower.append(min(delta,extra))
                        upper.append(max(delta,extra))
                        alter+=extra!=delta
                    (earlier if m<0 else later).append(delta)
                    if m==3240:last+=1
                    if scenario=='old':
                        for reading,outcome,side in [(m,0,'control'),(0,m,'ref')]:
                            history_ids=H[k,reading][0]
                            same=history_ids&G[k,outcome][0]
                            kept=history_ids&G[k,outcome][1]
                            for threshold in (0,1260):
                                if abs(m)<threshold:continue
                                prefix=side,threshold
                                reuse[prefix,'slots']+=1
                                reuse[prefix,'intersect']+=390<reading-outcome<2010
                                reuse[prefix,'same']+=bool(same)
                                reuse[prefix,'retained']+=bool(kept)
                                reuse[prefix,'rows']+=len(same)
                                reuse[prefix,'retained_rows']+=len(kept)
                                reuse[prefix,'retained_with_support']+=bool(kept) and n>=2
                                reuse[prefix,'retained_nonzero']+=bool(kept) and delta!=0
                votes[k]=statistics.mean(values)
                if scenario==2160:
                    group=min(g for g in groups if k in g)[0][1]
                    expected=' '.join(map(str,[k[1],group,*chosen]))+' '+' '.join(f'{100*float(v):+.8f}' for v in values+[votes[k]])
                    assert saved[k[1]]==expected,expected
            stat=lambda v:round(100*float(statistics.mean(v)),8)
            print(' ',scenario,'support, D, left, right, 3240 count, ties',supported,stat(votes.values()),stat(earlier),stat(later),last,ties)
            if scenario=='old':
                columns=['slots','intersect','same','retained','rows','retained_rows','retained_with_support','retained_nonzero']
                print('    ',columns)
                for prefix in [('control',0),('ref',0),('control',1260),('ref',1260)]:
                    print('    ',prefix,*[reuse[prefix,c]for c in columns])
            if scenario==2160:
                print('    opposite tie, any tie low/high, changed',stat(flip),stat(lower),stat(upper),alter)
                print('    CI',*[round(v,8) for v in ci(groups,votes)])
                for j in range(-1,3):
                    label={k:next(i for i,g in enumerate(groups) if k in g) if j==-1 else data[k]['tags'][j] for k in data}
                    omit=[stat([v for k,v in votes.items() if label[k]!=x]) for x in set(label.values())]
                    print('    omission',j,len(omit),min(omit),max(omit))


if __name__=='__main__':
    hashes()
    tests()
    run(load())
