"""T-5321. Exact worksheet membership from pooled times. Prints aggregates only."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
import hashlib,sys,math
import xlrd

def load(root,ref,remote):
    pins={}
    required = {
        'inputs':'a5ac70a7d170560b7b7ffa17e479515363461c64238eccfc7d166a0eb38af30d',
        'paired-opening':'db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a',
        'sensor-shape':'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
    }
    for m in (['paired-opening'] if remote else ['sensor-shape','inputs']):
        file = ref/(m+'.sha256')
        assert hashlib.sha256(file.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==required[m]
        for s in file.read_text().splitlines():
            if not s.endswith('.xls'):continue
            h,k=s.split()
            name=Path(k).name
            if not remote and not name.startswith(('sw140','sw143')):continue
            if remote and 'CETI' not in name:continue
            assert pins.setdefault(name,h)==h
    assert len(pins)==(33 if remote else 30),len(pins)
    for name,h in sorted(pins.items()):
        path=root/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==h
        out=[]
        skipped=0
        with xlrd.open_workbook(str(path)) as w:
            s=w.sheet_by_index(0)
            for i in range(int(not remote),s.nrows):
                x=s.row_values(i)
                raw=tuple(v for v in x[0 if remote else 4:] if v!='')
                if not raw or (not remote and (len(raw)!=x[0] or '' in x[4:4+len(raw)])) or not all(type(t) in (int,float) and math.isfinite(t) and t>=0 for t in raw) or not all(u<v for u,v in zip(raw,raw[1:])):
                    skipped+=1
                    continue
                out.append(raw)
        assert out
        yield name,out,skipped

def segments(rows):
    return sorted((v,i) for i,g in enumerate(rows) for v in g)

def solve(rows):
    times=segments(rows)
    positions=defaultdict(list)
    for k,(t,i) in enumerate(times):positions[i].append(k)
    events=Counter()
    mixed=bad=0
    for i,g in enumerate(rows):
        left,right=positions[i][0],positions[i][-1]
        if (right-left+1!=len(g) or (left and times[left-1][0]==g[0])
                or (right+1<len(times) and times[right+1][0]==g[-1])):
            mixed+=1
            continue
        low=max((b-a for a,b in zip(g,g[1:])),default=0)
        outside=[]
        if left:outside.append(g[0]-times[left-1][0])
        if right+1<len(times):outside.append(times[right+1][0]-g[-1])
        if outside and min(outside)<=low:
            bad+=1
            continue
        events[low]+=1
        if outside:events[min(outside)]-=1
    assert mixed+bad<=len(rows)
    return events,mixed,bad

def brute(rows):
    # Exact group membership from cuts at all possible adjacent spacings.
    t=segments(rows)
    n=len(t)
    gaps=[b[0]-a[0] for a,b in zip(t,t[1:])]
    out=Counter()
    last=0
    for v in sorted(set([0]+gaps)):
        cuts=[i+1 for i,d in enumerate(gaps) if d>v]+[n]
        start=0
        value=0
        for k in cuts:
            j=t[start][1]
            if k-start==len(rows[j]) and all(x[1]==j for x in t[start:k]):
                value+=1
            start=k
        out[v]=value-last
        last=value
    return out

def top(curve):
    maximum=number=val=0
    for t,v in sorted(curve.items()):
        number+=v
        assert number>=0
        if number>maximum:
            maximum=number;val=t
    return maximum,val

def count(curve,threshold):
    return sum(change for t,change in curve.items() if t<=threshold)

def checks():
    cases=[[[0]],[[0,5],[1,2]],[[0,2],[4,6]],[[1,4,5],[0,3],[6]],[[0,1],[1,2]],[[1],[1]],[[1,4],[3,8]],[[1],[2,3,5]]]
    import random
    rng=random.Random(38171)
    for k in range(300):
        cases.append([sorted(rng.sample(range(30),rng.randint(1,6))) for _ in range(rng.randrange(1,8))])
    for z in cases:assert solve(z)[0]==brute(z)
    print('synthetic curves',len(cases))

def run(data,unit):
    allstats={}
    for name,arr,skip in data:
        rows=[tuple(round(F(v)*unit) if unit==10**6 else F(v)*unit for v in r) for r in arr]
        e,m,b=solve(rows)
        assert brute(rows)==e
        allstats[name]=(e,m,b,len(rows),skip)
    print('microsecond rounding',unit==10**6)
    def panel(label,select,choice=None):
        active=[v for k,v in allstats.items() if select(k,v[-1])]
        combined=Counter()
        for e,*_ in active:combined.update(e)
        best,cut=top(combined)
        oracle=sum(top(r[0])[0] for r in active)
        mixed,bad,total,drop=[sum(x[i] for x in active) for i in range(1,5)]
        assert best<=oracle<=total-mixed-bad
        if choice is None:choice=cut
        fixed=[count(combined,g) for g in (unit*F(1,4),unit*F(3,5),choice)]
        print(label,len(active),total,drop,mixed,bad,total-mixed-bad,oracle,best,
              f'{float(cut/unit):.9f}',*fixed,'lost >=20%',5*best<=4*total,flush=True)
        return cut
    print('split files valid dropped mixed no_gap possible file_max shared_max arg_s at250 at600 trained')
    cut=panel("May20",lambda k,s:k.startswith("sw140"))
    panel("May23",lambda k,s:k.startswith("sw143"),cut)
    panel("remote",lambda k,s:k.startswith("CETI"),cut)
    for prefix in ('sw140a','sw140b'):
        panel(prefix,lambda k,s:k.startswith(prefix),cut)
    panel('without8',lambda k,s:k.startswith("sw143") and not k.endswith('_8.xls'),cut)
    return cut


def filtered(data, policy):
    # T-1058 in file and sheet order, with sensitivity to treatment of ties.
    keep=defaultdict(list)
    out=[]
    same=other=0
    for name,groups,skipped in data:
        selected=[]
        for r in groups:
            d=[round(y-x,6) for x,y in zip(r,r[1:])]
            twin=None
            for previous,gaps,raw in keep[len(r)]:
                if policy=='exact':
                    equal=tuple(r)==tuple(raw) and name==previous
                else:
                    equal=all(abs(a-b)<.002 for a,b in zip(gaps,d))
                    if policy=='within':equal=equal and name==previous
                if equal:
                    twin=previous
                    break
            if twin is None:
                keep[len(r)].append((name,d,r))
                selected.append(r)
            else:
                same+=twin==name
                other+=twin!=name
        if selected:
            out.append((name,selected,skipped))
    print('policy, same-file and cross-file removals',policy,same,other)
    if policy=='T1058':
        assert (same,other)==(83,2)
    return out


def union_check(data):
    # Different question: one time can stand for marks listed on multiple rows.
    total=0
    changes=Counter()
    for _,groups,_ in data:
        rows=Counter(tuple(map(F,t)) for t in groups)
        total+=len(groups)
        x=sorted({v for r in rows for v in r})
        delta=[b-a for a,b in zip(x,x[1:])]
        assert min(delta)>F(1,2000)
        previous=0
        for gap in sorted({0,*delta}):
            cuts=[0]+[i+1 for i,d in enumerate(delta) if d>gap]+[len(x)]
            n=sum(rows[tuple(x[i:j])] for i,j in zip(cuts,cuts[1:]))
            changes[gap]+=n-previous
            previous=n
    print('union of times, rows and ceiling',total,top(changes)[0])


def remote_check(data,cut):
    e=Counter()
    total=0
    for name,rows,_ in data:
        t=[[F(v) for v in r] for r in rows]
        score,_,_=solve(t)
        assert score==brute(t)
        e.update(score)
        total+=len(t)
    print('remote sensitivity, rows, ceiling, fixed choice',total,top(e)[0],count(e,cut))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions on')
    checks()
    may,remote,ref=map(Path,sys.argv[1:])
    local=list(load(may,ref,False))
    other=list(load(remote,ref,True))
    if any(skip for _,_,skip in local+other):
        raise ValueError('Changed input, check malformed rows')
    data=local+filtered(other,'T1058')
    cut=run(data,1)
    run(data,10**6)
    union_check(data[len(local):])
    print('diagnostic before repeat filtering')
    remote_check(other,cut)
    for policy in ('within','exact'):
        remote_check(filtered(other,policy),cut)
