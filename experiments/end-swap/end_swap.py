"""Compare turning aligned with the true and donor endings, on the T-429 roster."""
import argparse
import ast
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import file_digest,sha256
from itertools import combinations,product
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import sys

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import roster

TICKS = np.arange(15,76)
K = TICKS/10
STOPS = {"091a":D("6432"),"078c":D("16346")}
ROSTER = "e959f52b593563e549fa7ab1237ea26aa5fe482d067be80f3a985e7a8231366c"
TRIM = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
TOOL = "7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139"


def verify(path,want):
    with path.open("rb") as file:
        if file_digest(file,"sha256").hexdigest()!=want:
            raise ValueError("Hash mismatch on "+str(path))


def membership(data,ref,keys):
    if keys:
        verify(keys,ROSTER)
        return {int(row):name for name,row in
                (s.split() for s in keys.read_text().splitlines())}
    raw = roster.old_roster(data,ref)
    text = "".join(f"{k} {i}\n" for k,i in sorted(raw))
    assert sha256(text.encode()).hexdigest()==ROSTER
    return {i:k for k,i in raw}


def pinned_inputs(data,ref):
    pins = ref/"heard-call.sha256"
    verify(pins,roster.SOURCES[pins.name])
    files = {}
    for line in pins.read_text().splitlines():
        digest,name = line.split()
        verify(data/name,digest)
        if name.startswith("S06/"):
            files[Path(name).name[:9]]=data/name
    deployments = ref/"behaviour-labels/deployments.csv"
    verify(deployments,TRIM)
    with deployments.open() as f:
        cuts={x["tag"]:x for x in csv.DictReader(f)}
    pyfile = as_published(ref.parent/"tools/s06.py",TOOL)
    verify(pyfile,TOOL)
    rules = {}
    for node in ast.parse(pyfile.read_text()).body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name):
            if (key:=node.targets[0].id) in {"FAULTS","END"}:
                rules[key]=ast.literal_eval(node.value)
    return files,cuts,rules


@dataclass(frozen=True)
class Event:
    tag: str
    date: str
    group: str
    s: D
    line: int
    subset: str
    bout: tuple
    n: int
    d: float
    p: float
    p2: float
    clear: bool


def linked(files,rows):
    names = {}
    for tag in files:
        key = "sw"+tag[5:]
        names[tag]=Counter(r["Name"] for r in rows.values()
                           if r["Tag"]==key and r["Focal"]=="1.0").most_common(1)[0][0]
    groups = {tag[:8]:tag[:8] for tag in files}
    while True:
        before = groups.copy()
        for v in sorted(set(names.values())):
            tied={groups[t[:8]] for t,w in names.items() if w==v}
            groups={t:min(tied) if g in tied else g for t,g in groups.items()}
        if before==groups:
            break
    assert len(set(groups.values()))==7
    return groups


def extract(data,ref,keys):
    files,cuts,rules = pinned_inputs(data,ref)
    group_of = membership(data,ref,keys)
    with (data/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=dict(enumerate(csv.DictReader(f),2))
    linked_days = linked(files,rows)
    excluded = Counter()
    targets = {}
    for tag,file in sorted(files.items()):
        local = "sw"+tag[5:]
        mat = loadmat(file,variable_names=["A","M","fs"])
        fs = D(str(mat["fs"].item()))
        assert fs==10 or (fs==D("12.5") and local=="sw134a")
        on = D(cuts[tag]["on_whale_s"])
        off = min(D(cuts[tag]["off_whale_s"]),D(rules["END"].get(tag,10**6)),
                  D(len(mat["M"]))/fs)
        stop = STOPS.get(tag[5:],D(-100))
        faults = [(D(str(a))-1,D(str(b))+1) for a,b in rules["FAULTS"].get(tag,[])]
        own = [D(x["TsTo"]) for x in rows.values()
               if x["Tag"]==local and x["Focal"]=="1.0"]
        for i,subset in group_of.items():
            r=rows[i]
            if r["Tag"]!=local:
                continue
            s,n = D(r["TsTo"]),int(r["nClicks"])
            assert r["Focal"]=="0.0"
            if not 3<=n<=41:
                excluded["count"]+=1
                continue
            intervals = [D(r[f"ICI{j}"] or "NaN") for j in range(1,n)]
            if not all(x.is_finite() and x>0 for x in intervals):
                excluded["invalid gap"]+=1
                continue
            d=sum(intervals)
            if d>3:
                excluded["duration"]+=1
                continue
            if s-10<on or s+10>=off:
                excluded["attachment"]+=1
                continue
            if any(s+10>=a and s-10<=b for a,b in faults):
                excluded["fault"]+=1
                continue
            if abs(s-stop)<=10:
                excluded["jump"]+=1
                continue


            # All lags, both directions, all join shifts require ticks -90...90.
            offsets = (int(10*s)+np.arange(-90,91))*float(fs/10)
            low = offsets.astype(int)
            high = np.ceil(offsets).astype(int)
            part = (offsets-low)[:,None]
            vals = np.array([mat[ch][low]*(1-part)+mat[ch][high]*part for ch in ("M","A")])
            if not (np.isfinite(vals).all() and (np.linalg.norm(vals,axis=-1)>0).all()):
                excluded["invalid sensor"]+=1
                continue
            p=min(3,(n-1)*intervals[0])
            q=min(3,(n-1)*sum(intervals[:-1])/(n-2))
            evt=Event(local,tag[:8],linked_days[tag[:8]],s,i,subset,
                      (r["REC"],r["Bout"]),n,float(d),float(p),float(q),
                      all(abs(v-s)>8 for v in own))
            targets[evt]=vals
    assert len(targets)+sum(excluded.values())==599
    print("Screen",dict(sorted(excluded.items())),"eligible",len(targets))
    ordered=sorted(targets,key=lambda x:(x.tag,x.s,x.line))
    pairs=[(a,b) for a,b in combinations(ordered,2) if
           a.tag==b.tag and a.n==b.n and b.s-a.s>=10]
    used={x for pair in pairs for x in pair}
    calls=[x for x in ordered if x in used]
    idx={x:i for i,x in enumerate(calls)}
    links=[(idx[a],idx[b]) for a,b in pairs]
    return calls,links,np.stack([targets[x] for x in calls])


def response(traces,channel=0,shift=0):
    """N events x 2 (post,pre) x 61 centers. Symmetric magnetic angle."""
    mid = 90 + shift + np.array([1,-1])[:,None]*TICKS
    a,b = traces[:,channel,mid-5],traces[:,channel,mid+5]
    dot=np.sum(a*b,axis=-1)
    cross=np.linalg.norm(np.cross(a,b),axis=-1)
    return np.log1p(np.degrees(np.arctan2(cross,dot)))


def window(start,end):
    return np.maximum(0,np.minimum(K+.5,np.asarray(end)[...,None])-
                        np.maximum(K-.5,np.asarray(start)[...,None]))


def pulse(d,width=2):
    t=np.asarray(d)+3
    return window(t-width/2,t+width/2)


class Design:
    """Sum projected swap contrasts by date, before accessing outcomes."""
    def __init__(self,calls,links,order=2):
        self.calls=calls
        self.days=sorted({x.date for x in calls})
        self.day=np.array([self.days.index(x.date) for x in calls])
        self.d=np.array([x.d for x in calls])
        self.tags=sorted({x.tag for x in calls})
        self.index=[np.where([x.tag==tag for x in calls])[0] for tag in self.tags]
        self.ndays=len(self.days)
        self.npairs=len(links)
        self.used=len({i for ij in links for i in ij})
        self.w=np.zeros((len(calls),len(K)))
        self.count=np.zeros(self.ndays,int)
        self.energy=np.zeros(self.ndays)
        self.raw_energy=np.zeros(self.ndays)
        self.days_group={x.date:x.group for x in calls}
        if not links:
            return
        i,j=np.array(links).T
        self.count=np.bincount(self.day[i],minlength=self.ndays)
        hh=pulse(self.d)
        u=hh[i]-hh[j]
        w=u


        if order:
            def broadcast(y):
                return np.broadcast_to(y,u.shape)
            cov=[broadcast(np.ones_like(K)),broadcast(K),broadcast(pulse(0))]
            if order>=2:
                pp=pulse([x.p for x in calls])
                cov.extend((pp[i],pp[j]))
            if order>=3:
                qq=pulse([x.p2 for x in calls])
                cov.extend((qq[i],qq[j]))
            a,sv,_=np.linalg.svd(np.stack(cov,axis=-1),full_matrices=False)
            keep=sv>sv[:,:1]*1e-10
            coef=np.einsum("ptk,pt->pk",a,u)*keep
            w=u-np.einsum("ptk,pk->pt",a,coef)
            w[np.linalg.norm(w,axis=1)<1e-9]=0
        weight=1./self.count[self.day[i]]
        np.add.at(self.w,i,w*weight[:,None])
        np.add.at(self.w,j,-w*weight[:,None])
        for source,dest in ((w,self.energy),(u,self.raw_energy)):
            np.add.at(dest,self.day[i],(source**2).sum(1)*weight)
        assert abs((self.w*hh).sum()-self.total)<1e-8

    @property
    def total(self):
        return self.energy.sum()

    def event_scores(self,Y):
        return -np.einsum("nt,...nct->...nc",self.w,Y)

    def coefficients(self,Y):
        if not self.total:
            return np.full(Y.shape[:-3]+(2,),np.nan)
        return self.event_scores(Y).sum(axis=-2)/self.total

    def status(self,Y,bout):
        """Vectorized over any number of synthetic runs."""
        by_event=self.event_scores(Y)
        contrib=by_event[...,0]-by_event[...,1]
        by_day=contrib@np.eye(self.ndays)[self.day]
        groups=sorted({self.days_group[d] for k,d in enumerate(self.days)
                       if self.energy[k]>0})
        membership=np.asarray([[self.days_group[d]==g for g in groups]
                               for d in self.days])
        totals=by_day@membership
        signs=np.array(list(product([-1.,1.],repeat=len(groups))))
        primary=by_day.sum(axis=-1)
        tail=np.mean((totals@signs.T)>=primary[...,None]-1e-10,axis=-1)
        within=bout.coefficients(Y)
        positive_within=within[...,0]>within[...,1]
        after=by_event[...,0].sum(axis=-1)
        lodo=np.min(primary[...,None]-by_day,axis=-1)
        enough=(len(groups)>=5 and self.used>=100 and self.energy.max()<self.total)
        passed=(enough & (primary>0) & (tail<=.05) & (after>0) & (lodo>0) &
                positive_within & (bout.total>0))
        return passed,tail,by_day,totals,enough


def diagnostics(calls,links,Y,traces):
    primary=Design(calls,links)
    def subset(fun):
        return Design(calls,[(i,j) for i,j in links if fun(calls[i],calls[j])])
    bout=subset(lambda a,b:a.bout==b.bout)
    passed,tail,by_day,totals,enough=primary.status(Y,bout)
    print("Targets",len(calls),"pairs",len(links),"tags",len(primary.tags),
          "dates",primary.ndays,"linked groups",len(totals))
    print("Energy",f"{primary.total:.9f} / {primary.raw_energy.sum():.9f}",
          "retained",f"{primary.total/primary.raw_energy.sum():.8f}")
    print("Support",bool(enough),"full rule",bool(passed),"tail",f"{tail:.9f}")
    print("Score columns: targets pairs post pre post-pre")


    def describe(label,design,y=Y):
        a,b=design.coefficients(y)
        print(label,design.used,design.npairs,f"{a:.8f} {b:.8f} {a-b:.8f}")
    describe("primary",primary)
    describe("within",bout)
    describe("raw",Design(calls,links,0))
    describe("onset",Design(calls,links,1))
    describe("prefix",Design(calls,links,3))
    describe("acceleration",primary,response(traces,1))
    for label in ("fresh","rest"):
        describe(label,subset(lambda a,b:a.subset==label==b.subset))
    describe("clear",subset(lambda a,b:a.clear and b.clear))
    print("Date columns: targets pairs numerator energy coefficient leave-one-date-out")
    for i,day in enumerate(primary.days):
        val=by_day[i]
        num=(primary.day==i).sum()
        share=val/primary.energy[i] if primary.energy[i] else np.nan
        lod=(by_day.sum()-val)/(primary.total-primary.energy[i])
        print(day,num,primary.count[i],f"{val:.8f} {primary.energy[i]:.8f}",
              f"{share:.8f} {lod:.8f}")
    grid=[]
    for shift in range(-10,11):
        vals=primary.event_scores(response(traces,shift=shift))
        coeff=(vals[:,0]-vals[:,1])/primary.total
        grid.append([coeff[g].sum() for g in primary.index])
    grid=np.asarray(grid)
    print("Join shifts -1 to +1 s, step .1 s")
    print(" ".join(f"{v:.7f}" for v in grid.sum(1)))
    print("Worst individual tag shifts",f"{grid.min(0).sum():.7f}",
          f"to {grid.max(0).sum():.7f}")
    return primary,bout


def onset_oracle(primary,Y):
    points=np.array(list(product(np.arange(15,26)/10,np.arange(35,46)/10)))
    h=window(*points.T)
    possible=np.maximum(0,primary.w@h.T)
    bound=sum(possible[idx].sum(axis=0).max() for idx in primary.index)/primary.total
    a,b=primary.coefficients(Y)
    print("Onset bias ceiling at log(2)",f"{bound*np.log(2):.8f}",
          "amplitude to match positive primary",f"{max(0,a-b)/bound:.8f}")


def noiseless(primary):
    # Each event can have a different level, drift and response size.
    d=primary.d
    common=np.cos(K*19.)+.5*np.sin(K*11.)
    post=common+d[:,None]**2-.2*d[:,None]*K
    post-=d[:,None]*pulse(0)+np.cos(d[:,None])*pulse([x.p for x in primary.calls])
    y=np.stack((post,np.zeros_like(post)),axis=1)
    null=primary.coefficients(y)[0]
    assert abs(null)<1e-7
    y[:,0]-=pulse(d)
    unit=primary.coefficients(y)[0]
    assert abs(unit-1)<1e-7
    assert np.array_equal(pulse(d),window((d+3)-1,(d+3)+1))
    print("Noiseless nuisance and unit recovery",f"{null:.9f} {unit:.9f}")
    print("Onset latency equal to duration gives identical trace")


def simulations(primary,bout,Y):
    rng=np.random.default_rng(429)
    n=512
    profiles=np.empty((n,len(Y)),dtype=int)
    uniforms=np.empty((n,len(Y)))
    for r in range(n):
        for idx in primary.index:
            profiles[r,idx]=np.roll(idx,rng.integers(1,len(idx)))
        uniforms[r]=rng.random(len(Y))
    tests=[("no-change",0.,False)]
    for width,b,half in product((1,2,3),(.1,.3,.7,1.4),(False,True)):
        tests.append((f"end {width}s log {b} {'half' if half else 'all'}",
                      b*pulse(primary.d,width),half))
    amount=np.minimum(1,primary.d/1.5)
    for latency in (0.,.5):
        for rev in (False,True):
            size=1-amount if rev else amount
            tests.append((f"onset {3+latency} {'reverse' if rev else 'rising'}",
                          np.log(2)*size[:,None]*pulse(latency),False))
    counts=np.zeros(len(tests),int)
    for k in range(0,n,32):
        subset=slice(k,k+32)
        sample=Y[profiles[subset]]
        halfmask=uniforms[subset,:,None]<.5
        old=sample[:,:,0].copy()
        for t,(_,dose,half) in enumerate(tests):
            sample[:,:,0]=np.maximum(0,old-(dose*halfmask if half else dose))
            counts[t]+=np.count_nonzero(primary.status(sample,bout)[0])
    print("Planted controls, counts passing out of",n)
    for (name,_,_),count in zip(tests,counts):
        print(f"{name}: {count} {count/n:.5f}")
    print("All false-ending controls at most 10%",max(counts[0],*counts[-4:])<=.1*n)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("--ref",type=Path,default=HERE.parent)
    parser.add_argument("--keys",type=Path,help="Optional local verified T-429 target list")
    args=parser.parse_args()
    calls,links,traces=extract(args.data,args.ref,args.keys)
    y=response(traces)
    primary,bout=diagnostics(calls,links,y,traces)
    noiseless(primary)
    onset_oracle(primary,y)
    simulations(primary,bout,y)


if __name__=="__main__":
    main()
