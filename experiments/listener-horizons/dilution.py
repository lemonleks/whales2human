"""Perturbation on the selected sample, with no attempt to redetect a track."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import check
from panels import load
from windows import profile
from weeks import resample


if __name__ == '__main__':
    check()
    for name, cases in load()[0].items():
        a = profile(cases)[2]
        b = profile(cases, erase=True)[2]
        diff = a - b
        assert (diff >= 0).all() and (diff[:, 2:] == diff[:, 2:3]).all()
        limits, _ = resample([c.block for c in cases], b)
        print(name, 'cases affected', int((diff[:, 2] > 0).sum()), 'bins erased', diff[:, 2].sum())
        for k in (3, 6, 12):
            low, high = limits[k-1]
            x = b[:, k-1].mean() * 100 / k
            fall = diff[:, k-1].mean() * 100 / k
            print(f'{5*k}s forced mean pp {x:+.3f} [{low:+.3f},{high:+.3f}] shift {-fall:+.3f}')
