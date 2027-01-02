"""Score the 0.6 pulse checker. Optional argument points to the HYDRO repository."""
from pathlib import Path
import csv,sys,subprocess,tempfile,hashlib
from collections import Counter
import numpy as np
import soundfile as sf
from scipy.signal import butter,find_peaks,sosfiltfilt
here=Path(__file__).resolve().parent
root=here.parents[1]
exe=root/'target/release/echo-forensics'
fs=48000

def score(sound,groups):
    inp=''.join(key+' '+' '.join(f'{t:.10f}' for t in times)+'\n' for key,times in groups.items())
    out=subprocess.check_output([exe,'ipi',sound],input=inp,text=True)
    answers=[]
    for line in out.splitlines():
        if line.startswith('#'): continue
        name,n,status,_,*values=line.split()
        answers.append([name,len(groups[name]),int(n),status,*values])
    assert len(answers)==len(groups)
    return answers

def save(file,rows):
    with (here/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow('id selected usable decision ensemble_ms envelope_ms odd_ms even_ms before_ms after_ms known_ms'.split())
        w.writerows(rows)
    print(file,Counter(r[3] for r in rows))

def planted():
    rng=np.random.default_rng(710402)
    results=[]
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'fixture.wav'
        for batch in range(10):
            x=rng.normal(0,.04,(40,24,7200)).astype('f4')
            groups={};truth={}
            for j,group in enumerate(x):
                key=str(batch*40+j)
                lag=int(rng.integers(120,457))
                level=rng.uniform(.15,.5) if j%2==0 else 0.
                truth[key]=lag/48 if level else 0
                groups[key]=(np.arange(24)*7200+j*24*7200+3600)/fs
                for click in group:
                    wave=rng.normal(size=32)*np.hanning(32)
                    wave*=.60/max(abs(wave))
                    click[3584:3616]+=wave
                    click[3584+lag:3616+lag]+=level*rng.choice([-1.,1.])*wave
            sf.write(path,x.ravel(),fs,subtype='FLOAT')
            results.extend(r+[truth[r[0]]] for r in score(path,groups))
    save('simulated.csv',results)
    correct=sum(r[3]=='candidate' and r[-1]>0 and abs(float(r[4])-r[-1])<=.150001 for r in results)
    false=sum(r[3]=='candidate' and r[-1]==0 for r in results)
    print('accepted correct',correct,'of 200, accepted null',false,'of 200')

def field(folder):
    rows=[]
    for name,digest in [('HYDRO7','9f7acc4389d46971566ecd18700af023e7a8154130982561f028dc61601d35b6'),
                        ('HYDRO8','56fff4107d748b67369d6fd4be017393d6fe16176aa2d8e3586f5db47cc040d4')]:
        path=folder/(name+'.wav')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        x,rate=sf.read(path,always_2d=True)
        assert rate==fs
        y=abs(sosfiltfilt(butter(4,[3000,20000],fs=rate,btype='bandpass',output='sos'),x[:,0]))
        peaks=find_peaks(y,distance=round(.03*rate),height=12*np.median(y))[0]
        groups={}
        for start in range(0,len(y),30*rate):
            z=peaks[(peaks>=start)&(peaks<start+30*rate)]
            z=z[np.argsort(-y[z])[:60]]
            for delta in [-.05,.05]:
                pos=z+round(delta*rate)
                z=z[np.searchsorted(peaks,pos-.02*rate)==np.searchsorted(peaks,pos+.02*rate,side='right')]
            groups[name+'_'+str(start//rate)]=np.sort(z)/rate
        rows.extend(r+[''] for r in score(path,groups))
    save('field.csv',rows)

if __name__=='__main__':
    planted()
    if len(sys.argv)>1:field(Path(sys.argv[1]))
