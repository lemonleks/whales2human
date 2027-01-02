"""python3 scan.py list | read JOBS. Streams every listed recording of S2184E and keeps clicks, trains and delay profiles in SCAN (not committed)"""
import csv,gzip,hashlib,json,os,pickle,random,re,subprocess,sys,time,urllib.parse,urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent; SCAN=Path(os.environ.get('SCAN',H/'scan')); TABLE=H.parent/'pace-hours-canada/clear-trains.csv.gz'
A='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'; U='https://storage.googleapis.com/noaa-passive-bioacoustic/'
TEST=4,5,6,13,15,16,17,19
def ls(prefix,**k):
    tok=''
    while tok is not None:
        d=json.load(urllib.request.urlopen(A+urllib.parse.urlencode(dict(prefix=prefix,maxResults=1000,**k,**({'pageToken':tok} if tok else {}))),timeout=120))
        yield from d.get('prefixes',[]); yield from ((o['name'],int(o['size']),o['md5Hash']) for o in d.get('items',[])); tok=d.get('nextPageToken')
def days(st):
    import datetime
    a='a' if st==19 else ''
    t=urllib.request.urlopen(U+f'jasco/products/detections/jasco-esrf/stn{st}{a}/jasco_esrf_mammal_detections_stn{st}/data/ESRF_stn{st}_SpermWhale_Presence.csv').read().decode(); out=set()
    for r in csv.reader(t.splitlines()):
        if r[0] in ('date','NA') or r[1] not in ('1','TRUE','True'): continue
        for f in ('%y,%b,%d','%Y-%m-%d','%d-%b-%y','%m/%d/%Y','%d/%m/%Y','%Y/%m/%d'):
            try: out.add(datetime.datetime.strptime(r[0],f).strftime('%Y%m%d')); break
            except ValueError: pass
        else: raise ValueError(r[0])
    return out
def make_list():
    want={r['file']:r['recorder'] for r in csv.DictReader(gzip.open(TABLE,'rt'))}; have={}; other=[]
    for st in TEST:
        D=days(st); slots=set()
        for d in ls(f'jasco/audio/jasco-esrf/stn{st}/',delimiter='/'):
            if not isinstance(d,str) or '.250000.' not in d: continue
            for n,s,md5 in sorted(ls(d+'audio/')):
                f=n.split('/')[-1]; m=re.search(r'(\d{8})T(\d\d)(\d\d)\d\dZ\.flac$',f)
                if f in want: have[f]=(n,s,md5)
                if not m or m[1] not in D or s<3e6: continue
                slot=(d,m[1],(int(m[2])*60+int(m[3]))//20)
                if slot in slots: continue
                slots.add(slot)
                if f not in want: other.append((n,s,md5))
        print('station',st,len(have),len(other),flush=True)
    miss=set(want)-set(have)
    if miss: raise SystemExit(f'{len(miss)} listed files are not in the archive')
    extra=random.Random(0).sample(sorted(other),1000)                # proportional to each deployment on average
    with gzip.GzipFile(H/'recordings.csv.gz','wb',mtime=0) as z:
        z.write(('path,bytes,md5,part\n'+''.join(f'{n},{s},{m},{p}\n' for p,L in (('table',sorted(have.values())),('other',sorted(extra))) for n,s,m in L)).encode())
    print(len(have),'files of the table,',len(other),'others, 1000 drawn')
def one(r):
    sys.path.insert(0,str(H)); import base64,reader
    for k in range(6):
        b=subprocess.run(['curl','-sf','-m','180',U+r['path']],capture_output=True).stdout
        if base64.b64encode(hashlib.md5(b).digest()).decode()==r['md5']: break
        time.sleep(2**k)
    else: raise RuntimeError('download '+r['path'])
    o=reader.read(reader.decode(b)); o.update(path=r['path'],part=r['part']); return o
def read(jobs):
    R=list(csv.DictReader(gzip.open(H/'recordings.csv.gz','rt'))); random.Random(0).shuffle(R); SCAN.mkdir(exist_ok=True); t=time.time()
    with ProcessPoolExecutor(jobs) as Q:                              # stops at the first error
        for i in range(0,len(R),200):
            f=SCAN/f'{i:06d}.pkl'
            if f.exists(): continue
            o=list(Q.map(one,R[i:i+200])); f.with_suffix('.x').write_bytes(pickle.dumps(o)); f.with_suffix('.x').rename(f); print(i,round(time.time()-t),'s',flush=True)
    print('ALLDONE',len(R))
if __name__=='__main__': make_list() if sys.argv[1]=='list' else read(int(sys.argv[2]))
