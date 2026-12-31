"""Check the T-4683 predictions on AMAR705. Requires NumPy, SciPy and SoundFile."""
import argparse
from collections import defaultdict
import csv
from hashlib import file_digest
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
FS = 16000
HALF = 240
SOS = butter(4, (2000,7600), btype='bandpass', fs=FS, output='sos')
NAMES = ('transfer','early','late','reverse','plus15','minus15','pace')


def rows(file):
    with file.open(newline='') as f:
        return list(csv.DictReader(f))


def steering(bearing, height):
    tilt, direction = np.radians([1.7,125.])
    up = np.array([np.sin(tilt)*np.cos(direction), np.sin(tilt)*np.sin(direction), np.cos(tilt)])
    east = np.cross(up, [1.,0.,0.])
    east /= np.linalg.norm(east)
    other = np.cross(up, east)
    b,h = np.radians([bearing-90,height])
    x,y,z = np.cos(h)*(np.cos(b)*east + np.sin(b)*other) + np.sin(h)*up
    path = np.array([.504*z, .487*x, 0., .488*y])
    return (path-path.mean()) * (-FS/1500.)


def audio(path, centres):
    """Forward filter from sample zero. Keep only the seconds needed by the tests."""
    keep = {s//FS+k for s in centres for k in (-1,0,1)}
    buffers = {}
    with sf.SoundFile(path) as f:
        if f.channels!=4 or f.samplerate!=FS or f.format!='FLAC':
            raise ValueError('Check headers '+path.name)
        if not keep:
            return buffers
        if min(keep)<0 or (max(keep)+1)*FS > len(f):
            raise ValueError('Insufficient edge coverage')
        z = np.zeros((len(SOS),2,4))
        for start in range(0,max(keep)+1,10):
            block = f.read(10*FS,dtype='int32').astype(float) / (2.**31)
            filt,z = sosfilt(SOS,block,axis=0,zi=z)
            for j in range(10):
                if start+j in keep:
                    piece = slice(j*FS,(j+1)*FS)
                    buffers[start+j] = (block[piece].copy(), filt[piece].copy())
    return buffers


def wave(raw, filtered, reference, mid, delta):
    """Peak centre chosen on microphones 1 to 3. Check channel 4 there."""
    # Include samples needed by the eight-point search and the 32-point test.
    start, end = mid-HALF-12, mid+HALF+20
    whole = np.floor(delta).astype(int)
    frac = delta-whole
    i = np.arange(start,end)[:,None] + whole
    y = (1-frac)*filtered[i,np.arange(4)] + frac*filtered[i+1,np.arange(4)]
    first_three = y[:,:3].sum(axis=1)
    energy = np.convolve(first_three**2 / 3, np.ones(8)/8, mode='valid')
    centres = energy[8:8+2*HALF+1]
    j = int(np.argmax(centres))
    peak = mid-HALF+j
    power = centres[j]/reference if reference>0 else 0.
    segment = y[j:j+32]
    norms = np.linalg.norm(segment,axis=0)
    def correlation(x,z):
        scale = np.linalg.norm(x)*np.linalg.norm(z)
        return float(x @ z)/scale if scale else -1.
    m = min(correlation(segment[:,s],segment[:,t]) for s,t in [(0,1),(0,2),(1,2)])
    four = correlation(segment[:,3],segment[:,:3].sum(axis=1))
    clipped = int(np.max(np.abs(raw[peak-32:peak+32]))>=.999)
    passed = (power>=4., m>=.35 and min(norms[:3])>0, four>=.50, not clipped)
    stage = sum(int(all(passed[:k+1])) for k in range(len(passed)))
    return peak, power, m, four, clipped, stage


def evaluate(buffers, centre, delta):
    second, within = divmod(centre, FS)
    raw, filtered = (np.concatenate([buffers[second+j][k] for j in (-1,0,1)]) for k in (0,1))
    reference = np.median((buffers[second][1][:,:3]**2).reshape(-1,8,3).mean(axis=(1,2)))
    at, *metrics = wave(raw,filtered,reference,FS+within,delta)
    return centre+(at-FS-within), *metrics


def trials(p,case):
    mid = int(p['sample'])
    b, h = float(case['bearing']),float(case['height'])
    u = steering(b,h)
    for name, pos, move in zip(NAMES[:6], [mid,mid-1920,mid+1920,mid,mid,mid],
                               [u,u,u,-u,steering(b+15,h),steering(b-15,h)]):
        yield name, pos, move
    if p['kind']=='gap':
        yield 'pace', int(p['rhythm']), u


def run(folder, source, output):
    cases = {r['case']:r for r in rows(source/'cases.csv')}
    names = {name:digest for digest,name in (l.split() for l in (HERE/'audio.sha256').read_text().splitlines())}
    if len(cases)!=40 or len(names)!=35 or set(names)!={'AMAR705.'+r['file705']+'.flac' for r in cases.values()}:
        raise ValueError('Wrong set of gaps or recordings')
    predictions = rows(source/'probes.csv')
    if sum(r['kind']=='gap' for r in predictions)!=65 or sum(r['kind']=='visible' for r in predictions)!=307:
        raise ValueError('Rebuild prediction roster')
    by_file = defaultdict(list)
    for number, p in enumerate(predictions,1):
        case = cases[p['case']]
        by_file['AMAR705.'+case['file705']+'.flac'].append((number,p,case))
    scores = []
    for k,(name,digest) in enumerate(sorted(names.items()),1):
        path = folder/name
        with path.open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=digest:
                raise ValueError('Unexpected archive file '+name)
        items = by_file[name]
        centres = {t for _,p,c in items for _,t,_ in trials(p,c)}
        buffers = audio(path,centres)
        for i,p,case in items:
            for method,pos,direction in trials(p,case):
                peak, ratio, c3, c4, clip, stage = evaluate(buffers,pos,direction)
                scores.append((i,method,pos,peak,f'{ratio:.7f}',f'{c3:.8f}',f'{c4:.8f}',clip,stage))
        del buffers
        print(k, name, len(items), 'predictions', flush=True)
    scores.sort(key=lambda r:(r[0],NAMES.index(r[1])))
    with output.open('w', newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('prediction method centre peak ratio weakest_pair fourth clipped stage'.split())
        w.writerows(scores)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('audio',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--source',type=Path,default=HERE)
    a = p.parse_args()
    run(a.audio,a.source,a.output)
