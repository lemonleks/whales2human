"""Post hoc test of competing dates. Same clips, no clock or cue adjustment."""
from pathlib import Path
import math
import sys
from collections import Counter
from statistics import median

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import D, verify, table, gaps, cue
from tail import rows


def positions(path):
    x,fs=sf.read(path,always_2d=True)
    k=math.gcd(fs,48000)
    y=resample_poly(x,48000//k,fs//k,axis=0)
    filt=butter(3,[3000,18000],btype="bandpass",fs=48000,output="sos")
    power=sosfiltfilt(filt,y,axis=0)**2
    return np.stack([np.convolve(channel,np.ones(13),mode="same") for channel in power.T])


def errors(channel,steps,w):
    h=w*48
    return median([abs(int(channel[j-h:j+h+1].argmax())-h) for j in cue(steps)[1:-1]])


def compare(table19,repairs,manifest,folder,book):
    verify(table19,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    verify(repairs,"cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    verify(manifest,"1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383")
    src=table(table19)
    bad={int(r["line"]) for r in table(repairs).values()}
    wav={}
    for line in manifest.read_text().splitlines():
        pin,name=line.split()
        if name.startswith("S07/"):
            wav[int(Path(name).stem)]=verify(folder/Path(name).name,pin)
    all_d,eligible,meta=rows(book)
    import openpyxl
    wb=openpyxl.load_workbook(book,read_only=True,data_only=True)
    same={j for j,r in enumerate(wb['FULL'].values,1) if tuple(r[6:9])==(2015,3,2)}
    wb.close()
    first={}
    for i in range(2,220):
        first.setdefault(src[i]["REC"],i)
    order=sorted(range(2,220),key=lambda j:(first[src[j]["REC"]],int(src[j]["Whale"]),j))
    counts=Counter()
    tested=0
    for line,n in zip(order,sorted(set(wav)-{1390}),strict=True):
        g=gaps(src[line])
        if line in bad or len(g)<4 or min(g)<D(".03"):
            continue
        info=sf.info(wav[n])
        assert info.samplerate==120000 and abs(info.frames-(1+D(src[line]["Duration"]))*120000)<=2
        tested+=1
        other=[i for i,s in eligible.items() if i not in same and len(s)==len(g)
               and abs(info.frames-(1+all_d[i])*120000)<=2]
        if not other:
            continue
        counts["clips"]+=1
        power=positions(wav[n])
        for i in other:
            counts["candidates"]+=1
            votes=[]
            for w in [4,8,12]:
                for ch,channel in enumerate(power,1):
                    a,b=errors(channel,g,w),errors(channel,eligible[i],w)
                    vote="win" if a<b else ("tie" if a==b else "loss")
                    counts[w,ch,vote]+=1
                    if (n,i) in [(1259,8989),(1263,9908)]:
                        print(n,i,"ms",w,"ch",ch,"error samples",a,b,vote)
                    votes.append(vote)
            counts["robust"]+=int(set(votes)=={"win"})
    print("roster",tested,"clips with rivals",counts["clips"],"rivals",counts["candidates"])
    for w in (4,8,12):
        for ch in [1,2]:
            print("ms",w,"ch",ch,"win tie loss",*(counts[w,ch,s] for s in ["win","tie","loss"]))
    print("robust",counts["robust"])


if __name__=="__main__":
    compare(*map(Path,sys.argv[1:]))
