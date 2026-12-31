"""T-5118. Compare two single-pulse removals on the same new synthetic backgrounds."""
from pathlib import Path
from hashlib import sha256
from multiprocessing import Pool
import os
import sys
import time

import near
import scenes
import study
import numpy as np
import scipy

KEY = {'dev':68430711, 'test':82756931}
assert len({k+j for k in (*KEY.values(), *near.KEY.values(), *scenes.SEED.values())
            for j in range(6)})==36
# First six original controls and targets, two omissions per form, then swaps.
ROWS = np.r_[0:6,9,10,14,15,19,20,24,25,26:30]
ALL = np.arange(18)
SLOT = np.array([4,5]*4)


def make(split,i):
    tag = 'third-'+split
    scenes.SEED[tag] = KEY[split]
    bg,target,truth,shuffle = scenes.background(tag,i)
    gen = np.random.default_rng([KEY[split]+4,i])
    gen.integers(64,129)
    other = scenes.waves(scenes.parameters(gen,int(gen.integers(2))))
    frames,keys = [],[]
    def collect(d,l,arm,w,rows):
        keys.extend((d,l,arm,r) for r in rows)
        frames.append(w[rows])

    edits = []
    for lag in near.LAGS:
        centers = truth[0,0,0]+16*(near.OTHER+lag)
        intact = bg[scenes.LAG.index(lag)]
        # Reconstruct each edited background independently using four retained pulses.
        changed = list(near.edited_backgrounds(bg[0],intact,centers,other))
        edits.append((centers,intact,changed))
    for d,clock in enumerate(truth):
        def draw(noise):
            return scenes.windows(noise,target,clock,split=='dev')[ROWS]
        solo = draw(bg[0])
        collect(d,0,0,solo,ALL)
        assert np.array_equal(clock[:4,3:],clock[4:,3:])
        for l,(centers,intact,changed) in enumerate(edits):
            closest = near.nearest(clock[:,3:],centers)
            assert np.all(closest==[3,4])
            full = draw(intact)
            collect(d,l,1,full,ALL)
            for pulse in (3,4,5):
                c = centers[pulse-1]
                w = draw(changed[pulse-1])
                assert np.array_equal(w[:,:,:c-24],full[:,:,:c-24])
                assert np.array_equal(w[:,:,c+25:],full[:,:,c+25:])
                assert np.array_equal(w[:,:,c-24:c+25],solo[:,:,c-24:c+25])
                rows = ALL if pulse==3 else np.r_[0:6,6+np.flatnonzero(SLOT==pulse),14:18]
                collect(d,l,pulse-1,w,rows)
    assert len(keys)==len(set(keys))==438
    return np.concatenate(frames),np.array(keys),truth,shuffle


def measure(job):
    split,i = job
    raw,keys,truth,rng = make(split,i)
    order = rng.permutation(len(raw))
    result = {}
    for idx in np.array_split(order,15):
        answers = study.measure(raw[idx])
        for field in ('label','span','time','adapt','why'):
            v = answers[field]
            if field not in result:
                result[field] = np.full((3,2,5,18)+v.shape[1:],-2,dtype=v.dtype)
            result[field][tuple(keys[idx].T)] = v
    if split=='dev':
        for j in order[:30]:
            one = study.measure(raw[[j]])
            for field in result:
                assert np.array_equal(one[field][0],result[field][tuple(keys[j])])
    assert (result['label']!=-2).sum()==438
    eligible = int((result.pop('adapt')>=0).sum())
    for arr in result.values():
        arr[:,1,0] = arr[:,0,0]  # single solo reference shared by both lags
    assert (result['label']!=-2).sum()==492
    assert np.array_equal(result['label']>=0,result['why']==0)
    result['truth'] = truth.astype('i2')
    return result,eligible


def inputs():
    return near.lock()+''.join(sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n'
                              for p in ('third-plan.md','third.py'))


def run(split):
    frozen = inputs()
    print(sys.version,'numpy',np.__version__,'scipy',scipy.__version__,flush=True)
    file = Path('third-dev.sha256')
    if split=='dev':
        study.unit()
        assert near.nearest(np.array([1,2,3,6]),np.array([0,4,8])).tolist()==[0,0,1,1]
    else:
        assert file.read_text()==frozen
    n = scenes.N[split]
    records = []
    checked = 0
    start = time.monotonic()
    with Pool(min(5,os.cpu_count() or 1)) as workers:
        for i,(r,count) in enumerate(workers.imap(measure,[(split,j) for j in range(n)]),1):
            records.append(r)
            checked += count
            if i%50==0 or i==n:
                print(i,'backgrounds',438*i,'windows agreed in',round(time.monotonic()-start,1),'s',flush=True)
    assert len(records)==n and inputs()==frozen
    data = {k:np.stack([r[k] for r in records]) for k in records[0]}
    print('Eligible timing and assignment checks',checked)
    np.savez_compressed('third-'+split+'.npz',**data)
    if split=='dev':
        file.write_text(frozen)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in KEY:
        raise SystemExit('Run python -B third.py dev then python -B third.py test')
    run(sys.argv[1])
