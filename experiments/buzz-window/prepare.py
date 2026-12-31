"""Write local sufficient inputs to stdout. Do not redistribute the intermediate file."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import PAIR,M,load
from forecast import direction


def emit(tags,out,groups=PAIR,codes=False):
    n=0
    for pair,names in groups.items():
        for donor,receiver in [(a,b) for a in names for b in names if a!=b]:
            A=tags[donor]
            B=tags[receiver]
            eligible=direction(pair,A,B,rc_end='none')[0]
            intervals=[]
            for lo,hi in B.rc:
                if hi<=lo:continue
                if intervals and intervals[-1][1]>=lo:
                    intervals[-1][1]=max(intervals[-1][1],hi)
                else:
                    intervals.append([lo,hi])
            for r in eligible:
                if not B.usable(r.i):
                    continue
                t=B.start(r.i)
                gaps=sorted(t-x for x in A.buzz if 30_000<t-x<390_000)
                starts=sorted(set(t-x for x,y in B.rc if 90_000<t-x<330_000))
                spans=[(max(t-hi,90_000),min(t-lo,330_000)) for lo,hi in intervals
                        if t-lo>90_000 and t-hi<330_000]
                assert len(r.features)==20
                slot = list(groups).index(pair)
                # A local index, unique within group by receiver and row, permits deduplication.
                code = names.index(receiver)*10000 + r.i
                if groups is PAIR and r.key in (44022,44140):
                    code = r.key
                print(slot, *([code] if codes else []), B.marks[r.i], round(r.lag*1000),
                      int(r.e>=6 and A.base[r.e-6]),int(A.base[r.e]),
                      *r.features,len(gaps),*gaps,len(starts),*starts,len(spans),
                      *(v for xy in spans for v in xy),file=out)
                n+=1
    if groups is PAIR:assert n==964


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('file',type=Path)
    ap.add_argument('--codes',action='store_true')
    ap.add_argument('--earlier',action='store_true')
    args=ap.parse_args()
    if args.earlier:
        from transport import early, EARLY
        emit(early(args.file,args.root)[0],sys.stdout,EARLY,True)
    else:
        emit(load(args.file,args.root),sys.stdout,codes=args.codes)
