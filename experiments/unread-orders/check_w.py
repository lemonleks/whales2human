"""P5 W. Validate counters, paired limits, controls and reproducibility."""
import hashlib
import json
from itertools import product
from pathlib import Path
from math import isfinite

P=Path(__file__).resolve().parent
assert (P/"availability-w.md").is_file()
def read(name):
    return json.loads((P/name).read_bytes())


def check():
    x,y,a=[read(s+"_w.json") for s in ("availability","recount","diagnostics")]
    assert set(x)==set(y)==set(a)=={f"{mode}/{w}" for mode,w in
                                  product(("wide16","near16","equal16"),"RCN")}
    errors=[]
    count=0
    values={}
    for k,row in x.items():
        name,world=k.split("/")
        alt=y[k]
        stats=a[k]
        assert set(row)==set(alt)=={"branches","loss","rd","gains"}
        assert row["rd"]==alt["rd"] and row["branches"]==alt["branches"]
        assert len(row["rd"])==5 and len(row["branches"])==3
        assert all(type(v)==int for q in (row,alt) for v in q["rd"]+q["branches"])
        count+=8
        assert sum(row["branches"])==16*8192 and min(row["branches"])>0
        assert sum(stats["masks"].values())==sum(stats["scenarios"].values())==8192
        assert stats["scenarios"]["no_bag_lost"]*16==row["branches"][0]
        assert 0<stats["early_main"]<=stats["early"] and stats["empty_cells"]==0
        assert len(row["loss"])==len(alt["loss"])==5
        assert len(row["gains"])==len(alt["gains"])==3
        for field in ("loss",):
            errors.extend(abs(v-u) for v,u in zip(row[field],alt[field],strict=True))
        z,lo,hi,l,h=row["rd"]
        assert -32768<=l<=lo<=z<=hi<=h<=32768 and lo-l<=8 and h-hi<=8
        assert z==stats["starts_minus_plus"][1]-stats["starts_minus_plus"][0]
        causal=[(l-32768)/65536,(h+32768)/65536]
        assert causal[0]<=0<=causal[1]
        if world in "RC":
            assert x[name+"/R"]==x[name+"/C"] and a[name+"/R"]==a[name+"/C"]
            assert causal[0]<=0.22<=causal[1]
        gains=[]
        for i,(ours,theirs) in enumerate(zip(row["gains"],alt["gains"],strict=True)):
            assert len(ours)==len(theirs)==7
            errors.extend(abs(v-u) for v,u in zip(ours,theirs))
            p,se,m,s,t,r,cond=ours
            assert -1<=m<=p<=t<=1 and min(se,s,r)>=0
            full=[p-1.96*se,p+1.96*se]
            outer=[m-1.96*s,t+1.96*r]
            if i>=1:
                assert abs(cond*row["branches"][2]/131072-p)<1e-10
                if world=="N":
                    assert full[0]<=0 and outer[0]<=0
                elif name=="wide16":
                    assert full[0]>0
            gains.append(dict(full=full,outer=outer,identified=[m,t],conditional=cond,
                              robust=outer[0]>0))
        values[k]=dict(gains=gains,observed_limits=[l/32768,h/32768],causal=causal,
                       width_pp=(causal[1]-causal[0])*100)
    assert count==72 and len(errors)==234 and all(isfinite(x) and x<=1e-10 for x in errors)
    # Exact generator risks averaged over the 100 equiprobable late times.
    for g,e,m in product((-1,1),repeat=3):
        def risk(o):
            threshold=42+6*m+7*e+4*g-7+12*o
            early=6+2*o
            assert 0<early<threshold<100
            return sum(u<early or (u<threshold and t<=100)
                       for u in range(100) for t in range(11,111))
        assert risk(1)-risk(-1)==2200
    names=["availability-w.md","availability_w.py","recount_w.py","check_w.py",
           "availability_w.json","recount_w.json","diagnostics_w.json","channel-masks-w.txt"]
    ver=dict(integer_checks=count,float_checks=len(errors),max_error=max(errors),
             results=values,sha256={p:hashlib.sha256((P/p).read_bytes()).hexdigest() for p in names})
    dst=P/"verification_w.json"
    data=(json.dumps(ver,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    if not dst.exists():
        with dst.open("xb") as f:
            f.write(data)
    assert dst.read_bytes()==data
    print(count,len(errors),max(errors))
    for k,v in values.items():
        if not k.endswith("C"):
            print(k,v["width_pp"],v["gains"][2]["outer"])


if __name__=="__main__":
    check()
