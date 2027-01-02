"""Boundary and equivalence checks without recordings or annotations."""

from collections import Counter
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import automatic_windows as audit


class WindowTests(unittest.TestCase):
    def check_walk(self, table):
        counts = Counter()
        expected = lead.histories(table, 4, counts)
        paths, ambiguous = audit.histories(table, lead)
        self.assertEqual(paths, expected)
        self.assertEqual(len(ambiguous), counts["ambiguous4"])
        return paths, ambiguous

    def test_inclusive_limits(self):
        for gap in (39999, 40000, 130000, 130001):
            for delta in (400, 401):
                table = {i * gap: [lead.Pulse(i * gap, i * delta, -i * delta)] for i in range(4)}
                paths, _ = self.check_walk(table)
                self.assertEqual(bool(paths), gap in (40000, 130000) and delta == 400)

    def test_median_boundary(self):
        for end in (315000, 315001):
            table = {t: [lead.Pulse(t, 0, 0)] for t in (0, 100000, 200000, end)}
            self.assertEqual(bool(self.check_walk(table)[0]), end == 315000)

    def test_newer_competition_blocks_old_history(self):
        table = {t: [lead.Pulse(t, 0, 0)] for t in (0, 100000, 200000, 300000)}
        self.assertIn(300000, self.check_walk(table)[0])
        table[220000] = [lead.Pulse(220000, x, 0) for x in (-100, 100)]
        table = dict(sorted(table.items()))
        self.assertNotIn(300000, self.check_walk(table)[0])
        old = ((0, 100000, 200000, 300000),) * 4
        self.assertEqual(audit.displaced(old, table, list(table), lead), 220000)
        del table[220000]
        self.assertIsNone(audit.displaced(old, table, list(table), lead))

    def test_multiple_histories(self):
        table = {t: [lead.Pulse(t, x, x) for x in (0, 1000)]
                 for t in (100000, 200000, 300000, 400000)}
        self.assertEqual(self.check_walk(table), ({}, {400000}))
        self.assertEqual(self.check_walk({}), ({}, set()))

    def test_mixed_delays_and_shifts(self):
        rng = random.Random(5516)
        channels = [sorted(rng.sample(range(800000), 110)) for _ in range(4)]
        for seconds in (0, -1, 1):
            shifted = links.shifted(channels, "CDA", seconds)
            self.check_walk(lead.triples(shifted[:3], links.BOUNDS))

    def test_same_endpoint_is_not_a_match(self):
        event = ((0, 100000, 200000, 300000),) * 4
        seq = [lead.Pulse(t, int(t == 0), 0) for t in event[0]]
        self.assertEqual(audit.first_loss(event, {300000: seq}, set(), ()), "changed_BCD")
        self.assertEqual(audit.first_loss(event, {}, {300000}, ()), "ambiguous_BCD")
        self.assertEqual(audit.first_loss(event, {}, set(), ()), "no_BCD")

    def test_fraction_gates(self):
        self.assertTrue(audit.passes(80, 100, 160))
        self.assertFalse(audit.passes(80, 100, 161))
        self.assertFalse(audit.passes(79, 99, 100))
        self.assertFalse(audit.passes(0, 0, 0))


if __name__ == "__main__":
    links = audit.load_reference(Path(sys.argv.pop(1))).links
    lead = links.lead
    unittest.main()
