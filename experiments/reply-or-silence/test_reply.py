"""Synthetic checks of the case rules and the expectation. No field data."""

import sys
import unittest
from math import log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reply as r

s, SEC = r.s, r.SEC
G = (100_000, 100_000, 100_000)


def call(row, t, role, rec="sw061b001", gaps=G):
    return s.Call(row, rec, role, round(t * SEC), gaps, len(gaps) + 1, "x")


def scene(*extra):
    """Wearer at 0 s, A at 10 s (ends 10.3 s), a far mark at 100 s, plus extra calls."""
    return [call(1, 0, 1), call(2, 10, 2), call(9, 100, 3), *extra]


class Rules(unittest.TestCase):
    def cases(self, *extra):
        return [c for c in r.build(scene(*extra))[0] if c.a.row == 2]

    def test_silence_and_window_edges(self):
        self.assertEqual(self.cases()[0].y, 0)
        self.assertEqual(self.cases(call(3, 15.3, 1))[0].y, 1)
        self.assertEqual(self.cases(call(3, 15.300001, 1))[0].y, 0)
        quick = self.cases(call(3, 11.0, 1))[0]
        self.assertEqual((quick.y, quick.quick, quick.slow), (1, 1, 0))
        slow = self.cases(call(3, 13.0, 1))[0]
        self.assertEqual((slow.y, slow.quick, slow.slow), (1, 0, 1))

    def test_another_voice_is_not_a_reply(self):
        self.assertEqual(self.cases(call(3, 12, 3))[0].y, 0)

    def test_wearer_overlap_removes_the_case(self):
        self.assertEqual(self.cases(call(3, 10.3, 1)), [])
        self.assertEqual(self.cases(call(3, 9.8, 1)), [])

    def test_needs_recent_wearer_and_coverage(self):
        late = [call(1, 0, 1), call(2, 70, 2), call(9, 100, 3)]
        self.assertEqual([c for c in r.build(late)[0] if c.a.row == 2], [])
        short = [call(1, 0, 1), call(2, 10, 2), call(9, 15, 3)]
        self.assertEqual([c for c in r.build(short)[0] if c.a.row == 2], [])

    def test_short_or_odd_calls_are_not_cues(self):
        odd = [call(1, 0, 1), call(2, 10, 2, gaps=(100_000, 700_000, 100_000)), call(9, 100, 3)]
        self.assertEqual([c for c in r.build(odd)[0] if c.a.row == 2], [])

    def test_busy_flag_and_counts(self):
        c = self.cases(call(3, 10.2, 3))[0]
        self.assertEqual((c.busy, c.base[1], c.base[2]), (1, 1, 1))


class Expectation(unittest.TestCase):
    def test_own_date_and_scored_date_are_left_out(self):
        long = (100_000, 100_000, 400_000)
        calls = [call(1, 0, 2, "sw061b001", long), call(2, 0, 2, "sw106a001", long),
                 call(3, 0, 2, "sw119a001", G), call(4, 5, 2, "sw090a001", G)]
        e = r.Expect(calls)
        self.assertAlmostEqual(e.signed(calls[0], "106a"), log(0.6) - log(0.3))
        self.assertAlmostEqual(e.signed(calls[0], "090a"), log(0.6) - (log(0.6) + log(0.3)) / 2)

    def test_same_wearer_dates_are_left_out(self):
        long = (100_000, 100_000, 400_000)
        calls = [call(1, 0, 2, "sw078a001", long), call(2, 0, 2, "sw085a001", long),
                 call(3, 0, 2, "sw119a001", G)]
        self.assertAlmostEqual(r.Expect(calls).signed(calls[0], "061b"), log(0.6) - log(0.3))


class Decision(unittest.TestCase):
    def test_planted_link_is_found_and_noise_is_not_passed(self):
        import random
        rng = random.Random(1)
        rows = []
        for tag in s.DEV + s.LATER:
            for i in range(40):
                cue = rng.random()
                y = int(cue < 0.5)
                rows.append(dict(tag=tag, row=i, y=y, cue=cue, base=0.25, pred=0.5,
                                 full=0.05, shift=0.25))
        self.assertEqual(r.decide(rows, -1.0), "PASS")
        self.assertEqual(r.decide(rows, +1.0), "FAIL")
        worse = [dict(x, full=0.26) for x in rows]
        self.assertEqual(r.decide(worse, -1.0), "FAIL")
        self.assertEqual(r.amended(rows, 199)[0], "PASS")
        noise = [dict(x, y=rng.randrange(2)) for x in rows]
        self.assertEqual(r.amended(noise, 199)[0], "FAIL")
        flipped = [dict(x, y=1 - x["y"]) if x["tag"] in s.LATER else x for x in rows]
        self.assertEqual(r.amended(flipped, 199)[0], "INCONCLUSIVE")


if __name__ == "__main__":
    unittest.main()
