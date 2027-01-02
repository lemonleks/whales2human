"""Synthetic link checks. No recordings required."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import links as l


def train():
    return [[s * l.HZ + delay for s in range(5, 10)] for delay in (0, -2000, 1000, 500)]


class Links(unittest.TestCase):
    def test_last_peaks(self):
        ch = train()
        events, counts = l.candidates(ch, set(ch[0]))
        self.assertEqual(counts, (0, 2, 2, 2, 2, 2, 2, 1))
        self.assertEqual(events[-1], tuple(tuple(ts[1:]) for ts in ch))

    def test_unique_fourth_and_singleton(self):
        ch = train()
        ch[3] = sorted(ch[3] + [p + 2000 for p in ch[3]])
        self.assertEqual(l.candidates(ch, set(ch[0]))[1][2], 0)
        ch = train()
        self.assertEqual(l.candidates(ch, {ch[0][-1]})[1][-3:], (1, 0, 0))

    def test_fourth_bound_at_all_steps(self):
        ch = train()
        ch[3] = [p + (11001 if i == 0 else 11000) for i, p in enumerate(ch[0])]
        self.assertEqual(l.candidates(ch, set(ch[0]))[1][2], 1)

    def test_shared_partner_rejects_both(self):
        a = [(1,), (2,), (3,), (4,)]
        b = [(2,), (1,), (3,), (5,)]
        c = [(3,), (4,), (5,), (1,)]
        self.assertEqual(l.unique_endpoints([a, b, c]), [c])

    def test_wrap(self):
        ch = [[1, 269 * l.HZ]] * 4
        self.assertEqual(l.shifted(ch, "CD", 1), [ch[0], [0, l.HZ + 1], [0, l.HZ + 1], ch[3]])

    def test_link_screen(self):
        self.assertTrue(l.enough(20, 3, [[0, 8], [4, 4]]))
        self.assertFalse(l.enough(19, 3, [[0]]))
        self.assertFalse(l.enough(20, 2, [[0]]))
        self.assertFalse(l.enough(20, 3, [[4, 5]]))
        self.assertFalse(l.enough(20, 3, [[20, 0, 0, 0, 0]]))


if __name__ == "__main__":
    unittest.main()
