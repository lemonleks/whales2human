"""Secondary check of the fixed C fit in the previously excluded interval."""
from decimal import Decimal as D
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import (PINS, MAIN, boats, tags, seconds, scale, optimize, greedy,
                   np, hashlib, anchored)


def interval(external, nominal):
    origin = nominal["A"][MAIN] + seconds(MAIN) - 10800 - seconds("101400")
    with external.open() as f:
        raw = sorted(D(line.split()[1])-origin for line in f if '"sw15_090c"' in line)
    keep = []
    for x in raw:
        if -20 <= x <= 30 and (not keep or round(x*1000)-round(keep[-1]*1000) >= 40):
            keep.append(x)
    return keep


def score(x, y, d=97170, tol=10):
    return len(greedy(x,y-d,tol))


def run(book, table, external):
    for path, pin in zip((book,table,external),PINS):
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError("different input "+path.name)
    files = boats(book)
    t, nom, held = tags(table,external)
    raw = interval(external,nom)
    x = np.array([round(v*1000) for v in raw], dtype=int)
    if len(x)<2:
        print("too few C marks")
        return
    y = scale(files[MAIN],-200)
    fit = optimize(files[MAIN],t["C"])
    assert fit[:5] == (79,-200,97170,97167,97175)
    matched = greedy(x,y-97170,10)
    v = len(matched)
    print("n, span ms, hits",len(x),int(x[-1]-x[0]),v)
    for i in range(-20,30,10):
        select = [k for k,u in enumerate(raw) if i<=u<i+10 or u==30 and i==20]
        print("bin",i,len(select),sum(k in matched for k in select))
    for idx in (12,14):
        select = [k for k,u in enumerate(raw) if abs(u-held["A"][idx])<=1]
        print("near check",idx+1,len(select),sum(k in matched for k in select))
    print("counts 97167-97175",[score(x,y,d) for d in range(97167,97176)])
    print("counts 3/10/30",[score(x,y,tol=tol) for tol in (3,10,30)])
    shifted,rev = [],[]
    xr = x[-1]+x[0]-x[::-1]
    for d in range(97170 % 1000,int(y[-1])+1,1000):
        if y[0] <= d-20000 and y[-1] >= d+30000:
            if d!=97170:
                shifted.append(score(x,y,d))
            rev.append(score(xr,y,d))
    print("shift n,max",len(shifted),max(shifted),"reverse n,max",len(rev),max(rev))
    control = max(shifted+rev)
    for f, b in files.items():
        neg = []
        for sign in (1,-1):
            if f==MAIN and sign==1:
                continue
            _,r,d,*_ = optimize(b,t["C"]*sign)
            hits = score(np.sort(x*sign),scale(b,r),d)
            neg.append(hits)
            control=max(control,hits)
        print("carry",f,*neg)
    print("best control, gap lead",control,len(x)>=20 and x[-1]-x[0]>=10000
          and 5*v>=3*len(x) and 5*(v-control)>=len(x))
    for tag in "AB":
        start=97170+round(1000*(nom[tag][MAIN]-nom["A"][MAIN]))
        for idx in (12,14):
            residual=abs(y-start-round(1000*held[tag][idx]))
            print(tag,idx+1,"nearest ms",residual.min(),"counts 10/100/1000",
                  *(int(sum(residual<=tol)) for tol in (10,100,1000)))
        scaled = [a*D("0.9998") for a in files[MAIN]]
        print(tag,"local forced",*anchored(held[tag],scaled,center=start*10000))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
