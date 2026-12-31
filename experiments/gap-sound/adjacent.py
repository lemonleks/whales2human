"""Post-review check, see window-plan.md. Keep all peaks fixed."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import sys

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from measure import FS, audio, rows
from prepare import parent
from direction import C3, axis, estimate, interrupted
from score import load

WINDOWS = (-1,0,1)


def sensitivity(path,tables,reader,study):
    link, shared = parent(reader)
    shared.verify(tables,study)
    times = {(s[0],s[2],s[4]):s[6:8] for s in shared.roster(study)}
    original = rows(HERE/'angles.csv')
    decisions = {int(r['case']):r for r in rows(HERE/'insert.csv')}
    cases,probes,scores = load(HERE)
    by_file = defaultdict(list)
    for i,(r,p,q) in enumerate(zip(original,probes,scores,strict=True)):
        if r['hit']=='1':
            if q['transfer']['stage']!='4' or q['transfer']['peak']!=r['peak']:
                raise ValueError(i)
            c = cases[int(r['case'])]
            by_file['AMAR705.'+c['file705']+'.flac'].append((i+1,r,c))
    out = []
    for line in (HERE/'audio.sha256').read_text().splitlines():
        pin,name = line.split()
        file = path/name
        with file.open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=pin:
                raise ValueError('Wrong audio '+name)
        part = by_file[name]
        data = audio(file,[int(r['peak']) for _,r,_ in part])
        for i,r,c in part:
            g = axis(float(c['bearing']),float(c['height']))
            second,pos = divmod(int(r['peak']),FS)
            filtered = np.concatenate([data[second+j][1] for j in (-1,0,1)])
            fits = [estimate(filtered[FS+pos-24+k:FS+pos+72+k],g) for k in WINDOWS]
            expected = [float(r[k]) for k in ['rms','min_corr','norm','khz','angle']]
            np.testing.assert_allclose(expected,fits[1][:-1],rtol=0,atol=1e-6)
            if fits[1][-1]!=int(r['stage']):
                raise ValueError('Nominal decision changed')
            unlisted = r['listed']=='0' and not r['near_angle']
            out.append((i,r,c,unlisted,fits))
        del data
    if len(out)!=353:
        raise ValueError('Missing hits')
    for label in ['visible','gap','gap unlisted']:
        group = [v for v in out if v[1]['kind']==label.split()[0]
                 and ('unlisted' not in label or v[3])]
        print(label,len(group),'waveform hits')
        sets = [{i for i,_,_,_,fits in group if fits[j][-1]==5} for j in range(3)]
        for k,passed in zip(WINDOWS,sets):
            print(k,'passed / losses / gains',len(passed),len(sets[1]-passed),len(passed-sets[1]))
        print('passed all three',len(set.intersection(*sets)))
    print('gap cases accepted at least once, first failed step or pass')
    steps = ['residual','correlation','norm','frequency','angle','pass']
    for i,r,c,free,fits in sorted(out):
        if r['kind']=='gap' and any(f[-1]==5 for f in fits):
            print('case',r['case'],'prediction',i,'unlisted',free,*(steps[f[-1]] for f in fits))
        if not (r['kind']=='gap' and free and fits[1][-1]==5):
            continue
        print('  window offset, RMS residual, minimum correlation')
        for k,f in zip(WINDOWS,fits):
            print(' ',k,f'{f[0]:.6f}',f'{f[1]:.6f}')
        a,z = times[c['panel'],c['file705'],int(c['index'])]
        with duckdb.connect(config={'threads':1}) as db:
            stream = shared.streams(db,tables,shared.NEW,{c['file705']})[c['file705']][0]
        b = link.unit(float(c['bearing']),float(c['height']))
        train = stream.time[stream.unit@b>C3]
        flag = [interrupted(np.r_[train,(int(r['peak'])+k)/FS],a,z,float(c['period']))
                for k in range(-240,241)]
        if flag[240]!=int(decisions[int(r['case'])]['gap_strict']):
            raise ValueError('Check nominal insertion')
        print('  removed flags if assigned',len(flag)-sum(flag),'of',len(flag))


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    for arg in ('audio','tables','reader','study'):
        p.add_argument(arg,type=Path)
    args=p.parse_args()
    sensitivity(args.audio,args.tables,args.reader,args.study)
