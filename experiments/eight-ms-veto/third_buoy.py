"""After the fact: in each conflict, whom does the remaining buoy support?

Side channels only for the estimates. Usage: third_buoy.py T-4710-arrays T-4908-arrays"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import forecast as N
from forecast import FS, HERE, P

OLD = HERE.parent/'buoy-votes'


def links(target,site,sequence,tracks):
    """Same history rules as predict.align."""
    found = []
    for w in sequence[site]:
        dt = w.end-target.end
        if (abs(dt)<=2*FS and max(abs(y-x-dt) for x,y in zip(target.t,w.t))<=96
                and P.allowed(target,w,tracks)):
            found.append(w)
    return found


def views(folder,day,old,known):
    if old:
        marks = {b:P.one_device(folder,day,b,known) for b in P.BUOYS}
        tracks = {b:P.array(folder/day/f'{b}-positions.npy',known[day,b,'positions'],True) for b in P.BUOYS}
    else:
        marks = {b:N.detect(np.stack([N.array(folder,day,b,c,known) for c in 'ABC'])) for b in P.BUOYS}
        tracks = {b:N.array(folder,day,b,'positions',known) for b in P.BUOYS}
    stop = (240 if old else N.LENGTH)-6
    return marks,tracks,{b:[t for t in P.trains(b,marks[b]) if t.end<stop*FS] for b in P.BUOYS}


def main(first,second):
    print('date target anchor third, distance in ms to w1 and w2, supports, right')
    total = dict(conflicts=0,offers=0,supports_right=0,supports_both=0,other=0,no_one_right=0)
    for old,source,tables in ((True,first,OLD),(False,second,HERE)):
        known = P.hashes(source,'sides') if old else N.pins()
        truth = {tuple(o[k] for k in ('file_date','target','anchor')):o for o in P.load(tables/'outcomes.csv')}
        cache = {}
        for r in P.load(tables/'predictions.csv'):
            if r['policy']!='conflict':
                continue
            total['conflicts'] += 1
            day,b = r['file_date'],r['target']
            if day not in cache:
                cache[day] = views(source,day,old,known)
            marks,tracks,sequence = cache[day]
            t = next(x for x in sequence[b] if x.end==int(r['anchor']))
            site = next(x for x in P.BUOYS if x not in (b,r['w1'],r['w2']))
            v = links(t,site,sequence,tracks)
            after = P.step(v[0],marks) if len(v)==1 else None
            if after is None:
                continue
            total['offers'] += 1
            guess = t.end+after-v[0].end
            apart = [abs(guess-int(r[k])) for k in ('first','second')]
            pick = [i for i in (0,1) if apart[i]<=128]
            o = truth[day,b,r['anchor']]
            right = [i for i,k in enumerate(('first','second'))
                     if o['state']=='valid' and abs(int(r[k])-int(o['detected']))<=64]
            name = lambda i: ' '.join(r[('w1','w2')[k]] for k in i) or 'none'
            print(day,b,r['anchor'],site,*(f'{x/16:.2f}' for x in apart),name(pick),name(right))
            total['no_one_right' if not right else 'supports_right' if pick==right
                  else 'supports_both' if len(pick)==2 else 'other'] += 1
    print(total)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
