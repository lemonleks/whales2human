"""Measure directions in disjoint audio bins, without completed track labels."""
from pathlib import Path
import os
import sys

os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / 'adeon'))
import lander
from inputs import path, read, roster, verified

CAP = np.cos(np.deg2rad(6))
FS = 16000


def unit(v):
    return v/np.linalg.norm(v)


def detect(f, start):
    f.seek(round(start*FS))
    x = f.read(15*FS, dtype='float32')
    assert x.shape == (15*FS, 4)
    d = lander.usable(lander.detect(x.T.copy())[0])
    norm = np.linalg.norm(d[:, 2:5], axis=1)
    keep = (norm >= .7) & (norm <= 1.3) & (d[:, 8] < 4.6)
    return d[keep, 0], d[keep, 2:5]/norm[keep, None]


def eligible(angle, lower, upper):
    # Include endpoints despite roundoff in the unit-vector angle.
    return (lower-1e-12 <= angle) & (angle <= upper+1e-12)


def step(data, a, center, lower, upper):
    t, v = data
    if center is None:
        angles = np.rad2deg(np.arccos(np.clip(v@a, -1, 1)))
        candidates = v[eligible(angles, lower, upper)]
        if not len(candidates):
            return
        counts = (candidates@v.T >= CAP).sum(axis=1)
        center = candidates[counts.argmax()]
    mask = v@center >= CAP
    if mask.sum() < 5 or np.ptp(t[mask]) < 5:
        return
    u = unit(v[mask].sum(axis=0))
    angle = np.rad2deg(np.arccos(np.clip(u@a, -1, 1)))
    # Count near-synchronous A marks in either order, before issue only.
    ta = t[v@a >= CAP]
    paired = (abs(t[mask, None]-ta) <= .4).any(axis=1).sum()
    return u, float(angle), int(mask.sum()), int(paired)


def evaluate(f, r):
    s = float(r['second_in_recording'])
    issue = s+float(r['lasts_s'])+10
    a = unit(-lander.VERT.T@np.array([float(r[f'late{k}_us']) for k in range(1, 5)]))
    pre = [detect(f, s-15*k) for k in range(1, 5)]
    post = None
    for limit, upper in ((20, 160), (40, 160)):
        centers = []
        for data in pre:
            out = step(data, a, centers[-1][0] if centers else None, limit, upper)
            if not out or not eligible(out[1], limit, upper):
                break
            centers.append(out)
        if len(centers) != 4:
            yield limit, 'pre'+str(len(centers)), None
            continue
        if round((issue+30)*FS) > len(f):
            yield limit, 'edge', None
            continue
        if post is None:
            post = [detect(f, issue), detect(f, issue+15)]
        centers.reverse()
        for data in post:
            out = step(data, a, centers[-1][0], limit, upper)
            if not out:
                break
            centers.append(out)
        if len(centers) != 6:
            yield limit, 'post'+str(len(centers)-4), None
            continue
        _, z, n, paired = zip(*centers)
        drift = z[3]-z[2]
        gain = z[3]+drift*(issue+30-s)/15-z[5]
        before = z[1]+2*(z[1]-z[0])-z[3]
        yield limit, 'graded', dict(name=r['buzz'], day=r['buzz'].split('_')[1][:8],
            site='J' if 'Jordan' in r['place'] else 'S', label=r['reader_one'],
            sep=z[3], drift=drift, level=float(r['db_over_noise']), gain=gain,
            before=before, change=z[3]-z[5], fraction=sum(paired[:4])/sum(n[:4]),
            angles=z, counts=n)


def measure(root):
    files = {r['recording']: r for r in read('recordings')}
    seen = set()
    for r in roster():
        if not r['lasts_s'] or not r['db_over_noise']:
            continue
        url = r['recording']
        p = path(root, url)
        if url not in seen:
            assert verified(p, files[url]), p.name
            seen.add(url)
        with sf.SoundFile(p) as f:
            assert f.samplerate == FS and f.channels == 4
            if round(float(r['second_in_recording'])*FS) > len(f):
                raise ValueError(r['buzz'])
            for limit, status, row in evaluate(f, r):
                yield r['buzz'], r['reader_one'], limit, status, row


if __name__ == '__main__':
    import json
    for result in measure(Path(sys.argv[1])):
        print(json.dumps(result), flush=True)
