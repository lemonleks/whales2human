"""Read-only verification of the M26 exports. Run after run.py."""
import csv
import re
import runpy
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
api = runpy.run_path(str(HERE / "run.py"))


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def tests():
    for args in [(3,2,0,0),(3,2,3,2),(4,1,2,2),(4,4,2,1),(4,2,1,-1),(4,2,1,0.5)]:
        try:
            api["cells"](*args)
        except ValueError:
            continue
        raise AssertionError(args)
    require(api["cells"](2,1,1,1) == (1,0,0,1), "boundary")
    # No association within either stratum, opposite exposure mixes.
    synthetic = {"low":(0,3,0,1),"high":(1,0,3,0)}
    full, left, right = api["calculate"](synthetic)["contrasts.csv"][1]
    require(full[6] < 0 and full[7] == 0 and full[6] == full[10], "negative control")
    for r in (left,right):
        require(r[6:11] == (0,)*5 and r[-2:] == ("zero","zero"), "null omission")
    require(api["change"](F(1,10**18),-1) == "reversal", "rounding")
    require(api["change"](-1,0) == "from_zero", "zero reference")


def verify():
    source = ROOT / "inputs/public/experiments/recheck-ascent-before-companion-pursuit/README.md"
    records = re.findall(r"^\| (\d{4}-\d\d-\d\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|",
                         source.read_text(encoding="utf8"), re.M)
    data = {}
    for key,n,y,x,a in records:
        n,y,x,a = map(int,(n,y,x,a))
        data[key] = (x,n-x,a,y-a)
    require(len(records) == len(data) == 6, "dates")
    require(tuple(map(sum,zip(*data.values()))) == (23,461,10,220), "known margins")
    actual = api["read_rows"]()
    for k,(a,b,c,d) in actual.items():
        require((a+b,c+d,a,c) == data[k] and min(a,b,c,d)>=0,k)
    outputs = api["calculate"](actual)
    expected = {"tables.csv":[], "weights.csv":[], "contrasts.csv":[]}
    for k,(x,z,a,c) in data.items():
        expected["tables.csv"].append((k,a,x-a,c,z-c))
    for omit in ["none",*data]:
        keys = [k for k in data if k != omit]
        X,Z,A,C = map(sum,zip(*(data[k] for k in keys)))
        p = {k:F(data[k][2],data[k][0]) for k in keys}
        q = {k:F(data[k][3],data[k][1]) for k in keys}
        u = F(1,len(keys))
        D = 100*(F(A,X)-F(C,Z))
        M = 100*u*(sum(p.values())-sum(q.values()))
        dx = 100*(F(A,X)-u*sum(p.values()))
        dy = 100*(u*sum(q.values())-F(C,Z))
        if omit == "none":
            refs = D,M
        signs = ["zero" if not v else "from_zero" if not ref else
                 "same" if (v>0)==(ref>0) else "reversal" for v,ref in zip((D,M),refs)]
        expected["contrasts.csv"].append((omit,X+Z,A,X,C,Z,D,M,dx,dy,D-M,*signs))
        for k in keys:
            x,z,a,c = data[k]
            diff = 100*(p[k]-q[k])
            pooled = 100*(F(a,X)-F(c,Z))
            expected["weights.csv"].append((omit,k,F(x,X),F(z,Z),u,p[k],q[k],diff,
                pooled,u*diff,100*(F(a,X)-u*p[k]),100*(u*q[k]-F(c,Z)),pooled-u*diff))
        parts = [r for r in outputs["weights.csv"][1] if r[0]==omit]
        for i,total in zip((2,3,4,8,9,10,11,12),(1,1,1,D,M,dx,dy,D-M)):
            require(sum(r[i] for r in parts)==total,(omit,i))
    for name, rows in expected.items():
        header, computed = outputs[name]
        require(computed == rows,name)
        with (ROOT/"results"/name).open(encoding="utf8",newline="") as file:
            reader = csv.reader(file)
            require(next(reader)==header.split(","),header)
            for record,row in zip(reader,rows,strict=True):
                for field,v in zip(record,row,strict=True):
                    if isinstance(v,F):
                        require(abs(F(field)-v)<=F(51,10**14),(name,field,v))
                    else:
                        require(field==str(v),(name,field,v))


if __name__ == "__main__":
    tests()
    verify()
    print("W2H_OK_M26")
