"""Read Top only after predictions.csv is committed and matches predictions.lock."""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from forecast import HERE, P, array, detect, pins


def main(folder,output):
    pin = (HERE/'predictions.lock').read_text().split()[0]
    if hashlib.sha256((HERE/'predictions.csv').read_bytes()).hexdigest()!=pin:
        raise ValueError('Estimates changed after the lock')
    known,marks,out = pins(),{},[]
    for r in P.load(HERE/'predictions.csv'):
        if r['state']!='pair':
            continue
        key,t = (r['file_date'],r['target']),int(r['anchor'])
        if key not in marks:
            marks[key] = detect(np.stack([array(folder,*key,c,known) for c in ('A','B','C','Top')]))
        q = P.first_after(marks[key],np.array([float(r['u']),float(r['v'])]),t)
        state = 'missing' if q is None else 'early' if q-t<P.MIN else 'valid'
        out.append(dict(file_date=key[0],target=key[1],anchor=t,detected=q or '',state=state))
    with output.open('w',newline='') as f:
        w = csv.DictWriter(f,list(out[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(out)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
