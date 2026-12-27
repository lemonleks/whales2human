from draw import selected
import numpy as np, csv
from pathlib import Path
import hashlib
assert hashlib.sha256(Path('blind.csv').read_bytes()).hexdigest()=='3883848d3b4eeb4f61401877288f6815d275c61ec0bafc7dd79d16de060c07c5'
key=lambda r: (r['recorder'],r['recording'],r['bearing'])
theirs={key(r):r for r in selected()}
with open('blind.csv') as f: rows=list(csv.DictReader(f))
with open('result.csv','w') as f:
    w=csv.writer(f); w.writerow('recorder recording my_interval_s my_spacing_ms their_interval_s their_spacing_ms id first_ms second_ms alternate_ms bearing matched_bearing difference_degrees triplets pace_difference_s spacing_difference_ms track'.split())
    errors=[]
    for r in rows:
        y=theirs[key(r)]; a,b,c,d=map(float,(r['interval'],r['pulses'],y['interval'],y['pulses'])); e,g=round(a-c,4),round(b-d,3); errors.append([a,b,c,d,e,g,float(r['first']),float(r['second']),float(r['alt'])])
        angle=float(r['angle']); angle=(90-angle+180)%360-180 if r['recorder']=='AEON4-504' else angle
        w.writerow([r['recorder'],r['recording'],a,b,c,d,r['id'],r['first'],r['second'],r['alt'],r['bearing'],round(angle,2),r['departure'],r['steady'],e,g,r['track']])
        print('%2s %6.4f %6.4f %+6.4f | %6.3f %6.3f %+6.3f alt %6s %s'%(r['id'],a,c,e,b,d,g,r['alt'],'*' if abs(e)>.05 or abs(g)>.2 else ''))
x=np.array(errors); a,b,c,d,e,g,f,s,alt=x.T
for mask in [np.ones(40,bool),b>=5,(abs(f-s)<=.2)&(b>=5),(abs(f-s)<=.2)&(f>=5)&(s>=5)&(b>=5),(abs(g)<=.2)]:
    print('strict',mask.sum())
    for j in [a,c]:
        m,n=[np.median(w[k]) for w,k in zip(np.split(j,2),np.split(mask,2))]; print(m,n,n/m,[sum(k) for k in np.split(mask,2)])
print('median errors',np.median(abs(e)),np.median(abs(g)),'within .05s, .10s, .20ms, .10ms, both, alternate',sum(abs(e)<=.05),sum(abs(e)<=.10),sum(abs(g)<=.2),sum(abs(g)<=.1),sum((abs(g)<=.2)&(abs(e)<=.05)),sum(np.minimum(abs(g),abs(alt-d))<=.2))
print('split .2',sum(abs(f-s)<=.2),'both match',sum((abs(f-d)<=.2)&(abs(s-d)<=.2)))
