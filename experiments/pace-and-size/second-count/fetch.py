import csv, subprocess, json, pathlib, urllib.parse, time
root='https://storage.googleapis.com/'
bucket='noaa-passive-bioacoustic'
recorders={'2022':('aeon1',511),'2023':('aeon1-nec',700),'2024':('aeon1-nec',370),'AEON4-504':('aeon4',504),'AEON4JOB-929':('aeon4-job',929)}
with open('draw.csv') as f: draw=list(csv.DictReader(f))
def fetch(i):
    row=draw[i-1]; site,unit=recorders[row['recorder']]
    prefix=f"aeon/audio/{site}/aeon_{site}_amar{unit}.1-2-3-4.16000/audio/AMAR{unit}.{row['recording']}."
    url=root+'storage/v1/b/'+bucket+'/o?'+urllib.parse.urlencode(dict(prefix=prefix,fields='items(name,size)'))
    curl=['curl','-fsSL','--retry','3','--connect-timeout','20','--max-time','150']
    files=json.loads(subprocess.check_output([*curl,url])).get('items',[])
    files=[f for f in files if f['name'].lower().endswith(('.flac','.wav'))]
    if len(files)!=1: raise ValueError((prefix,files))
    name=files[0]['name']; path=pathlib.Path(name.split('/')[-1]); size=int(files[0]['size'])
    if not path.exists() or path.stat().st_size!=size:
        start=time.monotonic(); subprocess.run([*curl,'-o',str(path),root+bucket+'/'+name],check=True)
        print(i, name, size, round(time.monotonic()-start,1), flush=True)
    assert path.stat().st_size==size
    return path
if __name__=='__main__':
    import soundfile as sf
    print(sf.info(fetch(1)))
