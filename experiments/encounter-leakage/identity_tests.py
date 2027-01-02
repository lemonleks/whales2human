"""Toy checks on why a date split does not establish transfer to new animals."""

from itertools import combinations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graph import Forest


def screen(roster, training, testing):
    """Each roster entry is (role, wearer). Keep intermediate unused dates."""
    links = Forest(roster)
    first, unknown = {}, False
    for day, labels in roster.items():
        for _, name in labels:
            if name is None:
                unknown = True
            else:
                links.join(day, first.setdefault(name, day))
    if {links.find(d) for d in training} & {links.find(d) for d in testing}:
        return "linked"
    return "unresolved" if unknown else "no listed path"


class IdentityTests(unittest.TestCase):
    def test_inactive_bridge(self):
        full = {1: [("cue", "X")], 2: [("cue", "X"), ("target", "Y")],
                3: [("cue", "Y")]}
        self.assertEqual(screen(full, [1], [3]), "linked")
        full.pop(2)
        self.assertEqual(screen(full, [1], [3]), "no listed path")

    def test_role_reversal(self):
        roster = {1: [("cue", "X")], 2: [("target", "X")]}
        self.assertEqual(screen(roster, [1], [2]), "linked")

    def test_missing_is_not_a_name(self):
        roster = {1: [("cue", None)], 2: [("target", None)]}
        self.assertEqual(screen(roster, [1], [2]), "unresolved")

    def test_transitive_in_both_directions(self):
        roster = {n: [("cue", n), ("target", n+1)] for n in range(5)}
        for a, b in combinations(roster, 2):
            self.assertEqual(screen(roster, [a], [b]), "linked")
            self.assertEqual(screen(roster, [b], [a]), "linked")


if __name__ == "__main__":
    unittest.main()
