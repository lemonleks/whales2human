"""Transfer the peak comparison to the linked 2005 mono clips. Inputs stay local."""
from collections import defaultdict, Counter
from pathlib import Path
import csv
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import verify,table,D,gaps,sf
from tail import rows
from peaks import positions,errors


def roster(dominica,mapping,book):
    manifest=Path(__file__).with_name("mono_s07.tsv")
    verify(manifest,"1202f5abcaba7aab31ebc595a5c23b2cc6e977ea118aef255fde19fd9c9f5668")
    with manifest.open() as f:
        files={int(r["id"]):(int(r["bytes"]),r["sha256"]) for r in csv.DictReader(f,delimiter="\t")}
    assert sorted(files)==list(range(1,363))
    refs=table(verify(dominica,"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"))
    links=table(verify(mapping,"32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55"))
    cross={int(r["clip"]):int(r["line"]) for r in links.values()}
    held=refs[cross[246]]["Date"]
    dur,eligible,meta=rows(book)
    other=defaultdict(list)
    for i,g in eligible.items():
        year=meta[i][0]
        if year is not None and str(year)!="2005":
            other[len(g)].append(i)
    rank=Counter()
    chosen=[]
    log=Counter()
    for k,(size,pin) in files.items():
        r=refs[cross[k]]
        d=r["Date"]
        if d==held or not d.endswith("2005"):
            log["date"]+=1
            continue
        if not 5<=int(r["nClicks"])<=10:
            log["n"]+=1
            continue
        g=gaps(r)
        length=D(r["Duration"])
        if min(g)<D(".030") or abs(sum(g)-length)>D(".0002"):
            log["gaps"]+=1
            continue
        frames=(size-44)//2
        if abs((length+1)*44100-frames)>2:
            log["duration"]+=1
            continue
        rivals=[i for i in other[len(g)] if abs((dur[i]+1)*44100-frames)<=2]
        if not rivals:
            log["no competitor"]+=1
            continue
        rank[d]+=1
        chosen.append((rank[d],k,d,pin,g,rivals))
    print("losses",sorted(log.items()),"eligible",len(chosen),"dates",len(rank))
    chosen=sorted(chosen)[:150]
    print("selected",len(chosen),"dates",len({r[2] for r in chosen}),
          "rivals",sum(len(r[-1]) for r in chosen))
    return chosen,eligible


def evaluate(chosen,eligible,root):
    counts=Counter()
    days=defaultdict(list)
    for z,k,date,pin,g,rivals in chosen:
        wav=verify(root/f"{k}.wav",pin)
        assert sf.info(wav).channels==1 and sf.info(wav).samplerate==44100
        channel=positions(wav)[0]
        votes=[]
        for delay in [0,1440]:
            # Shift every candidate centre by 30 ms on the same filtered trace.
            view=channel[delay:]
            good=True
            for w in [4,8,12]:
                ref=errors(view,g,w)
                for i in rivals:
                    v=errors(view,eligible[i],w)
                    counts[delay,w,"win" if ref<v else "tie" if ref==v else "loss"]+=1
                    if ref>=v:
                        good=False
                        if delay==0:
                            print("miss",k,i,w,ref,v)
            votes.append(int(good))
        days[date].append(votes)
    for delay in [0,1440]:
        for w in [4,8,12]:
            print(delay//48,w,"win tie loss",*(counts[delay,w,v] for v in ("win","tie","loss")))
    scores=[]
    for date,cases in sorted(days.items()):
        original,shifted=zip(*cases)
        scores.append((mean(original),mean(shifted)))
        print(date,len(cases),sum(original),sum(shifted))
    a,b=map(mean,zip(*scores))
    print("clips",*(sum(v[k] for lst in days.values() for v in lst) for k in (0,1)))
    omit=[mean(u for j,(u,_) in enumerate(scores) if j!=i) for i in range(len(scores))]
    print("date means, gain, deletion range",*(f"{t:.8f}" for t in (a,b,a-b,min(omit),max(omit))))
    print("decision","abstain" if len(chosen)<30 or len(days)<5 else
          ("pass" if a>=.90 and a-b>=.30 and min(omit)>.80 else "miss"))


if __name__=="__main__":
    data=roster(*map(Path,sys.argv[1:4]))
    if len(sys.argv)==4:
        print("clips"," ".join(str(row[1]) for row in data[0]))
    else:
        evaluate(*data,Path(sys.argv[4]))
