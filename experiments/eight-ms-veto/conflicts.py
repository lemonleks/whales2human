"""Part 1: why did the 16 T-4710 conflicts fall back? Needs the T-4710 side arrays."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'buoy-votes'
sys.path.insert(0,str(OLD))
import predict as P
from detect import array, FS, SPEED


def main(folder):
    pins = P.hashes(folder,'sides')
    print('file_date target anchor apart_ms arrival_gap_s travel_limit_s cause')
    causes = {}
    for r in P.load(OLD/'predictions.csv'):
        if r['policy']!='conflict':
            continue
        day,a,b = r['file_date'],int(r['next1']),int(r['next2'])
        tracks = {s:array(folder/day/(s+'-positions.npy'),pins[day,s,'positions'],True)
                  for s in (r['w1'],r['w2'])}
        apart = abs(int(r['first'])-int(r['second']))
        passed = P.possible(r['w1'],a,r['w2'],b,tracks)
        metres = np.linalg.norm(P.position(tracks[r['w1']],a)-P.position(tracks[r['w2']],b))
        cause = 'both' if apart>128 and not passed else 'apart' if apart>128 else 'limits'
        causes[cause] = causes.get(cause,0)+1
        print(day,r['target'],r['anchor'],f'{apart/16:.2f} {abs(a-b)/FS:.3f} {(metres+20)/SPEED:.3f}',cause)
    print('causes',causes)


if __name__=='__main__':
    main(Path(sys.argv[1]))
