"""Portable recount of the extra directional check (standard library)."""
from argparse import ArgumentParser
from collections import Counter
import csv
from pathlib import Path
from statistics import median


def read(folder,name):
    with (folder/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def describe(name, group):
    detected = [r for r in group if r['hit']=='1']
    print(name,len(group),'predictions, hits',len(detected))
    print('  hits passing residual / correlation / length / frequency / angle',
          *(sum(int(r['stage'])>=i for r in detected) for i in range(1,6)))
    nearest = [r for r in detected if r['near_angle']]
    print('  within 1 ms of any listed mark / inside 3 degrees / also low / also not echo',
          len(nearest),sum(r['near_in']=='1' for r in nearest),
          sum(r['near_in']==r['near_low']=='1' for r in nearest),
          sum(r['near_in']==r['near_low']=='1' and r['near_echo']=='0' for r in nearest))
    clean = [float(r['angle']) for r in detected if int(r['stage'])>=4]
    if clean:
        print('  among hits passing through frequency, median angle in degrees',f'{median(clean):.3f}')


def report(folder):
    cases, paths, edits = [read(folder,n) for n in ('cases','angles','insert')]
    keys = {r['case'] for r in cases}
    if (len(keys)!=40 or len(edits)!=40 or {r['case'] for r in edits}!=keys
            or [int(r['prediction']) for r in paths]!=list(range(1,373))):
        raise ValueError('Incomplete release')
    clock = {r['case']:r for r in cases}
    wide, narrow = Counter(),Counter()
    for r in paths:
        if r['kind']=='gap' and r['hit']=='1':
            wide[r['case']] += 1
            if r['stage']=='5' and r['listed']=='0' and not r['near_angle']:
                narrow[r['case']] += 1
    for r in edits:
        for label,counts in [('broad',wide),('strict',narrow)]:
            if (int(r[label])!=counts[r['case']] or
                    (r[label]=='0' and r['gap_'+label]!='1')):
                raise ValueError(('Inconsistent gap',r['case']))
    inside = [r for r in paths if r['kind']=='gap']
    describe('Earlier visible',[r for r in paths if r['kind']=='visible'])
    describe('Gaps',inside)
    describe('Gaps, no listed mark near prediction',[r for r in inside if r['listed']=='0'])
    for label,counts in [('broad',wide),('strict',narrow)]:
        gone = [r['case'] for r in edits if r['gap_'+label]=='0']
        print(label,'marks / gaps with insertion / flags removed of 40',
              sum(counts.values()),len(counts),len(gone))
        print('  flags removed at cases',*gone)
        print('  dates with flag removed',*sorted({clock[x]['day'] for x in gone}))
    for case in cases:
        if case['panel']=='coda':
            r, = [x for x in edits if x['case']==case['case']]
            print('coda line',case['index'],'flag left broad / strict',r['gap_broad'],r['gap_strict'])
            for x in inside:
                if x['case']==case['case']:
                    print('  peak',x['peak'],'angle to nearest mark and new fit, degrees',
                          x['near_angle'] or '-',x['angle'],'stage',x['stage'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',type=Path,default=Path(__file__).resolve().parent)
    report(p.parse_args().folder)
