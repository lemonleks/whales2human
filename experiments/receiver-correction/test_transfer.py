"""Unobserved edge cases and directional controls using constructed inputs."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocks
import direct
import picks
import rotations
import tags
from transfer import Series, encode, score


def sample(j, anchor, later):
    return Series('toy', str(j), (1, 2), (j, 0), np.array([anchor, later])[:, None, None]
                  * np.ones((2, 2, 36)))


def pulse(at):
    x = np.arange(60 * 25)
    y = (x % 3 - 1) * .001
    y[at] = .5
    return y


class Rules(unittest.TestCase):
    def test_exact_crowding(self):
        z = pulse(1200)
        for other, reason in [(0, 'crowded'), (-1, 'accepted')]:
            clocks = [[other, 1200], [1200]]
            self.assertEqual(picks.pick((z, z), clocks, (1200, 1200), 60)[0], reason)

    def test_edges(self):
        z = pulse(1200)
        for t in (1199, 1201):
            self.assertEqual(picks.pick((z, z), ([t], [t]), (t, t), 60)[0], 'boundary')

    def test_inclusive_peak_and_clip(self):
        z = pulse(1320)
        z[1320] = .999
        self.assertEqual(picks.locate(z, 60)[:2], (1320, True))

    def test_flat_background(self):
        z = np.zeros(1500)
        z[1200] = .9
        self.assertEqual(picks.locate(z, 60)[2], 0)

    def test_ambiguous_link(self):
        calls = {'a15': {}, 'b19': {}}
        for j in range(5):
            calls['a15'][j] = [j * 5000 + k * (3000 + 300 * j) for k in range(4)]
            calls['b19'][j] = [x + 80 for x in calls['a15'][j]]
        calls['b19'][8] = calls['b19'][0]
        self.assertEqual(next(tags.links(calls))[2:], (6, 4, [(i, i) for i in range(1, 5)]))

    def test_track_tail(self):
        data = [dict(T_H0=str(i), index=str(i), track='2', scene_id='scene3',
                     is_focal=str(int(i != 1))) for i in range(8)]
        marks, series = blocks.group(reversed(data))
        self.assertEqual((len(marks), [len(s[2]) for s in series]), (8, [5, 2]))

    def test_strict_reanchor(self):
        x = pulse(1200)
        rows = [('s', 'k', [(j, (j, 0), [(x, 1200), (x, 1200 + lag)])
                             for j, lag in enumerate([31, 30, 0], 1)])]
        self.assertEqual(encode(60, rows, strict=True)[0][0].positions, (2, 3))

    def test_wrong_sign(self):
        s = sample(0, -2, 2)
        np.testing.assert_array_equal(score(s, s.d[0])[0], [2, 4, -2])

    def test_shared_gain_ties_placebo(self):
        rows = [sample(j, 2, 2) for j in range(4)]
        summary = rotations.estimates(rows)
        self.assertEqual(rotations.verdict([summary]), 'fail')
        self.assertEqual(summary['as_good'][0], 4)

    def test_local_gain(self):
        rows = [sample(j, a, a) for j, a in enumerate([-3, -1, 2])]
        stats = rotations.estimates(rows)
        direct.verify_gain([s.d for s in rows], stats)
        self.assertEqual(rotations.verdict([stats]), 'pass')
        self.assertEqual(rotations.verdict([rotations.estimates(rows[:2])]), 'insufficient')


if __name__ == '__main__':
    unittest.main()
