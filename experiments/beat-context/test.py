"""Deterministic edge checks independent of the archive."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import run
import links


def test():
    f = 150000, 160000, 180000, 190000
    seq = 190000, 200000, 210000, 220000, 230000
    times = np.array([111600,147500,147600,147800,*f,192399,228400])
    axes = np.tile([1.,0,0],(len(times),1))
    axes[2] = [0,1.,0]
    assert run.exterior(links.Marks(times,axes,axes), f)==(2500,38400)
    assert run.forecast(seq,f)==170000
    assert score.error(seq,f)==(1,1,1)
    assert score.error(seq,(150000,160022,180000,190000))==(0,1,0)
    assert score.error(seq,(150000,160023,180000,190000))==(0,0,0)
    assert score.error(seq,(150000,160016,180000,190000))==(1,1,1)
    assert score.error(seq,(150000,160012,180036,190048))==(1,0,0)

    link = dict(zip("PAMBNpabn", (*seq,*f)))
    row = dict(link,t_left=10000,t_right=9999,s_left=10096,s_right=0,d_left=9903,d_right=9999)
    assert score.common(row)==["left"]
    assert score.scores(row,link)[:,0].tolist()==[1,0]
    row["d_left"] = 10000+1920
    assert score.scores(row,link)[1,3:5].tolist()==[1,0]
    row["d_left"] = 0
    assert not score.common(row)

    # A perfect impostor can also agree on both outside intervals.
    row.update(d_left=10000,s_right=9999)
    assert score.scores(row,link)[:,0].tolist()==[1,1]
    print("Spacing, cone, clock and availability boundaries OK. Both witnesses can pass.")


if __name__ == "__main__":
    test()
