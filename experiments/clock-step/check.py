"""Small synthetic tests and a separate recount from recorded fits."""
import csv
from pathlib import Path
import random
import sys
from detector import detect, peaks

BASE = Path(__file__).parent


def smoke():
    rng = random.Random(5562)
    a = [i+rng.randrange(100) for i in range(5000,105000,140)]
    b = [t-1200 for t in a]
    assert detect([],[],1000,1000)["status"]=="insufficient"
    assert abs(detect(a,b,110000,110000)["lag_ms"]-1200)<=6
    assert detect(a,[x for x in b if not 40000<x<60000],110000,110000)["status"]=="constant"
    assert detect(a,[x+round(t*80/110000) for t,x in zip(a,b)],110000,110080)["status"]=="drift"
    assert detect(a,[rng.randrange(110000) for _ in b],110000,110000)["status"]=="insufficient"
    for j in (-400,400):
        shifted = [x+j*(t>=55000) for t,x in zip(a,b)]
        r = detect(a,shifted,110000,110000+j)
        assert r["status"]=="step" and abs(r["step_ms"]-j)<=12 and abs(r["time_a_ms"]-55000)<5000
        slow = [x+round(j*min(1,max(0,(t-45000)/20000))) for t,x in zip(a,b)]
        assert detect(a,slow,110000,110000+j)["status"]=="ambiguous"
    print("Synthetic checks passed")


def recount(root):
    # Share peak extraction only. Reconstruct edits in A coordinates.
    refs = {}
    for pair,i,j,lag in [("A15/B19",15,19,-1190),("A16/B21",16,21,18277)]:
        a,na = peaks(root/f"sw140a_Coda_{i}.flac")
        b,nb = peaks(root/f"sw140b_Coda_{j}.flac")
        refs[pair] = a[1::2].tolist(),na,b.tolist(),nb,lag
    for name in ("grid","transition"):
        count = margins = 0
        with (BASE/f"results/{name}.csv").open() as f:
            for r in csv.DictReader(f):
                if r["kind"]!="step" and not r["kind"].startswith("transition_"):
                    continue
                count += 1
                test,na,b,nb,lag = refs[r["pair"]]
                start,end = max(0,lag),min(na,nb+lag)
                mid = start+(end-start)*int(r["pct"])//100
                ms = int(r["edit_ms"])
                width = int(r["kind"].split("_")[1])*1000 if "_" in r["kind"] else 0
                if width:
                    edited = [t+round(ms*max(0,min(1,0.5+(t+lag-mid)/width))) for t in b]
                else:
                    assert int(r["true_a_ms"])==mid
                    edited = [t+ms if t+lag>=mid else t for t in b]
                valid = {t+d for t in edited for d in range(-6,7)}
                left,right,cut = (int(r["trial_"+key+"_ms"]) for key in ("left","right","cut"))
                hits = sum(t-(left if t<cut else right) in valid for t in test)
                assert hits==int(r["step_hits"])
                intercept,change = int(r["line_start_ms"]),int(r["line_change_ms"])
                line = sum(t-intercept-round(t*change/na) in valid for t in test)
                assert line==int(r["line_hits"])
                assert hits-max(line,int(r["constant_hits"]))==int(r["step_gain"])
                if r.get("ramp_margin"):
                    margins += 1
                    center,w = int(r["ramp_center_ms"]),int(r["ramp_duration_ms"])
                    smooth = sum(t-left+round((left-right)*(min(w,max(0,t-center+w//2))/w))
                                 in valid for t in test)
                    assert hits-smooth==int(r["ramp_margin"])
                    assert (hits-smooth>=4)==(r["status"]=="step")
        assert count==(64 if name=="grid" else 160)
        print(name,count,"edits, line and step counts agree,",margins,"transition margins checked")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    smoke()
    if len(sys.argv)>1:
        recount(Path(sys.argv[1]))
