"""Small end-to-end controls. Both contrast signs and ties must be attainable."""

from decimal import Decimal as D
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from alignment import cross
from folds import Groups, Panel
from nearest import Lookup, features
from primary import evaluate, average, CORE
from finite import expected
import markers


def toy_row(source, i, y, day=None):
    date = day or f"day-{i}"
    return archive.Row(source, i, f"tag-{i}", f"rec-{i}", date, date,
                       D("1"), "kept", (20000, 30000, 40000, 50000 + i), y)


def trial(kind):
    rows = []
    for i in range(2, 10):
        y = bool(i % 2)
        rows.append(toy_row("S19A", i, y if kind != "tie" else True))
        rows.append(toy_row("S01", i, not y if kind == "reverse" else y if kind == "same" else True))
    with patch("graph.paired_links", return_value=[]):
        panel = Panel(Groups(rows))
    return average(evaluate(Lookup(panel), CORE))


class Contrasts(unittest.TestCase):
    def test_artificial_memory(self):
        scores = trial("same")
        self.assertAlmostEqual(scores[0, 0], 0)
        self.assertAlmostEqual(scores[0, 1], 1/8)
        self.assertAlmostEqual(scores[1, 1], 1)

    def test_identical_outcomes(self):
        self.assertTrue((trial("tie") == 0).all())

    def test_bad_export_labels_reverse_penalty(self):
        scores = trial("reverse")
        self.assertAlmostEqual(scores[0, 1], 7/8)
        self.assertAlmostEqual(scores[1, 1], 0)

    def test_onset_boundaries(self):
        from dataclasses import replace
        a = toy_row("S01", 2, True)
        b = toy_row("S19A", 2, False)
        for t in (".900", "1.100"):
            self.assertEqual(len(cross([a, replace(b, start=D(t))])), 1)
        self.assertFalse(cross([a, replace(b, start=D("1.100001"))]))

    def test_rounding_and_short_gap(self):
        row = dict(ICI1=".015", ICI2=".025", ICI3=".0350005", ICI4=".0450015")
        reason, p = archive.screen(row, 5)
        self.assertEqual(reason, "kept")
        self.assertEqual(p, (15000, 25000, 35000, 45002))
        from dataclasses import replace
        r = replace(toy_row("S19A", 2, True), prefix=p)
        np.testing.assert_array_equal(features([r], True), [[2, 2, 4, 5]])
        self.assertEqual(archive.screen(dict(row, ICI2=".0149999"), 5)[0], "gap")

    def test_marker_triangle(self):
        markers.toy()

    def test_invalid_subset(self):
        with self.assertRaises(ValueError):
            expected([True, False], 3)

    def test_short_reference_pool_abstains(self):
        rows = [toy_row(s, i, True) for s in archive.FILES for i in range(2, 7)]
        with patch("graph.paired_links", return_value=[]):
            panel = Panel(Groups(rows))
        with self.assertRaisesRegex(ValueError, "ABSTAIN training"):
            panel.masks(0)


if __name__ == "__main__":
    unittest.main()
