"""After the fact: which buoy was wrong in each conflict, and how many separate clicks is that?

Standard library. In a conflict at most one estimate can be within 4 ms, so when one is
right the other buoy is the odd one. Its own next mark identifies the click it offered."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


for label,folder in (('T-4710 dates',HERE.parent/'buoy-votes'),('six other dates',HERE)):
    out = {tuple(o[k] for k in ('file_date','target','anchor')):o for o in read(folder/'outcomes.csv')}
    found,unresolved = {},0
    for r in read(folder/'predictions.csv'):
        if r['policy']!='conflict':
            continue
        o = out[r['file_date'],r['target'],r['anchor']]
        t = int(o['detected']) if o['state']=='valid' else None
        right = [t is not None and abs(int(r[k])-t)<=64 for k in ('first','second')]
        if not any(right):
            unresolved += 1
            continue
        odd = 1 if right[0] else 0
        found.setdefault(r['file_date'],[]).append((r['w'+'12'[odd]],int(r['next'+'12'[odd]]),r['target']))
    print(label+', by file date')
    for day,z in sorted(found.items()):
        print(' ',day,'conflicts with one buoy right',len(z),'| odd buoy',
              ' '.join(f'{b}x{sum(x[0]==b for x in z)}' for b in sorted({x[0] for x in z})),
              '| separate clicks at the odd buoy',len({x[:2] for x in z}),
              '| targets',''.join(sorted({x[2] for x in z})))
    print('  neither right',unresolved,'| total one right',sum(map(len,found.values())),
          '| separate odd clicks',len({(d,)+x[:2] for d,z in found.items() for x in z}))
