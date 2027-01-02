"""Distinguish a fixed horizon from scanning all durations after scoring."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from archive import check
from panels import load
from windows import profile
from weeks import STEPS, resample, frontier


def wide(est, draws):
    scale = draws.std(axis=0, ddof=1)
    if np.any(scale == 0):
        raise ValueError('flat bootstrap, no band')
    extreme = np.max(np.abs((draws - est) / scale), axis=1)
    width = np.percentile(extreme, 95) * scale
    return np.column_stack((est - width, est + width))


if __name__ == '__main__':
    check()
    ok = np.ones(12, dtype=bool)
    for name, cases in load()[0].items():
        ids = [c.block for c in cases]
        net = profile(cases)[2]
        _, draws = resample(ids, net)
        limits = wide(100 * net.mean(axis=0) / STEPS, draws)
        print(name, 'seconds simultaneous lower upper (pp)')
        for k, (lo, hi) in zip(STEPS, limits):
            print(5 * k, f'{lo:.4f} {hi:.4f}')
        ok &= (np.abs(limits) < 4).all(axis=1)
    print('both through', frontier(ok), 'seconds, band for each region')
