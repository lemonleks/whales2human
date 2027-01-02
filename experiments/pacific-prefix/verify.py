"""SQL selection, row-level fractional donor weights and independent log scoring."""
import csv
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
import hashlib
from math import exp, log, prod
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import score


def clean(s):
    v = s.strip()
    return None if v.upper() in {"NA","NAN","#N/A",""} else v


def ingest(path):
    clock = Path(__file__).resolve().parents[1]/"pacific-clock/times.csv"
    for filename,h in [(path,score.SOURCE_HASH),(clock,score.CLOCK_HASH)]:
        assert hashlib.sha256(filename.read_bytes()).hexdigest() == h
    db = sqlite3.connect(":memory:")
    db.executescript("""
    create table raw(i integer primary key,d text,y int,g text,a text,c text,
                     ref text,n int,k text);
    create table timing(i integer primary key,ref text,stamp text,res int,gaps text,note text);
    """)
    names = "date year grpvar loc clan_name coda_number nclicks coda_type".split()
    with path.open(encoding="utf-8-sig",newline="") as src:
        db.executemany("insert into raw values(?,?,?,?,?,?,?,?,?)",
            ((i,*(clean(r[j]) for j in names)) for i,r in enumerate(csv.DictReader(src),1)))
    with clock.open(encoding="utf-8-sig",newline="") as src:
        db.executemany("insert into timing values(?,?,?,?,?,?)",csv.reader(list(src)[1:]))
    assert db.execute("select count(*) from raw join timing using(i,ref)").fetchone()[0]==16219
    db.executescript("""
    create view base as select * from raw where d=date(d,'+0 days')
        and y=cast(substr(d,1,4) as int) and g is not null;
    create view broken as select d from base group by d,g,ref having count(*)>1
        union select d from raw join timing using(i) where res<>1 or note<>''
        or gaps<>'same' or date(stamp)<>d;
    create view observations as select i,d,y,a,g,n,k,unixepoch(stamp) as t
        from base join timing using(i)
        where d not in (select d from broken where d is not null)
        and a is not null and n between 3 and 10 and k is not null
        and y not in (2013,2014) and d not between '1992-06-01' and '1993-04-30';
    create table test as
        select d,y,a,g,max(case when r=10 then t end) as cut
        from (select *,row_number() over (partition by d order by t) r,
                         row_number() over (partition by d order by t desc) b from observations)
        group by d having count(distinct g)=1 and count(distinct a)=1
        and max(case when b=10 then t end)>cut+300;
    """)
    assert not db.execute("select g from base group by g having count(distinct y)>1").fetchall()
    return db


def reference(db, area, yr, *, mass_only=False):
    # Exclude held area aliases and year before looking up donor clan labels.
    query = """
    with others as (
        select * from base where y<>? and d not in
        (select d from base where g in (select g from base where a=?))
    ), eligible as (
        select d,g from others group by d,g having count(distinct a)=1
        and count(a)=count(*) and count(distinct c)=1 and count(c)=count(*)
        and min(c) in ('FP','PALI','PO','REG','RI','SH','SI')
        and count(distinct ref)=count(*) and sum(n between 3 and 10 and k is not null)>=10
    ), calls as (
        select d,a,y,g,c,n,k from others join eligible using(d,g)
            where k is not null and n between 3 and 10
    ), sizes as (
        select d,g,count(*) as calls_in_panel from calls group by d,g
    ), panels as (
        select c,a,y,d,count(distinct g) as panels_on_day from calls group by c,a,y,d
    ), camp as (
        select c,a,y,count(distinct d) as days_in_campaign from calls group by c,a,y
    )
    select c,n,k,d,a,y,calls_in_panel*panels_on_day*days_in_campaign
       from calls join sizes using(d,g) join panels using(c,a,y,d) join camp using(c,a,y)
    """
    daymass, weights = defaultdict(Counter),defaultdict(Counter)
    span, places = defaultdict(set),defaultdict(set)
    for c,n,k,d,a,y,z in db.execute(query,(yr,area)):
        assert a!=area and y!=yr
        daymass[c][d] += F(1,z)
        weights[n,k][c] += F(1,z)
        span[n,k,c].add(d)
        places[n,k,c].add((a,y))
    mass={k:sum(h.values()) for k,h in weights.items()}
    if mass_only:
        return dict(mass)
    active=set()
    for (n,k),h in weights.items():
        top=max(h,key=h.get)
        if (h[top]/mass[n,k]>=F(4,5) and len(span[n,k,top])>4 and len(places[n,k,top])>1):
            active.add((n,k))
    controls,diverse=set(),set()
    for n in range(3,11):
        choices=[k for k in active if k[0]==n]
        if len(choices)>1:
            diverse.update(choices)
            for k in choices:
                def distance(j):
                    q=mass[k]/mass[j]
                    return max(q,1/q),j
                other=[j for j in mass if j[0]==n and j not in active and distance(j)[0]<=2]
                controls.update(sorted(other,key=distance)[:2])
    keys=set(weights)|{(n,"") for n in range(3,11)}
    prob={}
    for c in daymass:
        raw={k:weights[k][c]*len(keys)+1 for k in keys}
        tot=sum(raw.values())
        prob[c]={k:float(v/tot) for k,v in raw.items()}
    return keys, active, diverse, controls, daymass, prob


def timing(s):
    d=date.fromisoformat(s)
    a=date(d.year,1,1)
    return (d-a)/(date(d.year+1,1,1)-a)


def distribution(ref, prefix, day, restricted, hide, only=None):
    keys,marks,_,controls,counts,prob=ref
    banned = marks.union(prefix)
    if restricted:
        banned.update(controls)
    out=Counter()
    for c,dist in prob.items():
        # Direct product, pooled columns and mixture normalization at the end.
        loc=0
        for d,w in counts[c].items():
            gap=abs(timing(d)-timing(day))
            r=exp(-abs(int(day[:4])-int(d[:4]))*.125-4*min(gap,1-gap))
            loc+=float(w)*r
        loc=.05+loc/float(sum(counts[c].values()))
        freq=Counter()
        for (n,k),v in dist.items():
            freq[n,None if (n,k) in hide else k]+=v
        def see(k):
            return (k[0],None) if k in hide else k if k in keys else (k[0],"")
        weight=loc*prod(freq[see(k)] if only is None or i==only else dist.get(k,dist[k[0],""])
                        for i,k in enumerate(prefix))**(1/len(prefix))
        for k in keys-banned:
            out[k]+=dist[k]*weight
    z=sum(out.values())
    return {k:v/z for k,v in out.items()}


def same(a,b):
    assert set(a)==set(b)
    assert max(abs(a[k]-b[k]) for k in a)<1e-10


def audit(source):
    db=ingest(source)
    res=score.run(source)
    check=score.summary(res)
    cells=list(db.execute("select d,a,y,cut from test order by d"))
    assert len(cells)==len(res)==51 and set(res)=={x[0] for x in cells}
    refs={}
    outputs=[[],[]]
    count=[0,0]
    for d,area,y,cut in cells:
        if y not in refs:
            refs[y]=reference(db,area,y)
        ref=refs[y]
        keys,marks,diverse,controls,dates,probs=ref
        loc,yr,first,late,num,nm,nc,scored,mixes,model=res[d]
        assert (loc,yr)==(area,str(y)) and set(model[0])==keys
        assert model[1:5]==(marks,diverse,controls,dates)
        for c in probs:
            same(model[5][c],probs[c])
        rows=list(db.execute("select i-1,n,k,t from observations where d=?",(d,)))
        early={i:(n,k) for i,n,k,s in rows if s<=cut}
        later={i:(n,k) for i,n,k,s in rows if s>cut+300}
        seq=list(early.values())
        assert set(early)==set(first) and len(later)==late
        assert num==len(set(seq)&diverse)
        assert [nm,nc]==[sum(k in mask for k in seq) for mask in (marks,controls)]
        for j in range(2):
            masks=[set(),marks,controls][:2+j]
            pred=[distribution(ref,seq,d,j,hidden) for hidden in masks]
            for u,v in zip(pred,mixes[j],strict=True):
                same(u,v)
            actual={i:(k if k in keys else (k[0],"")) for i,k in later.items()
                    if k not in seq and k not in marks and not (j and k in controls)}
            assert set(actual)==set(scored[j])
            for i,k in actual.items():
                assert all(abs(q[k]-v)<1e-10 for q,v in zip(pred,scored[j][i],strict=True))
            if actual:
                count[j]+=len(actual)
                freq=Counter(actual.values())
                ll=[-sum(n*log(q[k]) for k,n in freq.items())/len(actual) for q in pred]
                outputs[j].append((area,y,ll))
    for j,cases in enumerate(outputs):
        campaigns=Counter((a,y) for a,y,_ in cases)
        regions=Counter(a for a,y in campaigns)
        loss=[sum(ll[i]/campaigns[a,y]/regions[a]/len(regions) for a,y,ll in cases)
              for i in range(2+j)]
        gain=loss[1]-loss[2 if j else 0]
        assert all(abs(x-y)<1e-10 for x,y in zip(loss+[gain],check[j][0],strict=True))
        print(["primary","specificity"][j],len(cases),"dates",count[j],"marks",
              "gain",f"{gain:.12f}")
    print("Matched dates, donor weights by date, sets, predictions and losses to 1e-10.")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Pass S02 v2 with assertions enabled")
    audit(Path(sys.argv[1]))
