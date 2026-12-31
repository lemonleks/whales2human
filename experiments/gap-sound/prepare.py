"""Recreate the fixed 40-gap list and candidate centres. See T-4683 plan.md."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FS = 16000


def parent(folder):
    # Use the four T-4679 files in the specified versions. No downloads.
    for line in (HERE/'project-files.lock').read_text().splitlines():
        digest, name = line.split()
        file = (ROOT if name.startswith('experiments/') else folder)/name
        with file.open('rb') as f:
            if file_digest(f, 'sha256').hexdigest()!=digest:
                raise ValueError('Check '+name)
    sys.path.insert(0,str(folder.resolve()))
    import link
    import replay
    replay.ROOT = ROOT
    replay.MINUTES = ROOT/'experiments/whale-minutes'
    return link, replay


def targets(link, replay, reader, tables, study):
    replay.verify(tables,study)
    selected = defaultdict(list)
    for r in replay.read(reader/'links.csv'):
        if (r['echoes'], r['state'], r['gap'])==('0','linked','1'):
            key = r['panel'], r['file705'], r['file384'], int(r['index'])
            selected[key].append(r)
    names = {k[1] for k in selected}
    if len(names)!=35 or sum(map(len,selected.values()))!=40:
        raise ValueError('Unexpected gap panel')
    with duckdb.connect(config={'threads':1,'memory_limit':'500MB'}) as db:
        p = replay.streams(db, tables, replay.NEW, names)
        q = replay.streams(db, tables, replay.OLD, {k[2] for k in selected})
        every = defaultdict(list)
        for name,t in db.execute('select recording,second::double from read_parquet(?) '
                                 'where recording in (select unnest(?)) order by recording,second',
                                 [str(tables/(replay.NEW+'.parquet')),sorted(names)]).fetchall():
            every[name].append(t)
    for info in replay.roster(study):
        panel,day,new,old,index,dt,a,z,caller,_ = info
        key = panel,new,old,index
        if key not in selected:
            continue
        x,raw = p[new][0],q[old][0]
        y = link.Marks(raw.time+dt, raw.unit)
        fits = link.fit(x,y,a,caller)
        for r in selected.pop(key):
            slot = int(r['slot'])
            g,m,state,fit = fits[slot-1]
            if state!='linked' or abs(fit[1]-float(r['lag']))>5.01e-9:
                raise ValueError('Original link not recovered')
            h,d,_,_ = fit
            s = link.gap(x,a,z,g,m)
            if s is None:
                raise ValueError('Original gap not recovered')
            b,e = link.angles(g)
            row = [panel,day,new,old,index,slot,format(s,'.12f'),format(b,'.12f'),
                   format(e,'.12f'),format(m,'.12f'),format(d,'.12f')]
            blank = y.block(s+d,s+d+4).cone(h)-d
            if np.sum(blank>=s+.12)!=int(r['at384_n']):
                raise ValueError('Check gap tally')
            grid = [s+k*m for k in range(1,20) if .16<=k*m<3.84]
            earlier = x.block(a-34,a-19).cone(g)
            moved = y.block(a-34+d,a-19+d).cone(h)-d
            all705 = np.array(every[new])
            probes = []
            for kind, times, lo, hi in [('gap',blank,s+.16,s+3.84),
                                        ('visible',moved,a-34+.16,a-19-.16)]:
                for t in times:
                    if not lo<=t<hi:
                        continue
                    if kind=='visible' and not np.any(np.abs(earlier-t)<=.015):
                        continue
                    centre = round(FS*t)
                    rhythm = round(FS*min(grid,key=lambda v:(abs(v-t),v))) if kind=='gap' else ''
                    listed = int(np.any(np.abs(all705-t)<=.015))
                    probes.append([kind,centre,rhythm,listed])
            yield row,probes
    if selected:
        raise ValueError('Missing cases')


def main():
    p = ArgumentParser(description=__doc__)
    for arg in ('reader','tables','study','output'):
        p.add_argument(arg,type=Path)
    a = p.parse_args()
    link,replay = parent(a.reader)
    rows,probes = [],[]
    for k,(r,v) in enumerate(targets(link,replay,a.reader,a.tables,a.study),1):
        rows.append([k,*r])
        probes.extend([k,*record] for record in v)
    a.output.mkdir(exist_ok=True,parents=True)
    for file,head,body in [
        ('cases.csv','case panel day file705 file384 index slot s bearing height period lag',rows),
        ('probes.csv','case kind sample rhythm listed',probes)]:
        with (a.output/file).open('w',newline='') as f:
            out = csv.writer(f,lineterminator='\n')
            out.writerow(head.split())
            out.writerows(body)
    print(len(rows),'gaps,',len(probes),'total predictions')


if __name__=='__main__':
    main()
