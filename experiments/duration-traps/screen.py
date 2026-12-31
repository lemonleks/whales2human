"""Offline duration screen from WAV sizes. No audio needed for this step."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import table, verify, gaps, S01, D


def main(dialogues, table19, sizes):
    b=table(verify(dialogues,S01))
    a=table(verify(table19,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    verify(sizes,"8422dbcf25f7f9c1b9f3149c918ff5d741e763b55ac9d8e0aebfa97436784179")
    lengths=[int(s) for s in sizes.read_text().splitlines()]
    assert len(lengths)==1501
    targets=[("S19A",i,a[i]) for i in (2163,2164,2165,2166,2451,2452,2453)]
    targets += [("S01",i,b[i]) for i in (2486,2487)]
    for s,t in [(gaps(a[2166]),gaps(b[2200])),(gaps(a[2452])[:14],gaps(b[2486]))]:
        assert len(s)==len(t)==14
        print("maximum gap discrepancy in s",max(abs(x-y) for x,y in zip(s,t)))
    for name,line,r in targets:
        matches=[]
        for k,size in enumerate(lengths,1):
            formats=[(120000,2)] if 1204<=k<=1422 else [(44100,1),(44100,2),(48000,2),(96000,2)]
            for rate,ch in formats:
                if (size-44)%(ch*2):
                    continue
                frames=(size-44)//(2*ch)
                err=abs(frames-rate*(1+D(r["Duration"])))
                if err<=2:
                    matches.append((k,rate,ch,f"{err:.6f}"))
        print(name,line,matches)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
