"""First paired pulses under alternative ordered alignments. No field identifiers printed."""
from collections import Counter,defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import accumulate
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from typing import NamedTuple
import csv


PINS = {
    'S19A':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'coda-pairs.csv':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv':'16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv':'54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb',
}
MS = F(1,1000)


class Anchor(NamedTuple):
    listed: tuple
    main: tuple
    loose: tuple


def read(path,key):
    b = as_published(path, PINS[key]).read_bytes()
    if key!='S19A':
        b = b.replace(b'\r\n',b'\n')
    if sha256(b).hexdigest()!=PINS[key]:
        raise ValueError("Wrong input version for "+key)
    return list(csv.DictReader(StringIO(b.decode('utf-8-sig'))))


def options(a,b):
    need=max(3,(3*min(len(a),len(b))+4)//5)
    # A 5 ms lag band is narrower than a single gap. All pairs within
    # the band are ordered and disjoint. Any subset remains admissible.
    pairs=sorted((y-x,x,y) for x in a for y in b)
    best=0
    maxima,loose=set(),set()
    for i,(base,_,_) in enumerate(pairs):
        j=i
        while j<len(pairs) and pairs[j][0]-base<=5*MS:
            j+=1
        if j-i<need:
            continue
        seq=sorted((x,y) for _,x,y in pairs[i:j])
        loose.update(seq[:j-i-need+1])
        if j-i>best:
            best=j-i
            maxima.clear()
        if j-i==best:
            maxima.add(seq[0])
    return maxima,loose


def panel(csv_file,folder,method=options,quiet=False):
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
        if all(x.is_finite() and x>=Decimal('.015') for x in gaps):
            return tuple(accumulate(map(F,gaps),initial=start))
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
            choices,all_starts=method(x,y)
            if len(choices)!=1:
                stats['ambiguous' if choices else 'no match']+=1
                continue
            main,=choices
            assert main in all_starts
            line=Anchor(((x[0],y[0]),),(main,),tuple(sorted(all_starts)))
            stats['changed opening']+=int(line.main!=line.listed)
            stats['loose ambiguity']+=int(len(all_starts)>1)
            stats['retained']+=1
            keys=tuple((r['Tag'],r['REC'],r['Bout']) for r in (tab[i],tab[j]))
            result[group,keys].append(line)
    assert len(skip)==2
    if not quiet:
        print("registered dates, original links",n_days,461)
        print("screen and openings",sorted(stats.items()))
        print("blocks, groups, skip groups",len(result),len({g for g,k in result}),len(skip))
    return dict(result),skip
