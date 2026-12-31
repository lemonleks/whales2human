"""Exploratory diagnostics, separate from the primary decision."""
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import make, edges, offsets, assemble, summary
from match import candidates, search
from recover import PRIMARY, data, detect, template, targets, span


def extra(bank,rows):
    for soft,traces in detect(bank,True).items():
        print('Additional search, soft',soft)
        if soft:
            targets(traces,rows,True)
        by_id = defaultdict(list)
        for z in traces:
            by_id[z.component].append(z)
        for i,mark in PRIMARY.items():
            t = template(rows[i])
            at_least = set()
            score,winners = search(traces,t,mark)
            for k,group in by_id.items():
                if any(next(candidates(z,t,mark,12),None) is not None for z in group):
                    if search(group,t,mark)[0]>=12:
                        at_least.add(k)
            print('line, max, number reaching 12',i,score,len(at_least))
            for k in sorted(winners):
                print('key, peaks, number of limit samples by channel',k,
                      sorted((z.channel,len(z.peaks)) for z in by_id[k]),
                      [int(np.sum((a==-32768)|(a==32767))) for a in bank[k].array().T])


def run(table,repairs,*directories):
    rows,_ = data(table,repairs)
    files,links,_,bank = make(directories)
    short = edges(files,1)
    assert set(links)<=set(short)
    new = sorted(set(short)-set(links))
    print('new pairs at 1 ms',len(new),new)
    try:
        groups = offsets(files,short)
        joined = {k:assemble(files,g) for k,g in groups.items()}
    except ValueError as error:
        print('1 ms assembly rejected',error)
    else:
        summary(files,short,groups,joined)
        span(rows,joined)
        targets(detect(joined,False)[False],rows,False)
    extra(bank,rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Leave assertions enabled')
    run(*map(Path,sys.argv[1:]))
