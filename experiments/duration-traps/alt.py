"""Same duration, competing rows from S28V. Post hoc only."""
from pathlib import Path
import sys
import openpyxl
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import D, CAND, verify, rank_trace, cue, score, np


def read(path):
    verify(path,"0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8")
    book=openpyxl.load_workbook(path, read_only=True, data_only=True)
    data={}
    for i,row in enumerate(book["FULL"].values,1):
        if i==1 or row[12] is None:
            continue
        n=int(row[12])
        vals=row[14:14+n-1]
        if len(vals)==n-1 and n>=3 and all(isinstance(x,(int,float)) and x>0 for x in vals):
            data[i]=[D(str(v)) for v in vals]
    book.close()
    return data


def compare(a,g,data):
    q=cue(g)
    y=a[q]
    actual=score(y)
    rev=score(a[cue(g[::-1])])
    other=[]
    for j,b in data.items():
        if len(b)!=len(g) or min(b)<D(".03") or not D(".7") <= sum(b) <= D("2"):
            continue
        pos=cue(b,sum(g))
        if max(abs(pos-q))>48:
            other.append(score(a[pos]))
    print("alternatives",len(other))
    for c in range(a.shape[1]):
        m=sum(v[c]>=actual[c] for v in other)
        passed=np.all(y[:,c]>=.95) and actual[c]>rev[c] and 100*m<=len(other)
        print("ch",c+1,"hits",int(np.sum(y[:,c]>=.95)), "of",len(y),
              "mean,reverse",f"{actual[c]:.6f}",f"{rev[c]:.6f}",
              "at least as good",int(m),"pass",bool(passed),
              "rank units",*(np.rint(y[:,c]*80).astype(int)))


if __name__=="__main__":
    root,path=map(Path,sys.argv[1:])
    data=read(path)
    for n,lines in [(1495,[6255]),(246,[2263,9085])]:
        a=rank_trace(verify(root/f"{n}.wav",CAND[n][0]))
        for line in lines:
            print(n,"S28V",line)
            compare(a,data[line],data)
