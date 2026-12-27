from extract import extract
from fetch import root,bucket
from pathlib import Path
import subprocess,csv,os,sys
with open('second-draw.csv') as f: second=list(csv.DictReader(f))

def download(row):
    deployment=row['recorder']; site=deployment[:3].lower(); unit=deployment[-3:]
    folder=('' if deployment=='VAC2018-510' else 'adeon_'+site+'_')+'amar'+unit+'.1-2-3-4.16'
    name=f"AMAR{unit}.{row['recording']}.flac"; path=Path(name)
    url=f'{root}{bucket}/adeon/audio/{site}/{folder}/audio/{name}'
    print(row['id'],url,flush=True)
    try:
        subprocess.run(['curl','-fsSL','--retry','3','--connect-timeout','20','--max-time','150','-o',name,url],check=True)
        extract(path,int(row['id']),single=True)
    finally: path.unlink(missing_ok=True)

if __name__=='__main__':
    seen={}
    for r in second:
        dest=Path(r['id']+'.npz'); key=r['recorder'],r['recording']
        if not dest.exists():
            if key in seen: os.link(seen[key],dest)
            else:
                try: download(r)
                except subprocess.CalledProcessError: print('Cannot get',r,flush=True); continue
        seen[key]=dest
    from freeze import refine,freeze
    ids=[int(r['id']) for r in second if Path(r['id']+'.npz').exists()]
    refine(ids,'second-'); freeze(ids,'second-')
