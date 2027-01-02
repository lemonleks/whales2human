"""Read strictly increasing linked lists. Never print a link, tag or date."""
from collections import Counter,defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import accumulate
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import csv


PINS = {
    'S19A':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'coda-pairs.csv':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv':'16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv':'54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb',
}
MS = F(1,1000)


def read(path,key):
    b = as_published(path, PINS[key]).read_bytes()
    if key!='S19A':
        b = b.replace(b'\r\n',b'\n')
    if sha256(b).hexdigest()!=PINS[key]:
        raise ValueError("Wrong input version for "+key)
    return list(csv.DictReader(StringIO(b.decode('utf-8-sig'))))


def panel(csv_file,folder,short=False):
    tab = {i:x for i,x in enumerate(read(csv_file,'S19A'),2)}
    tools={p:read(Path(folder)/p,p) for p in PINS if p!='S19A'}
    tags={r['Tag'] for r in tab.values()}
    lookup={}
    n_days=0
    for row in tools['encounters.csv']:
        group=[s.split(':')[1] for s in row['views'].split() if s.startswith('S19A:')]
        if not group:
            continue
        n_days+=1
        for suffix in group:
            (tag,)=[s for s in tags if s.endswith(suffix)]
            assert tag not in lookup
            lookup[tag]=(row['date'],row['encounter'],len(group))
    assert set(lookup)==tags
    def flagged(t):
        r=[x for x in tab.values() if x['Tag']==t]
        def role(x):
            return F(x['Focal']) if x['Focal'] else None
        return sum(role(x)==1 for x in r)==50 and Counter(
            role(x) for x in r if F(x['TsTo'])>=30625)=={0:34,1:25}
    (cut,)=[t for t in tags if flagged(t)]
    starts=Counter((x['Tag'],F(x['TsTo'])) for x in tab.values())
    def clicks(row):
        tag,start=row['Tag'],F(row['TsTo'])
        if starts[tag,start]!=1 or (tag==cut and start>=30625):
            return
        n=F(row['nClicks'] or '0')
        if not (n==int(n) and 3<=n<=41):
            return
        gaps=[Decimal(row['ICI'+str(i)] or 0) for i in range(1,int(n))]
        if all(x.is_finite() and x>0 and (short or x>=Decimal('.015')) for x in gaps):
            return tuple(accumulate(map(F,gaps),initial=F(0)))
    links=defaultdict(list)
    for row in tools['coda-pairs.csv']:
        if row['table']=='S19A':
            i,j=int(row['line']),int(row['other_line'])
            a,b=tab[i]['Tag'],tab[j]['Tag']
            assert (a,b)==(row['tag'],row['other_tag']) and lookup[a]==lookup[b]
            if a>b:
                a,b,i,j=b,a,j,i
            links[a,b].append((i,j,int(row['part'])))
    assert sum(map(len,links.values()))==461
    stats=Counter()
    result=defaultdict(list)
    skip=set()
    for (a,b),pairs in links.items():
        day,group,rotation=lookup[a]
        if rotation==3 or len(pairs)==70:
            skip.add(group)
        usage=Counter(i for first,last,part in pairs for i in (first,last))
        for i,j,part in pairs:
            if part or usage[i]>1 or usage[j]>1:
                stats['parts or reused']+=1
                continue
            x,y=map(clicks,[tab[i],tab[j]])
            if not x or not y:
                stats['screened marks']+=1
                continue
            result[group].append((x,y))
    assert len(skip)==2
    return dict(result),skip,stats
