"""Reconstructed fetcher after local cloud loss; all public inputs are pinned.
This replaces the lost acquisition helper, not the byte-verified score.py or plan.
"""
import csv, hashlib, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
BASE='https://raw.githubusercontent.com/'
HF='https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/'
SOURCES=[('DominicaCodas.csv',BASE+'Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',None),('time.csv',BASE+'MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',None),('codasp.csv',BASE+'Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codasp.csv','770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b',None),('codamd.csv',BASE+'Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv','e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',None)]
with (HERE/'wav-sha256.csv').open(newline='') as f:
 for r in csv.DictReader(f):
  n=r['clip']+'.wav';SOURCES.append((n,HF+n+'?download=true',r['sha256'],int(r['bytes'])))
def valid(p,h,n):
 if not p.is_file() or n is not None and p.stat().st_size!=n:return False
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()==h
def acquire(task):
 name,url,h,n=task;p=D/name
 if valid(p,h,n):return name
 for a in range(4):
  try:
   # Retry stale signed redirect only on error; identity is verified by the pin.
   u=url if not a else url+('&' if '?' in url else '?')+'replay='+str(time.time_ns())
   with urllib.request.urlopen(u,timeout=60) as f:raw=f.read()
   if hashlib.sha256(raw).hexdigest()!=h or n is not None and len(raw)!=n:raise ValueError('digest/length mismatch')
   temp=p.with_suffix(p.suffix+'.partial');temp.write_bytes(raw);temp.replace(p)
   return name
  except Exception:
   if a==3:raise
   time.sleep(2**a)
with ThreadPoolExecutor(max_workers=6) as pool:
 for k,name in enumerate(pool.map(acquire,SOURCES),1):
  if k%10==0 or k==len(SOURCES):print(f'{k}/{len(SOURCES)} verified',flush=True)
assert all(valid(D/name,h,n) for name,_,h,n in SOURCES)
