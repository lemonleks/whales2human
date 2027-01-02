"""T-5373 post hoc checks with set constructions, exhaustive small panels and integrity checks."""

import hashlib
import subprocess
import sys
import importlib.util
import unittest
from itertools import product
from pathlib import Path

spec = importlib.util.spec_from_file_location("ceiling", Path(__file__).with_name("pair_ceiling.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


class Coverage(unittest.TestCase):
    def test_overlap_examples(self):
        baseline = {0, 1, 2}
        nested = [{3, 4, 5}, {3, 4}, {3}, {3}]
        disjoint = [{3, 4, 5}, {6, 7}, {8}, {9}]
        self.assertEqual(list(map(len, nested)), list(map(len, disjoint)))
        self.assertEqual(c.bounds(12, 3, [3, 2, 1, 1]),
                         (len(baseline.union(*nested)), len(baseline.union(*disjoint))))
        self.assertEqual(c.bounds(400, 390, [0, 0, 0, 0]), (390, 390))
        self.assertEqual(c.bounds(400, 399, [1, 0, 1, 1]), (400, 400))
        self.assertEqual(c.bounds(400, 400, [0, 0, 0, 0]), (400, 400))
        self.assertEqual(c.decision(359), (1, 1))
        self.assertEqual(c.decision(360), (0, 0))
        self.assertEqual(c.decision(361), (0, 0))

    def test_exhaustive_three_groups(self):
        # All 2^15 assignments of successes to five readers on three groups.
        # Group them by observable counts and compare actual unions with both bounds.
        base, extended = {}, {}
        for h, j1, j2, j3, l in product(range(8), repeat=5):
            arms = (j1, j2, j3, l)
            gains = tuple((x & ~h).bit_count() for x in arms)
            losses = tuple((h & ~x).bit_count() for x in arms)
            size = (h | j1 | j2 | j3 | l).bit_count()
            key = h.bit_count(), gains, losses
            base.setdefault(key, set()).add(size)
            extended.setdefault((*key, (j2 & ~l).bit_count()), set()).add(size)
        for (h, gains, losses), sizes in base.items():
            self.assertEqual(c.bounds(3, h, gains), (min(sizes), max(sizes)))
        for (h, gains, losses, extra), sizes in extended.items():
            result = c.with_cross(3, h, dict(zip(c.OTHERS, gains)),
                                  dict(zip(c.OTHERS, losses)), extra)
            self.assertEqual(result, (min(sizes), max(sizes)))

    def test_construct_extremes_on_all_cells(self):
        # Artificial group IDs. Ignore J2-L here, as in the main four-contrast test.
        data = c.read_source()
        rows = c.calculate(data)
        self.assertEqual(len(rows), 12)
        for row in rows:
            cell = row["cell"]
            n = data["n"]
            h = data["tables"]["H400"][cell]["counts"]["pairs"]
            base = set(range(h))
            for endpoint in ("lower", "upper"):
                families = [base]
                start = 0
                for m in ("J1", "J2", "J3", "L"):
                    rec = data["contrasts"][m+"-H400"]["cells"][cell]
                    # Derive gains from CC and losses independently of the gained field.
                    left = set(range(rec["lost"], h))
                    need = data["tables"][m][cell]["counts"]["pairs"] - len(left)
                    extra = {h + (start+i) % (n-h) for i in range(need)}
                    chosen = left | extra
                    self.assertEqual(len(chosen - base), rec["gained"])
                    self.assertEqual(len(base - chosen), rec["lost"])
                    families.append(chosen)
                    if endpoint == "upper":
                        start += need
                # Count the complement, groups missed by all five readers.
                missed = set(range(n)).difference(*families)
                self.assertEqual(n - len(missed), row[endpoint], cell)
            self.assertEqual(row["impossible"], row["impossible_with_J2_L"])

    def test_published_primary_counts(self):
        rows = {r["cell"]: r for r in c.calculate(c.read_source())}
        fields = ("CC_H400", "CC_J2", "CC_J3", "CC_L", "gained_J2", "lost_J2")
        known = {"weak/W2": (307, 305, 275, 341, 15, 17),
                 "weak/P5": (306, 298, 271, 340, 13, 21),
                 "both/W2": (187, 188, 166, 224, 16, 15),
                 "both/P5": (190, 184, 158, 219, 10, 16)}
        for cell, expected in known.items():
            self.assertEqual(tuple(rows[cell][key] for key in fields), expected)
        self.assertTrue(all(r["gained_J1"] == r["lost_J1"] == 0 for r in rows.values()))

    def test_cross_via_eight_regions(self):
        # J1 == H400 on this panel. Reconstruct feasible counts in the eight
        # regions of H400, J2 and L from losses, varying the triple intersection.
        data = c.read_source()
        for r in c.calculate(data):
            cell, n = r["cell"], data["n"]
            h, j, l = [data["tables"][m][cell]["counts"]["pairs"] for m in ("H400", "J2", "L")]
            loss = {k: v["cells"][cell]["lost"] for k, v in data["contrasts"].items()}
            hj, hl, jl = h - loss["J2-H400"], h - loss["L-H400"], l - loss["J2-L"]
            j3_extra = data["tables"]["J3"][cell]["counts"]["pairs"] - h + loss["J3-H400"]
            unions = set()
            for t in range(min(hj, hl, jl) + 1):
                inside = [t, hj-t, hl-t, h-hj-hl+t]
                outside = [jl-t, j-hj-jl+t, l-hl-jl+t]
                missed = n - sum(inside + outside)
                if min(*inside, *outside, missed) < 0:
                    continue
                for rescued in range(j3_extra + 1):
                    if rescued <= missed and j3_extra - rescued <= sum(outside):
                        unions.add(n - missed + rescued)
            self.assertEqual((min(unions), max(unions)),
                             (r["lower_with_J2_L"], r["upper_with_J2_L"]), cell)

    def test_published_limits(self):
        rows = c.calculate(c.read_source())
        self.assertEqual([(r["lower_with_J2_L"], r["upper_with_J2_L"]) for r in rows],
                         [(389,390), (388,389), (342,342), (340,341),
                          (292,300), (286,292), (224,230), (219,221),
                          (335,335), (333,333), (205,209), (206,208)])
        self.assertEqual(max(r["upper_with_J2_L"]-r["CC_L"] for r in rows), 8)
        self.assertEqual(sum(r["impossible"] for r in rows), 10)

    def test_reject_inconsistent_counts(self):
        data = c.read_source()
        data["contrasts"]["J2-H400"]["cells"]["weak/W2"]["gained"] += 1
        with self.assertRaisesRegex(ValueError, "gained - lost"):
            c.calculate(data)
        data = c.read_source()
        data["tables"]["L"]["mixed/P5"]["counts"]["RR"] -= 1
        with self.assertRaisesRegex(ValueError, "nine outcomes"):
            c.calculate(data)
        with self.assertRaisesRegex(ValueError, "incompatible"):
            c.with_cross(3, 1, dict.fromkeys(c.OTHERS, 0), dict.fromkeys(c.OTHERS, 0), 1)

    def test_csv_cli_reproduces_reviewed_table(self):
        path = Path(__file__).with_name("ceiling.csv")
        expected = path.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(expected).hexdigest(),
                         "8a1bb5dd1778c3015428116b13947ce148ceb2f48b715c8d3d31859637769e7c")
        result = subprocess.run([sys.executable, "-I", "-B", "-S", str(path.with_name("pair_ceiling.py")), "--csv"],
                                capture_output=True, check=True, timeout=30)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
