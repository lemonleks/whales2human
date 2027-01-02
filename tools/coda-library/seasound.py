"""Clear spectrograms for whale sounds, for looking only: never for detection or for measuring loudness.
To show a sound to a person use show.py next to this file: it adds the framing (seconds in view, axes, sharpness).
1. Every pitch is measured with short and long wavelets, and their geometric mean is kept (superlets, Moca et al. 2021, doi 10.1038/s41467-020-20539-9): sharp starts and sharp pitch together.
2. Each pitch is shown above its own quiet level over the whole picture, so steady hum and hiss fade while calls, long ones too, stay.
3. One colour rule for every recording: dark up to the noise, yellow for the strongest."""
import numpy as np
def blur(a,s,axis):
    r=max(1,int(3*s+.5)); w=np.exp(-.5*(np.arange(-r,r+1)/s)**2); w/=w.sum(); a=np.moveaxis(a,axis,0); p=np.concatenate([a[:1].repeat(r,0),a,a[-1:].repeat(r,0)]); return np.moveaxis(sum(w[k]*p[k:k+len(a)] for k in range(2*r+1)),0,axis)
STOPS=[(0,(4,22,27)),(.16,(6,46,56)),(.36,(13,92,104)),(.56,(44,158,154)),(.74,(150,217,197)),(.88,(246,243,205)),(1,(255,208,46))]
LUT=np.stack([np.interp(np.linspace(0,1,256),[s for s,_ in STOPS],[c[i] for _,c in STOPS]) for i in range(3)],1).astype('u1')
def power(x,sr,lo,hi,rows=360,cols=1600,cycles=(8,25,80),longest=None):
    """dB on log-spaced pitches, rows x cols. longest: the longest wavelet in seconds (its spread), by default set by the span, but never under 12 cycles, so low sounds in short clips keep their pitch"""
    x=np.asarray(x,'f4'); x=x-x.mean(); n0=len(x); span=n0/sr; longest=longest or np.clip(span/400,.004,.13); pad=min(n0-1,int(min(1.,span/4)*sr)); x=np.pad(x,pad,mode='reflect'); n=len(x); X=np.fft.rfft(x*1.,n); df=sr/n; F=np.geomspace(lo,min(hi,.5*sr),rows); O=np.zeros((rows,cols),'f4'); e=(pad+np.arange(cols+1)/cols*n0)/n
    for i,f in enumerate(F):
        S=sorted({round(float(max(f/c,1/(2*np.pi*max(longest,12/(2*np.pi*f))))),6) for c in cycles})
        for s in S:
            a,b=max(0,int((f-3.5*s)/df)),min(len(X),int((f+3.5*s)/df)+2); g=X[a:b]*np.exp(-.5*((np.arange(a,b)*df-f)/s)**2); L=int(2**np.ceil(np.log2(max(2*(b-a),cols)))); p=np.abs(np.fft.ifft(g,L))**2*(L/n)**2*2/s; C=np.r_[0,np.cumsum(p)]; q=np.interp(e*L,np.arange(L+1),C); O[i]+=10*np.log10(np.maximum(np.diff(q),0)/((e[1]-e[0])*L)+1e-20)/len(S)
    return F,(np.arange(cols)+.5)*span/cols,O
def picture(x,sr,lo,hi,rows=360,cols=1600,quiet=30,**k):
    """pitches, times, and a rows x cols picture from 0 to 1"""
    F,t,O=power(x,sr,lo,hi,rows,cols,**k); q=blur(np.percentile(O,quiet,axis=1),1.5,0); L=blur(blur(O-q[:,None],.7,0),.6,1); c=np.median(L); sd=1.4826*np.median(abs(L-c))+1e-6; top=max(np.percentile(L,99.6)-c,7.5*sd); return F,t,np.clip((L-c-.6*sd)/(top-.6*sd),0,1)**.8
def rgb(P): return LUT[(np.clip(P,0,1)*255).astype(int)][::-1]
def png(x,sr,lo,hi,rows=300,cols=1400,**k):
    """the picture as PNG bytes, low sounds at the bottom, equal height per octave"""
    import io; from PIL import Image
    b=io.BytesIO(); Image.fromarray(rgb(picture(x,sr,lo,hi,rows,cols,**k)[2])).quantize(256,dither=0).save(b,'PNG',optimize=True); return b.getvalue()

# ---- the sharpest close-up (22 December 2026, tested in best/trial.py): six wavelet lengths per pitch, and at every spot more trust in the lengths that gather the sound into the fewest points nearby.
# Knocks come out about three times narrower than with the mean of three lengths, and steady notes stay thin. For looking only.
WAVES=(2.5,5,10,20,40,80)
def bank(x,sr,F,cols,longest=.9,waves=WAVES,fastest=None):
    """decibels per wavelet length: lengths x pitches x cols, over all of x. fastest: widest band in Hz worth computing, for coarse columns"""
    from scipy import fft
    x=np.asarray(x,'f4'); n=len(x); X=fft.rfft(x-x.mean()); df=sr/n; O=np.empty((len(waves),len(F),cols),'f4'); u=np.arange(cols+1)/cols; fastest=fastest or 1e9
    for i,f in enumerate(F):
        old=None
        for k,c in enumerate(waves):
            s=float(min(max(f/c,1/(2*np.pi*longest)),max(fastest,1/(2*np.pi*longest))))
            if s==old: O[k,i]=O[k-1,i]; continue
            old=s; a,b=max(0,int((f-3.5*s)/df)),min(len(X),int((f+3.5*s)/df)+2); g=X[a:b]*np.exp(-.5*((np.arange(a,b)*df-f)/s)**2).astype('f4'); L=fft.next_fast_len(max(2*(b-a),2*cols)); z=fft.ifft(g,L); p=(z.real**2+z.imag**2)*((L/n)**2*2/s); C=np.r_[0,np.cumsum(p,dtype='f8')]; O[k,i]=10*np.log10(np.maximum(np.diff(np.interp(u*L,np.arange(L+1),C))/(L/cols),1e-20))
    return O
def box(a,r,c):
    def one(a,k,ax): a=np.moveaxis(a,ax,-1); C=np.cumsum(np.pad(a,[(0,0)]*(a.ndim-1)+[(k+1,k)],mode='edge'),-1,dtype='f8'); return np.moveaxis((C[...,2*k+1:]-C[...,:-2*k-1])/(2*k+1),-1,ax)
    return one(one(a,r,-2),c,-1)
def focus(D,dt,rows_per_octave,p=3.):
    """D: decibels above the quiet level of each length and pitch"""
    A=10**(np.clip(D,-40,90)/10); r=max(2,int(rows_per_octave*.12)); c=max(3,int(.12/dt)); K=box(A*A,r,c)/box(A,r,c)**2; W=(K/K.max(0,keepdims=True))**p; return ((W*10*np.log10(A)).sum(0)/W.sum(0)).astype('f4')
