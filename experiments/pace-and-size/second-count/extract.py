import numpy as np, soundfile as sf
import scipy.signal as sig
from scipy.fft import rfft, irfft
from itertools import combinations
from fetch import fetch
from pathlib import Path
import sys

fs=16000
pairs=np.array(list(combinations(range(4),2)))
def extract(path,i,single=False):
    x,rate=sf.read(path,dtype='float32',always_2d=True)
    assert rate==fs and x.shape[1]==4
    filt=sig.butter(4,(2000,7450),fs=rate,btype='bandpass',output='sos').astype('f')
    x=sig.sosfilt(filt,x,axis=0)
    # Detect peaks on the four phones together; scale by typical energy nearby.
    a=x[:len(x)//16*16].reshape(-1,64); power=np.einsum('ij,ij->i',a,a)
    floor=np.median(power[:len(a)//2000*2000].reshape(-1,2000),axis=1)
    snr=10*np.log10(np.maximum(power,1e-22)/np.maximum(1e-22,np.interp(np.arange(len(a)),np.arange(len(floor))*2000+1000,floor)))
    peaks=sig.find_peaks(snr,height=5.0,distance=44)[0]
    peaks=peaks[(peaks>21)&(peaks<len(a)-25)]
    # Cross-correlate all six pairs; resolve the maximum below one sample.
    v=x[(peaks[:,None]*16+8)+np.arange(-60,60)].transpose(0,2,1)
    z=rfft(v,256); corr=irfft(z[:,pairs[:,1]]*z[:,pairs[:,0]].conj())
    corr=corr[:,:,np.arange(-47,48)]; k=np.argmax(corr[:,:,1:-1],axis=2)+1
    p,q,r=np.take_along_axis(corr,k[:,:,None]+[-1,0,1],axis=2).transpose(2,0,1)
    delay=k-47+0.5*(p-r)/np.minimum(p+r-2*q,-1e-24)
    nr=np.linalg.norm(v,axis=-1); coh=q/np.maximum(nr[:,pairs[:,0]]*nr[:,pairs[:,1]],1e-24)
    extra={}
    if single:
        one=x[:len(x)//16*16,0].reshape(-1,16); power1=np.einsum('ij,ij->i',one,one)
        floor1=np.median(power1[:len(one)//2000*2000].reshape(-1,2000),axis=1)
        snr1=10*np.log10(np.maximum(power1,1e-22)/np.maximum(1e-22,np.interp(np.arange(len(one)),np.arange(len(floor1))*2000+1000,floor1)))
        peaks1=sig.find_peaks(snr1,height=5.0,distance=44)[0]
        peaks1=peaks1[(peaks1>21)&(peaks1<len(one)-25)]
        extra=dict(t1=peaks1/1000,snr1=snr1[peaks1],mono=evidence(x[:,:1],peaks1),direct=evidence(x[:,:1],peaks))
    data=evidence(x,peaks)
    assert np.isfinite(data).all() and np.isfinite(delay).all()
    np.savez(f'{i:02}.npz',t=peaks/1000,snr=snr[peaks],delay=delay,coh=coh,evidence=data,amplitude=np.sqrt(power),**extra)
    good=coh.mean(axis=1)>.45
    print(i,len(peaks),good.sum(),np.round(np.percentile(delay[good],[5,50,95],axis=0),1) if good.any() else '-',flush=True)

def evidence(x,peaks):
    # Store per-click lag evidence, not the sound. Taper gently at the edges of a 40 ms window.
    acc=[]
    for batch in range(0,len(peaks),512):
        u=x[peaks[batch:batch+512,None]*16+8+np.arange(-320,320)].transpose(0,2,1)
        u*=sig.windows.tukey(640,alpha=.27).astype('f'); spec=np.abs(rfft(u,1024))**2
        ac=irfft(spec); ac/=np.maximum(ac[:,:,:1],1e-24)
        cep=irfft(np.log(spec+spec.mean(axis=-1,keepdims=True)*.001+1e-24))
        en=np.square(u); env=irfft(abs(rfft(en,1024))**2); env/=np.maximum(env[:,:,:1],1e-24)
        acc.append(np.stack([s[:,:,24:214].mean(axis=1) for s in (ac,abs(ac),cep,abs(cep),env)],axis=1))
    return np.concatenate(acc)

if __name__=='__main__':
    for i in range(int(sys.argv[1]),int(sys.argv[2])+1):
        if Path(f'{i:02}.npz').exists(): continue
        try: path=fetch(i)
        except (ValueError, RuntimeError) as e: print('Cannot get',i,e,flush=True); continue
        try: extract(path,i)
        finally: path.unlink()
