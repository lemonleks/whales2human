"""Part 2: side-only estimates on six other dates. Never reads Top."""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'buoy-votes'))
import predict as P
from detect import FS, detect

LENGTH = 120
FIELDS = ('file_date target anchor u v median last state w1 w2 next1 next2 first second '
          'policy cause old new1 new2').split()


def pins():
    return {(r['file_date'],r['buoy'],r['channel']):r['array_sha256'] for r in P.load(HERE/'arrays.csv')}


def array(folder,day,b,c,known):
    x = np.load(folder/day/f'{b}-{c}.npy',allow_pickle=False)
    shape,kind = ((LENGTH,3),'<f8') if c=='positions' else ((LENGTH*FS,),'<f4')
    if (x.shape!=shape or x.dtype.str!=kind or not np.isfinite(x).all()
            or hashlib.sha256(x.tobytes()).hexdigest()!=known[day,b,c]):
        raise ValueError(f'Array integrity: {day} {b} {c}')
    return x


def rules(r,tracks):
    """Old rule is predict.pick. Add the cause of a conflict and the two replacements."""
    out = dict(cause='',old=r['both'],new1=r['both'],new2=r['both'])
    if r['state']=='pair' and r['policy']=='conflict':
        apart = abs(r['first']-r['second'])>128
        passed = P.possible(r['w1'],r['next1'],r['w2'],r['next2'],tracks)
        out['cause'] = 'apart' if apart and passed else 'both' if apart else 'limits'
        if out['cause']=='apart':
            out.update(new1=r['first'],new2=r['second'])
    return out


def main(folder,output):
    known,rows = pins(),[]
    for s in P.load(HERE/'sections.csv'):
        day,here = s['file'][:10],s['sides']
        tracks = {b:array(folder,day,b,'positions',known) for b in here}
        marks = {b:detect(np.stack([array(folder,day,b,c,known) for c in 'ABC'])) for b in here}
        seq = {b:[t for t in P.trains(b,marks[b]) if t.end<(LENGTH-6)*FS] if b in here else []
               for b in P.BUOYS}
        found = []
        for b in here:
            for t in seq[b]:
                if 8*FS<=t.end<(LENGTH-8)*FS:
                    r = P.pick(t,seq,tracks,marks)
                    found.append(dict(file_date=day,**r,**rules(r,tracks)))
        rows += found
        print(day,'anchors',len(found),'pairs',sum(r['state']=='pair' for r in found),
              dict(sorted(Counter(r.get('policy') for r in found if r['state']=='pair').items())),
              'causes',dict(Counter(r['cause'] for r in found if r['cause'])),flush=True)
    with output.open('w',newline='') as f:
        w = csv.DictWriter(f,FIELDS,extrasaction='ignore',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
