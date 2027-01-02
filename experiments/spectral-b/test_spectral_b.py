"""Synthetic checks for the B-only spectral audit. No recordings needed."""

from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spectral_b as study


def synthetic(seconds):
    times = [t * links.HZ for t in seconds]
    return [times.copy() for _ in range(4)]


class SpectralChecks(unittest.TestCase):
    def test_wrap_after_calibration(self):
        channels = [[6000, 26999]] * 4
        self.assertEqual(study.shift(channels, "CDA", 1, 100),
                         [channels[0], [6099, 6100], [6099, 6100], [6099, 6100]])
        self.assertEqual(study.shift(channels, "D", -1, 100)[2], [26899, 26900])
        for seconds in links.SHIFTS:
            moved = study.shift(channels, "CA", seconds, 100)
            self.assertEqual(study.shift(moved, "CA", -seconds, 100), channels)

    def test_thinning_counts(self):
        broad = [6000, 6001, 6099, 6100, 6101, 6801, 26999]
        spectral = [6000, 6099, 6101, 26999]
        rows = list(study.draws(broad, spectral, 100))
        self.assertEqual(len(rows), 100)
        self.assertEqual(rows, list(study.draws(broad, spectral, 100)))
        self.assertGreater(len(set(map(tuple, rows))), 1)
        for row in rows:
            self.assertEqual(row, sorted(set(row)))
            self.assertTrue(set(row) <= set(broad))
            self.assertEqual(Counter(t // 100 for t in row), {60: 2, 61: 1, 269: 1})

    def test_restricted_subset_loses_singleton(self):
        events = [((t * links.HZ,) * 4,) * 4 for t in (62, 63, 64, 92, 93, 266)]
        pools = [set(e[0][0] for e in events) for _ in range(4)]
        pools[2].remove(92 * links.HZ)
        self.assertEqual(study.restrict("test", events, pools, links), set(events[1:3]))

    def test_reinsertion_changes_walk(self):
        clean = synthetic(range(70, 76))
        events = study.search(clean, audit, links)[2][-1]
        self.assertEqual(len(events), 3)
        # A single newer triple with the same delays breaks the 1 s pace.
        for ch in clean[1:3]:
            ch.append(7250000)
            ch.sort()
        self.assertEqual(study.search(clean, audit, links)[2][-1], events)
        broad = [sorted([*clean[0], 7250000]), *clean[1:]]
        table = links.lead.triples(broad[:3], links.BOUNDS)
        self.assertEqual(audit.displaced(events[0], table, list(table), links.lead), 7250000)
        self.assertNotIn(events[0], study.search(broad, audit, links)[2][-1])

    def test_empty_and_one_endpoint(self):
        for data in ([[] for _ in range(4)], synthetic(range(70, 74))):
            self.assertFalse(study.search(data, audit, links)[2][-1])

    def test_fivefold_and_workload_limits(self):
        self.assertTrue(links.enough(20, 3, [[4] * 20]))
        self.assertFalse(links.enough(20, 3, [[4] * 19 + [5]]))
        self.assertFalse(links.enough(20, 3, [[0] * 19 + [20]]))
        self.assertTrue(audit.passes(8, 10, 16))
        self.assertFalse(audit.passes(8, 10, 17))
        self.assertFalse(audit.passes(0, 0, 0))


if __name__ == "__main__":
    audit, ref = study.load(Path(sys.argv.pop(1)))
    links = ref.links
    unittest.main()
