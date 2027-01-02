"""Paired movement and coda input. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha1,sha256
from io import StringIO
from pathlib import Path
from runpy import run_path
import ast
import csv
import os
import re
import subprocess
import sys

import numpy as np

M = 1000000
BOUND = 5*M
STEP = M//10

PINS = {
    'experiments/three-more-pairs/three_more_pairs.py':'45d75342aaf6a42c608f548c67df176578690048',
    'experiments/unanswered_turn.py':'8421fb4493bbf8f3e20346e94963d3c37d269d89',
    'experiments/behaviour-labels/deployments.csv':'ae798904cb481f66eba65af4ebf4f6c482e9cdde',
    'experiments/inputs.sha256':'2ca525a5127ac0554baa6b31da005111811aa941',
    'tools/s06.py':'0a6fc0e2dd61b680d58764960fd4912506855804',
}
RETAG = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def nearest(n,d):
    a,b = divmod(n,d)
    return a+int(2*b>d or (2*b==d and a%2==1))


INPUTS = '8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e'
as_published = run_path(str(Path(__file__).resolve().parents[2]/'tools/as_published.py'))['as_published']


def source(root,rel):
    path = root/rel
    if path.is_file():
        blob = (as_published(path,INPUTS) if rel=='experiments/inputs.sha256' else path).read_bytes()
    else:
        blob = subprocess.check_output(['git','-C',str(root),'show','HEAD:'+rel],
                                       env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})
    blob = blob.replace(b'\r\n',b'\n')
    assert sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest()==PINS[rel]
    return blob.decode('utf-8-sig')


def constant(source_text,name):
    tree = ast.parse(source_text)
    return next(ast.literal_eval(s.value) for s in tree.body if isinstance(s,ast.Assign)
                and getattr(s.targets[0],'id',None)==name)


def pairs(root):
    camera, acoustic, *_ = PINS
    on = constant(source(root,camera),'ON')
    names = sorted(on)
    dates = [(a,b,(on[a]-on[b])*M,False) for a,b in zip(names[::2],names[1::2])]
    for a,b,o,_ in constant(source(root,acoustic),'PAIRS'):
        dates.append((a,b,round(Decimal(str(o))*M),True))
    assert len(dates)==7 and len({a[:-1] for a,_,_,_ in dates})==7
    return sorted(dates)


@dataclass(frozen=True)
class Call:
    line: int
    start: int
    end: int
    rhythm: tuple
    focal: bool


def calls(path,names):
    assert sha256(path.read_bytes()).hexdigest()==RETAG
    short = {n.split('_')[0][:-2]+n.split('_')[1]:n for n in names}
    assert len(short)==14
    labels = defaultdict(list)
    with path.open(encoding='utf-8-sig',newline='') as f:
        for j,r in enumerate(csv.DictReader(f),2):
            name = short.get(r['Tag'])
            if name is None:
                continue
            n = int(Decimal(r['nClicks']))
            if not 2<=n<=41:
                continue
            a = [Decimal(r[f'ICI{k}'] or 'NaN') for k in range(1,n)]
            s = Decimal(r['TsTo'] or 'NaN')
            if not s.is_finite() or not all(v.is_finite() and v>0 for v in a):
                continue
            dur = Decimal(r['Duration'] or 'NaN')
            if not dur.is_finite() or dur<=0:
                dur = sum(a)
            start = round(s*M)
            labels[name].append(Call(j,start,start+round(dur*M),
                                     tuple(round(x*M) for x in a),float(r['Focal'])==1))
    return labels


def same(x,y):
    return len(x.rhythm)==len(y.rhythm) and all(abs(i-j)<=2000 for i,j in zip(x.rhythm,y.rhythm))


def offset(ca,cb):
    diffs = [y.start-x.start for x in ca for y in cb if len(x.rhythm)>=2 and same(x,y)]
    counts = Counter(nearest(v,M) for v in diffs)
    peak = min(counts,key=lambda t:(-counts[t],t))*M
    near = sorted(v for v in diffs if abs(v-peak)<=2*M)
    n = len(near)
    return nearest(near[(n-1)//2]+near[n//2],2)


@dataclass
class Sensor:
    depth: np.ndarray
    missing: np.ndarray
    on: int
    off: int


def sensor(path,limits,version,reader):
    assert sha256(path.read_bytes()).hexdigest()==version
    raw = reader.loadmat(str(path),variable_names=['p','fs'],repair=reader.ALL)
    assert np.ravel(raw['fs']).item()==10
    p = np.ravel(raw['p']).astype(float)
    ok = np.isfinite(p)
    mm = np.rint(np.where(ok,p,0)*1000).astype(np.int64)
    first,last = limits
    remark = reader.STAYS.get(reader.tag_of(path),'')
    if 'skips' in remark:
        t = re.search(r'at ([\d,]+) s',remark).group(1)
        last = min(last,int(t.replace(',',''))*M)
    return Sensor(mm,np.r_[0,np.cumsum(~ok)],first,last)


def load(path,folder,root):
    camera,acoustic,deploy,ledger,tools = PINS
    source(root,tools)
    sys.path.insert(0,str((root/'tools').resolve()))
    import s06
    assert Path(s06.__file__).resolve()==(root/tools).resolve()
    days = pairs(root)
    labels = calls(path,[tag for a,b,*_ in days for tag in (a,b)])
    limits = {r['tag']:(int(r['on_whale_s'])*M,int(r['off_whale_s'])*M)
              for r in csv.DictReader(StringIO(source(root,deploy)))}
    hashes = {v[1]:v[0] for line in source(root,ledger).splitlines() if len(v:=line.split())==2}
    for a,b,off,sound in days:
        if sound:
            estimated = offset(labels[a],labels[b])
            assert abs(estimated-off)<=100000
            off = estimated
        tags = []
        for name in (a,b):
            p = folder/(name+'prh10.mat')
            tags.append((labels[name],sensor(p,limits[name],hashes['S06/'+p.name],s06)))
        yield tags,off,sound
