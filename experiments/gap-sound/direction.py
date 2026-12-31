"""Post hoc check of steering, listing and gap flags. See direction-plan.md."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from itertools import combinations
from hashlib import file_digest
from pathlib import Path
import sys

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from measure import FS, audio
from prepare import parent
from score import load

# 705 channel order, with hydrophone 3 at the origin.
POS = np.array([[0.,0.,.504],[.487,0.,0.],[0.,0.,0.],[0.,.488,0.]])
I, J = np.array(list(combinations(range(4),2))).T
MODEL = -(POS[J]-POS[I])*FS/1500.
INVERSE = np.linalg.pinv(MODEL)
GRID = np.arange(-16,17)/16.
FREQ = np.fft.rfftfreq(256)
W = np.full(129,2.)
W[[0,-1]] = 1
C3 = np.cos(np.deg2rad(3.))+1e-9


def axis(b,h):
    tilt, phi, az, el = np.deg2rad([1.7,125,b-90,h])
    vertical = np.array([np.sin(tilt)*np.cos(phi),np.sin(tilt)*np.sin(phi),np.cos(tilt)])
    e = np.cross(vertical,[1.,0.,0.])
    e /= np.linalg.norm(e)
    f = np.cross(vertical,e)
    return np.cos(el)*(np.cos(az)*e+np.sin(az)*f)+np.sin(el)*vertical


def angle(dot):
    return np.degrees(np.arccos(np.clip(dot,-1.,1.)))


def estimate(window,g):
    # Unsteered delays. Following the sign and interpolation of lander.detect.
    y = window.T*np.hanning(96)
    spec = np.fft.rfft(y,256,axis=1)
    cross = spec[J]*np.conj(spec[I])
    coarse = np.fft.irfft(cross,256,axis=1)[:,np.arange(-9,10)%256].argmax(axis=1)-9
    fine = (cross*W*np.exp(2j*np.pi*coarse[:,None]*FREQ)) @ np.exp(2j*np.pi*FREQ[:,None]*GRID)
    score = fine.real/256.
    k = score.argmax(axis=1)
    j = np.clip(k,1,len(GRID)-2)
    key = np.arange(6)
    left,mid,right = [score[key,j+offset] for offset in (-1,0,1)]
    denom = left-2*mid+right
    extra = np.divide(.5*(left-right),denom,out=np.zeros(6),where=denom!=0)
    lag = coarse + GRID[j] + extra.clip(-.5,.5)/16
    norms = np.linalg.norm(y,axis=1)
    if min(norms)<=0:
        raise ValueError('Empty microphone window')
    lowest = np.min(score[key,k]/(norms[I]*norms[J]))
    u = INVERSE @ lag
    norm = np.linalg.norm(u)
    residual = np.sqrt(np.mean((MODEL @ u-lag)**2))
    freq = FREQ*FS/1000.
    band = (freq>=2)&(freq<=7.6)
    power = (np.abs(spec[:,band])**2).sum(axis=0)
    khz = (power@freq[band])/power.sum()
    dot = (u@g)/norm if norm else -1.
    tests = [residual<.5, lowest>.4, .88<norm<1.12, khz<4.6, dot>C3]
    stage = next((i for i,t in enumerate(tests) if not t),5)
    return residual,lowest,norm,khz,angle(dot),stage


def interrupted(times,a,z,m):
    # Reapply the parent rule to recombined *unthinned* marks.
    q = np.sort(times)
    q = q[(q>=a-15)&(q<z+17)]
    q = q[np.diff(q,prepend=-10.)>.120]
    start = max(0,int(q.searchsorted(a))-1)
    gaps = np.diff(np.r_[q[start:],np.inf])
    return int(np.any((gaps>=max(4,3*m)) & (q[start:]<=z+4)))


def nearest(t,v,khz,echo,peak,original):
    diff = np.abs(t-peak/FS)
    j = diff.argmin()
    if diff[j]>.001:
        return '', '', '', ''
    cosine = v[j] @ original
    return f'{angle(cosine):.5f}',int(cosine>C3),int(khz[j]<4.6),int(echo[j])


def run(reader, tables, study, folder, output):
    link, shared = parent(reader)
    shared.verify(tables,study)
    cases, probes, scores = load(HERE)
    stamps = {(r[0],r[2],r[4]):r[6:8] for r in shared.roster(study)}
    selections = defaultdict(list)
    for i,p in enumerate(probes):
        selections[int(p['case'])].append(i)
    files = defaultdict(list)
    for k,c in cases.items():
        files[c['file705']].append(k)
    pins = {name:sha for sha,name in (line.split() for line in (HERE/'audio.sha256').read_text().splitlines())}
    path = tables/'BLE2019-705.parquet'
    out,changes = [],[]
    with duckdb.connect(config={'threads':1,'memory_limit':'350MB'}) as db:
        for file,keys in sorted(files.items()):
            src = folder/('AMAR705.'+file+'.flac')
            with src.open('rb') as f:
                if file_digest(f,'sha256').hexdigest()!=pins[src.name]:
                    raise ValueError('Wrong audio '+src.name)
            peaks = [int(scores[i]['transfer']['peak']) for k in keys for i in selections[k]]
            buffers = audio(src,peaks)
            rows = db.execute('select second::double,bearing::double,height::double,khz::double,echo '
                              'from read_parquet(?) where recording=? order by second',[str(path),file]).fetchall()
            t,b,h,freq,echo = np.array(rows).T
            v = link.unit(b,h)
            for k in keys:
                c = cases[k]
                a,z = stamps[c['panel'],file,int(c['index'])]
                bearing,height = float(c['bearing']),float(c['height'])
                u = axis(bearing,height)
                g = link.unit(bearing,height)
                original = t[(echo==0)&(freq<4.6)&(v@g>C3)]
                m = float(c['period'])
                if not interrupted(original,a,z,m):
                    raise ValueError('Check original gap')
                broad, strict = [], []
                for i in selections[k]:
                    p, r = probes[i],scores[i]['transfer']
                    peak = int(r['peak'])
                    second, at = divmod(peak,FS)
                    sound = np.concatenate([buffers[second+j][1] for j in (-1,0,1)])
                    result = estimate(sound[FS+at-24:FS+at+72],u)
                    proximity = nearest(t,v,freq,echo,peak,g)
                    passed = int(r['stage'])==4
                    out.append([i+1,k,p['kind'],peak,int(passed),p['listed'],*proximity,
                                *(f'{value:.8f}' for value in result[:-1]),result[-1]])
                    if p['kind']=='gap' and passed:
                        broad.append(peak/FS)
                        if result[-1]==5 and p['listed']=='0' and proximity[0]=='':
                            strict.append(peak/FS)
                changes.append([k,len(broad),len(strict),interrupted(np.r_[original,broad],a,z,m),
                                interrupted(np.r_[original,strict],a,z,m)])
            del buffers
    output.mkdir(exist_ok=True,parents=True)
    for name,head,data in [
        ('angles','prediction case kind peak hit listed near_angle near_in near_low near_echo rms min_corr norm khz angle stage',out),
        ('insert','case broad strict gap_broad gap_strict',changes)]:
        with (output/(name+'.csv')).open('w',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(head.split())
            w.writerows(sorted(data))


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    for name in ('reader','tables','study','audio','output'):
        p.add_argument(name,type=Path)
    a = p.parse_args()
    run(a.reader,a.tables,a.study,a.audio,a.output)
