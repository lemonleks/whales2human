"""T-5049. Compare the two new clocks directly, including the 11 additions."""
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from transport import panels, lineage, transfer, TAGS


def main(root):
    catalog=run_path(str(root/'tools/coda_pairs.py'))
    views={}
    for name,mode,data,links,rows,hist,sets in panels(root,controls=False):
        m=sets[1][0]
        views[name]=(m,lineage(m,hist))
        print(name,'A links by parent B line',[(i,hist[j][0]) for i,j in links if i in (2164,2165)])
        if name in ('sum','s01'):
            inputs=[r for r in catalog['read'](data) if r['tag'] in TAGS]
            tags=[[r for r in inputs if r['tag']==t] for t in TAGS]
            clock=catalog['clock'](*tags)
            for a,b in links:
                if a not in (2164,2165):
                    continue
                x,y=[next(r for r in inputs if r['line']==k) for k in (a,b)]
                shift=clock(x['clicks'][0])
                many,_,left,right=catalog['shared'](x,y,shift)
                elapsed=[(j,k) for (u,j,v,k),_,_ in m if u==a and v==b]
                print('line',a,'catalogue support',many,'elapsed kept',len(elapsed),
                      'outside 200 ms',sum(abs(y['clicks'][k]-x['clicks'][j]-shift)>.2 for j,k in elapsed),
                      'outside winning index sets',sum(j not in left or k not in right for j,k in elapsed))
    for src,dst in [('clicks','sum'),('clicks','s01'),('sum','s01')]:
        old,a=views[src]
        new,b=views[dst]
        print(src,dst,'changed',sum(new[b.index(h)][1:]!=m[1:] for h,m in zip(a,old,strict=True)))
        for w in (0,F(1,100),1):
            mapping,conflicts=transfer(old,new,w)
            assert not conflicts and all(a[i]==b[j] for i,j in mapping.items())
            if w==1:
                assert len(mapping)==len(old)
            print('ms',w,'matches',len(mapping),'conflicts',conflicts)


if __name__=='__main__':
    main(Path(sys.argv[1]))
