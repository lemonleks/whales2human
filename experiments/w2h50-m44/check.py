"""Read-only checks for M44. No project modules are loaded."""
import csv
import runpy
from collections import Counter
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

BASE = Path(__file__).resolve().parent
r = SimpleNamespace(**runpy.run_path(str(BASE / "run.py")))


def require(ok, label):
    if not ok:
        raise AssertionError(label)


def near(a,b):
    require(abs(a-b)<1e-10,"arithmetic mismatch")


def recount(data,omit):
    """Sweep onsets and calculate endpoints in integer quarter-seconds."""
    stream = sorted((d for tag in data if tag != omit for d in data[tag]),
                    key=lambda d:d.start)
    seen = {tag:[] for tag in data}
    gates = Counter()
    found = {}
    for b in stream:
        t = b.start
        hist = seen[b.tag][:]
        seen[b.tag].append(b)
        if not r.utc("2007-03-27T21:50:00Z") <= t < r.utc("2007-03-30T00:00:00Z"):
            continue
        gates["indexed"] += 1
        choices = [h[-1] for tag,h in seen.items() if h and tag != b.tag
                   and t-h[-1].start >= 300 and h[-1].end > t]
        if not choices:
            gates["no_A"] += 1
            continue
        a = sorted(choices,key=lambda d:(-d.start,d.tag))[0]
        old = seen[a.tag][:-1]
        if not hist or not old or hist[-1].end >= t or old[-1].end >= a.start:
            gates["no_gap"] += 1
            continue
        left,right = old[-1].end,hist[-1].end
        if all(max(left+s,right)<min(a.start+s,t) for s in (-120,120)):
            gap = "overlap"
        elif a.start+120 <= right or t <= left-120:
            gap = "disjoint"
        else:
            gates["ambiguous"] += 1
            continue
        pairs = [(d,p) for d,p in zip(hist[1:],hist) if t-d.start<=43200
                 and p.end<d.start and d.end<t][-8:]
        if len(pairs)<3:
            gates["no_B_history"] += 1
            continue
        def cost(pair):
            d,p = pair
            return abs(d.start-p.end-t+right)+abs(hist[-1].length-p.length)
        best = sorted(reversed(pairs),key=cost)[:3]
        own = t + sorted(d.length for d,p in best)[1]
        past = [d for d in old if a.start-d.start<=43200 and d.end<a.start][-5:]
        lengths = sorted(d.length for d in past if d.length+a.start>t)
        n = len(lengths)
        if n<2:
            gates["no_A_history"] += 1
            continue
        peer4 = 2*(own+a.start)+lengths[(n-1)//2]+lengths[n//2]
        gates["scored"] += 1
        found[b.key] = (a.key,gap,4*own,peer4,4*b.end)
    return gates,found


def check_data():
    s,j = r.replay()
    data = r.read()
    sets = []
    gains = []
    for side,(prefix,omit) in enumerate([("before",None),("after",4405963)]):
        gates,ref = recount(data,omit)
        require(gates==Counter({k.removeprefix(prefix+"_"):v for k,v in s.items()
                                if k.startswith(prefix+"_")}),"gates")
        actual = {k:(d.a.key,d.gap,d.own*4,d.peer*4,d.b.end*4)
                  for k,pair in j.items() if (d:=pair[side])}
        require(actual==ref,"roster or prediction")
        sets.append(ref)
        gains.append({k:Fraction(abs(o-t)-abs(p-t),240)
                      for k,(_,g,o,p,t) in ref.items() if g=="overlap"})
    x,y = sets
    require(j.keys()==x.keys()|y.keys(),"outer join")
    common = x.keys()&y.keys()
    switches = {k for k in common if x[k][0]!=y[k][0]}
    moves = {k for k in common if x[k][1]!=y[k][1]}
    for name,keys in zip(("matched","switch","category","both","either"),
                         (common,switches,moves,switches & moves,switches | moves)):
        require(s[name]==len(keys),name)
    for left in ("missing","overlap","disjoint"):
        for right in ("missing","overlap","disjoint"):
            keys = {k for k in j if x.get(k,(None,"missing"))[1]==left
                    and y.get(k,(None,"missing"))[1]==right}
            label = left+"_to_"+right
            require(s.get(label,0)==len(keys),"transition")
            require(s.get(label+"_switch",0)==len(keys & switches),"switch")
            require(s.get(label+"_forecast",0)==sum(x[k][3]!=y[k][3] for k in keys & common),"forecast")
    a,b = gains
    c = a.keys() & b.keys()
    lost,new = a.keys()-c,b.keys()-c
    require((len(a),len(b))==(26,11) and c,"acceptance counts")
    for label,side,keys in [
        ("original",0,a),("reduced",1,b),("common0",0,c),("common1",1,c),
        ("removed",0,lost),("added",1,new),
        ("removed_receiver",0,[k for k in lost if k.startswith("4405963:")]),
        ("removed_companion",0,[k for k in lost if x[k][0].startswith("4405963:")])]:
        require(s[label+"_n"]==len(keys),"group size")
        if keys:
            vals = [gains[side][k] for k in keys]
            near(s[label+"_gain"],sum(vals)/len(keys))
            require(s[label+"_worse"]==sum(v<0 for v in vals),"loss count")
            for pos,suffix in [(2,"_own"),(3,"_peer")]:
                near(s[label+suffix],sum(abs(sets[side][k][pos]-sets[side][k][4])
                                          for k in keys)/(240*len(keys)))
    # Reweight the lost and incoming sums relative to each common mean.
    removal = (len(lost)*sum(a[k] for k in c)/len(c)-sum(a[k] for k in lost))/len(a)
    change = sum(b[k]-a[k] for k in c)/len(c)
    addition = (sum(b[k] for k in new)-len(new)*sum(b[k] for k in c)/len(c))/len(b)
    delta = sum(b.values())/len(b)-sum(a.values())/len(a)
    require(removal+change+addition==delta,"exact identity")
    for name,value in zip(("removal","change","addition","delta","residual"),
                          (removal,change,addition,delta,0)):
        near(s[name],value)
    require(abs(sum(s[k] for k in ("removal","change","addition"))-delta)<=0.001,"tolerance")
    with (BASE/"summary.csv").open(newline="",encoding="ascii") as f:
        rows = list(csv.reader(f))
    require(rows==[["metric","value"]]+[[k,str(v)] for k,v in sorted(s.items())],"saved aggregates")


def synthetic():
    require([r.classify(0,500,u,1000) for u in (379,380,619,620)]==
            ["overlap","ambiguous","ambiguous","disjoint"],"clock boundary")
    d = r.Dive
    pool = [d(3,1,700,1100),d(1,1,701,1100),d(2,1,700,1100),d(4,1,650,1000)]
    require(r.choose(pool,1000)==pool[2] and r.choose(pool[-1:],1000) is None,"age, tie or end")
    def case(i,p,gain,g="overlap"):
        return r.Decision(d(8,i,0,600),d(p,1,-400,300),g,900,900-60*gain)
    before = [case(1,1,-2),case(2,1,1),case(3,1,0,"disjoint")]
    after = [case(1,2,0,"disjoint"),case(2,2,3),case(3,2,5)]
    s,_ = r.audit(before,after)
    require((s["removal"],s["change"],s["addition"],s["both"])==(1.5,2,1,2),"planted transitions")
    null,_ = r.audit(before,list(reversed(before)))
    require(all(null[k]==0 for k in ("removal","change","addition","delta","either")),"null")
    for invalid in ([],before+before):
        try:
            r.audit(before,invalid)
        except ValueError:
            continue
        raise AssertionError("unresolved join accepted")


if __name__=="__main__":
    synthetic()
    check_data()
    print("W2H_OK_M44")
