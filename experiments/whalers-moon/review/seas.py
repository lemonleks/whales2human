"""Limits by sea with one more decimal and two draws of false months. Seas as in after.py, fits by moon.py.
usage: python -I seas.py aowl_20250916.txt"""
import csv,os,sys; from datetime import date
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import moon as m, numpy as np
day,_,_,_=m.load(sys.argv[1]); rows={}
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE):
    if r['Source'] not in ('Maury','CoML'): continue
    x=rows.setdefault((r['Source'],r['VoyageID']),{}).setdefault(date(int(r['Year']),int(r['Month']),int(r['Day'])).toordinal(),[np.nan,np.nan])
    try: x[:]=float(r['Lat']),float(r['Lon'])
    except ValueError: pass
census={v for a,v in rows if a=='CoML'}; P=[]
for k in sorted((k for k in rows if k[0]=='Maury' and k[1] not in census))+sorted(k for k in rows if k[0]=='CoML'):
    p=(np.nan,np.nan)
    for d in sorted(rows[k]):
        if rows[k][d][0]==rows[k][d][0]: p=tuple(rows[k][d])
        P.append(p)
la,lo=np.array(P).T; assert len(la)==len(day.t)
atl=((lo>-70)&(lo<20))|((la>8)&(lo>-100)&(lo<20))
for n,k in (('Pacific and Indian Ocean',~atl),('Atlantic',atl),('tropics',abs(la)<=23.5),('north of the tropics',la>23.5),('south of the tropics',la<-23.5)):
    t=m.Table(day.v[k],day.t[k],{'sperm':day.y['sperm'][k]}); b,e,_=t.fit(('sperm',))['sperm']
    for K in (400,600):
        N=m.Noise(np.array([t.fit(('sperm',),f,(i*7.3)%m.SYN)['sperm'][0] for i,f in enumerate(m.false_months(K))]))
        print(f'{n:25s} days {e:6d} false months {K} p {N.p(b)[0]:.3f} swing {100*m.swing(b):.1f}% limit {100*m.swing_limit(b,N.V):.1f}%',flush=True)
