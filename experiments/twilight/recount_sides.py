"""recount_sides.py FILE.csv ...: dawn against each side alone, a second count without NumPy and without hole.py. Within each day the pieces of dawn and of one side are dealt out anew"""
import csv,sys,random
random.seed(9); E={}
for f in sys.argv[1:]:
    for r in csv.DictReader(open(f)):
        o=float(r['offset_h']); E.setdefault((f,r['date']),{'before':[],'dawn':[],'after':[]})['before' if o<-1 else 'after' if o>0 else 'dawn'].append(float(r['sperm'])>2.5)
E=[e for e in E.values() if all(e.values())]; m=lambda v:sum(v)/len(v)
print(len(E),'days, heard in',' '.join('%s %.3f'%(k,m([m(e[k]) for e in E])) for k in ('before','dawn','after')))
for side in ('before','after'):
    c=lambda P:sum(m(a) for a,_ in P)/sum(m(b) for _,b in P)-1
    o=c([(e['dawn'],e[side]) for e in E]); low=0
    for _ in range(2000):
        P=[]
        for e in E: x=e['dawn']+e[side]; random.shuffle(x); k=len(e['dawn']); P.append((x[:k],x[k:]))
        low+=c(P)<=o
    print('dawn against %-6s %+.1f%%, one-sided p %.4f'%(side,100*o,(1+low)/2001))
