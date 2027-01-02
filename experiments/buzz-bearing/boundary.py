"""Exercise seed selection, including the asymmetric stress boundary."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import np, step


def select(angles, low=40):
    theta = np.deg2rad(angles)
    vectors = np.column_stack((np.cos(theta), np.sin(theta), np.zeros(len(theta))))
    return step((np.arange(len(theta), dtype=float), vectors),
                np.array([1., 0., 0.]), None, low, 160)


if __name__ == '__main__':
    for low in (20, 40):
        for x in (low, 150, 160):
            assert abs(select([x]*6, low)[1]-x) < 1e-10
        for x in (low-.01, 160.01):
            assert select([x]*6, low) is None
    # Six arrivals span five seconds. Only the seven-pick cap at 150 wins.
    assert abs(select([60]*6+[150]*7+[170]*8)[1]-150) < 1e-10
    print('20-160 and 40-160 boundaries passed')
