"""S4955M waveform model, fixed lag sweep, no echoes."""
import numpy as np
from scipy.signal import lfilter

GAPS = np.array([[35,45,55,65],[65,55,45,35],[42,48,52,58],[58,52,48,42]])
FORMS = np.concatenate((GAPS,GAPS[:,[0,2,1,3]]))
K = np.arange(4)
U = np.arange(-18,19)


def parameters(rng, index):
    r = rng.uniform
    delay = K*r(.65,1.35)
    freq,width,gain = r(2950,3820),r(2.6,4.4),r(.78,1.22,4)
    scale = r(1.7,2.7) if index%2==0 else r(3.4,5.)
    phase = r(-.8,.8,5)
    amp = scale*r(.85,1.15,5)
    return delay,freq,width,gain,phase,amp

def waves(params):
    delay,freq,width,gain,phase,amp = params
    off = np.rint(delay).astype(int)
    z = U+off[:,None]-delay[:,None]
    env = np.exp(-.5*(z/(width))**2)
    arg = 2*np.pi*freq*z/16000+.012*z*z
    wave = amp[:,None,None]*gain[None,:,None]*env*np.cos(arg+phase[:,None,None])
    return off, wave


SEED = {'dev':62470531, 'test':91384761}
N = {'dev':12, 'test':500}
MS = (198,200,202)
LAG = tuple(range(-1,11))  # -1 means no second source


def add(x, centers, pulse):
    off, wave = pulse
    ix = centers[:,None,None]+off[None,:,None]+U
    assert ix.min() >= 512 and ix.max() < 4096
    x[K[None,:,None],ix] += wave


def background(split,i):
    noise,signal,shift,clamp,second,shuffle = (
        np.random.Generator(np.random.PCG64([SEED[split]+j,i])) for j in range(6))
    r = noise.uniform
    sd,a = r(.85,1.15),r(.12,.45)
    x = lfilter([np.sqrt(1-a*a)],[1.,-a],noise.standard_normal((4,4096)),axis=1)
    x += r(.06,.27)*np.sin(r(.1,.45)*np.arange(4096)+r(-3,3,(4,1)))
    x *= sd
    start = min(signal.integers(620,681),4071-3200-int(clamp.integers(62,248)))
    pulse = waves(parameters(signal,i))
    jitter = shift.integers(-16,17,size=3)
    second.integers(64,129)
    other = waves(parameters(second,int(second.integers(2))))
    base = [x.copy() for lag in LAG]
    offsets = 16*np.array([0,41,93,140,200])
    for lag,bg in zip(LAG[1:],base[1:]):
        add(bg,start+16*lag+offsets,other)
        assert np.array_equal(bg[:,:512],x[:,:512])
        # Moving the competitor translates exactly the same injected samples.
        delta = bg-x
        np.testing.assert_allclose(delta,np.roll(base[1]-x,16*lag,axis=1),rtol=0,atol=5e-14)
    truth = np.full((3,8,5),start,dtype=int)
    for d,ms in enumerate(MS):
        truth[d,:,1:] += np.rint(FORMS.cumsum(1)*16*ms/200).astype(int)
        truth[d,:,1:4] += jitter
        assert np.all(truth[d,:,4]-start==16*ms) and np.diff(truth[d]).min()>49
    return base,pulse,truth,shuffle


def windows(bg,pulse,times,check=False):
    raw = np.empty((30,4,4096),np.float32)
    raw[0] = raw[1] = bg
    for row,t in zip((2,3,4,5,26,27,28,29),times):
        mixed = bg.copy()
        add(mixed,t,pulse)
        raw[row] = mixed
    for t in times[0,[0,4]]:
        raw[1,:,t-24:t+25] = raw[2,:,t-24:t+25]
    for f in range(4):
        for k,t in enumerate(times[f]):
            row = 6+5*f+k
            raw[row] = raw[2+f]
            raw[row,:,t-24:t+25] = raw[0,:,t-24:t+25]
            if check:
                restored = raw[0].copy()
                for j,u in enumerate(times[f]):
                    if j!=k:
                        restored[:,u-24:u+25] = raw[2+f,:,u-24:u+25]
                assert np.array_equal(restored,raw[row])
    assert (raw[:,:,:512]==raw[0,:,:512]).all()
    return raw

