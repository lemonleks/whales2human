"""Exercise scoring boundaries and the no-dropped-rows rule."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("recount", Path(__file__).with_name("recount.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class Pilot(unittest.TestCase):
    def test_incomplete_or_invalid(self):
        rows = [f"A{i:02d}\tclear\tshort reason" for i in range(1, 21)]
        self.assertEqual(len(r.parse(rows, "control")), 20)
        for bad in (rows[:-1], rows + rows[:1], rows + ["A21\ttime\textra"],
                    rows[1:] + ["A01\ttime\t "], rows[1:] + ["A01\tunclear\twhy"],
                    rows[1:] + ["A01\tclear"]):
            with self.assertRaises(ValueError):
                r.parse(bad, "bad")

    def test_wrong_category_is_not_a_catch(self):
        key = dict(a=("split", 0), b=("clear", 0), c=("unknown", 0))
        answers = dict(a=("control", 1), b=("unknown", 1), c=("unknown", 1))
        self.assertEqual(r.evaluate(key, answers), (0, 0, 1, 1))
        answers["b"] = ("time", 1)
        self.assertEqual(r.evaluate(key, answers), (0, 1, 1, 1))

    def test_gates(self):
        base = (6, 1, 2, 15)
        self.assertTrue(r.compare(base, (8, 1, 2, 17)))
        for other in ((7, 0, 3, 18), (9, 2, 3, 18), (9, 0, 1, 18)):
            self.assertFalse(r.compare(base, other))


if __name__ == "__main__":
    unittest.main()
