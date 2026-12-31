"""T-5118 follow-up. Supply the two frozen D2 readers with shuffled waveforms only."""
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path
import os
import sys
import time

import study
import scenes
import numpy as np
import scipy

KEY = {'dev': 73164201, 'test': 96273141}
LAGS = (4, 8)
OTHER = np.array([0,41,93,140,200])
CONTROL = np.r_[0:6,26:30]
assert len({k+j for k in (*KEY.values(), *scenes.SEED.values()) for j in range(6)}) == 24


def nearest(t, centers):
    return np.abs(t[..., None] - centers).argmin(axis=-1)


def edited_backgrounds(noise, intact, centers, pulse):
    """Check each repair against an independent placement of the four remaining pulses."""
    off, wave = pulse
    for drop,c in enumerate(centers):
        result = intact.copy()
        result[:,c-24:c+25] = noise[:,c-24:c+25]
        other = noise.copy()
        for k,pos in enumerate(centers):
            if k == drop:
                continue
            for ch in range(4):
                t = pos + off[ch]
                other[ch,t-18:t+19] += wave[k,ch]
        assert np.array_equal(other,result)
        assert np.max(np.abs(intact-result))>0
        yield result


def make(split,i):
    # Register a separate key locally without modifying the original streams.
    tag = 'nearest-'+split
    scenes.SEED[tag] = KEY[split]
    bg,pulse,truth,rng = scenes.background(tag,i)
    gen = np.random.default_rng([KEY[split]+4,i])
    gen.integers(64,129)
    other = scenes.waves(scenes.parameters(gen,int(gen.integers(2))))
    t0 = int(truth[0,0,0])
    edited = []
    for lag in LAGS:
        centers = t0 + 16*(lag+OTHER)
        intact = bg[scenes.LAG.index(lag)]
        edited.append((centers,intact,list(edited_backgrounds(bg[0],intact,centers,other))))

    windows = []
    keys = []
    def append(d,l,a,w,indices):
        for r in indices:
            windows.append(w[r])
            keys.append((d,l,a,r))

    for d,clock in enumerate(truth):
        solo = scenes.windows(bg[0],pulse,clock,split=='dev')
        append(d,0,0,solo,range(30))
        for l,(centers,intact,edits) in enumerate(edited):
            choose = nearest(clock[:4],centers)
            if d==2:
                assert (choose[2:,3:]==[3,4]).all()
            full = scenes.windows(intact,pulse,clock,split=='dev')
            append(d,l,1,full,range(30))
            for k,change in enumerate(edits):
                w = scenes.windows(change,pulse,clock,split=='dev')
                # Outside that one competitor support even the target samples are identical.
                c = centers[k]
                assert np.array_equal(w[:,:,:c-24],full[:,:,:c-24])
                assert np.array_equal(w[:,:,c+25:],full[:,:,c+25:])
                assert np.array_equal(w[:,:,c-24:c+25],solo[:,:,c-24:c+25])
                ids = np.r_[CONTROL,6+np.flatnonzero(choose.ravel()==k)]
                append(d,l,2+k,w,ids)
    assert len(set(keys))==len(keys)==690
    return np.stack(windows),np.array(keys),truth,rng


def measure(job):
    split,i = job
    raw,keys,clock,rng = make(split,i)
    result = {}
    perm = rng.permutation(len(raw))
    for ix in np.array_split(perm,23):
        batch = study.measure(raw[ix])
        index = tuple(keys[ix].T)
        for k in ('label','span','time','adapt','why'):
            v = batch[k]
            if k not in result:
                result[k] = np.full((3,2,7,30)+v.shape[1:],-2,dtype=v.dtype)
            result[k][index] = v
    if split=='dev':
        # Re-read a shuffled batch one window at a time.
        for r in perm[:30]:
            single = study.measure(raw[[r]])
            for name in result:
                assert np.array_equal(result[name][tuple(keys[r])],single[name][0])
    assert (result['label']!=-2).sum()==690
    for a in result.values():
        a[:,1,0] = a[:,0,0]   # only one physical solo control
    assert (result['label']!=-2).sum()==780
    assert np.array_equal(result['label']>=0,result['why']==0)
    result['truth'] = clock.astype('i2')
    return result


def lock():
    return study.inputs()+''.join(sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n'
                                  for p in ('near.py','nearest-plan.md'))


def run(split):
    frozen = lock()
    print(sys.version, 'numpy',np.__version__,'scipy',scipy.__version__,flush=True)
    if split=='dev':
        study.unit()
        assert nearest(np.array([0,20,21,30,40,50,51,70]),np.array([10,30,70])).tolist()==[0,0,1,1,1,1,2,2]
    else:
        assert Path('near-dev.sha256').read_text()==frozen
    start = time.monotonic()
    n = scenes.N[split]
    records = []
    with Pool(min(5,os.cpu_count() or 1)) as workers:
        for i,r in enumerate(workers.imap(measure,[(split,j) for j in range(n)]),1):
            records.append(r)
            if i%50==0 or i==n:
                print(split,i,690*i,'windows agreed in',round(time.monotonic()-start,1),'s',flush=True)
    assert lock()==frozen and len(records)==n
    data = {k:np.stack([r[k] for r in records]) for k in records[0]}
    eligible = data.pop('adapt')>=0
    eligible[:,:,1,0] = False
    print('Eligible timing and assignment checks',int(eligible.sum()))
    np.savez_compressed('near-'+split+'.npz',**data)
    if split=='dev':
        Path('near-dev.sha256').write_text(frozen)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in KEY:
        raise SystemExit('Run python -B near.py dev then python -B near.py test')
    run(sys.argv[1])
