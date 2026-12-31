"""Fixed transfer screen: unlinked WhAM block versus Vachon catalogue."""
from pathlib import Path
from collections import Counter
import sys
import openpyxl

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import D, verify, sf, rank_trace, np, cue, score


def rows(path):
    verify(path,"0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8")
    book=openpyxl.load_workbook(path,read_only=True,data_only=True)
    all_d,eligible,meta={},{},{}
    for i,r in enumerate(book["FULL"].values,1):
        if i==1 or not isinstance(r[13],(float,int)):
            continue
        all_d[i]=D(str(r[13]))
        if r[12] is None or not 5<=r[12]<=40:
            continue
        n=int(r[12])
        v=r[14:14+n-1]
        if len(v)!=n-1 or not all(isinstance(u,(float,int)) and u>=.030 for u in v):
            continue
        g=[D(str(u)) for u in v]
        if abs(sum(g)-all_d[i])<=D(".0002"):
            eligible[i]=g
            meta[i]=r[6],r[1]
    book.close()
    return all_d,eligible,meta


def passes(a,pos,rev,shift=0):
    x=a[pos+shift]
    return bool(np.all((score(x)>=.85) & (np.sum(x>=.95,axis=0)*5>=4*len(pos))
                       & (score(x)>score(a[rev+shift]))))


def compare(a,g,eligible):
    pos=cue(g)
    y=score(a[pos])
    n=0
    count=np.zeros_like(y)
    for k,v in eligible.items():
        if len(v)==len(g):
            p=cue(v,sum(g))
            if max(abs(p-pos))<=48:
                continue
            count+=score(a[p])>=y
            n+=1
    return n,count.astype(int)


def run(folder,manifest,path):
    verify(manifest,"0c5bd9bb07b0402c054b152421b8575d098ab1e9201f941da407397942e3a629")
    audio={}
    for line in manifest.read_text().splitlines():
        sha,f=line.split()
        audio[int(Path(f).stem)]=verify(folder/f,sha)
    assert sorted(audio)==list(range(1423,1502))
    all_d,eligible,meta=rows(path)
    print("catalogue durations, eligible",len(all_d),len(eligible))
    totals=Counter()
    counts=Counter()
    wins=[]
    for n in sorted(set(audio)-{1495}):
        info=sf.info(audio[n])
        candidates=[i for i,d in all_d.items() if abs(info.frames-(1+d)*info.samplerate)<=2]
        keep=[i for i in candidates if i in eligible]
        counts[(len(candidates),len(keep))]+=1
        totals.update({"files":1,"length files":int(bool(candidates)),"eligible files":int(bool(keep)),
                       "length rows":len(candidates),"eligible rows":len(keep)})
        if not keep:
            continue
        a=rank_trace(audio[n])
        accepted=[]
        for i in keep:
            g=eligible[i]
            pos,rev=cue(g),cue(g[::-1])
            controls=[passes(a,pos,rev,j) for j in (0,-1440,1440)]+[passes(a,rev,pos)]
            totals.update(dict(zip(["zero","early","late","reverse"],map(int,controls))))
            if controls[0] and not any(controls[1:]):
                k,count=compare(a,g,eligible)
                yes=bool(k>=100 and np.all(100*count<=k))
                print("passed timing",n,i,len(g)+1,k,count.tolist(),"passes donors",yes)
                if yes:
                    accepted.append(i)
        if len(accepted)==1:
            wins.append((n,accepted[0]))
        elif len(accepted)>1:
            totals["multiple"]+=1
    print("multiplicity (length,eligible), files",sorted(counts.items()))
    print(sorted(totals.items()))
    print("unique leads",wins)
    print("by year",Counter(meta[i][0] for n,i in wins))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
