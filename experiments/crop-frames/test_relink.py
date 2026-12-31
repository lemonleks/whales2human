"""Small artificial examples exercise order, channels and ambiguity."""
from contextlib import redirect_stdout
import io
from pathlib import Path
from struct import pack
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relink


def row(t, d, rec="one"):
    return {"REC": rec, "TsTo": str(t), "Duration": str(d)}


def mono(a, n):
    return b"".join(pack("<h", (a+j) % 4093) for j in range(n))


class Links(unittest.TestCase):
    def test_lengths_are_candidates(self):
        # At 1 kHz the two clips span 1100 and 1200 frames and overlap by 600.
        rows = {5: row(1.5, 0.2), 9: row(1.0, 0.1), 1: row(1.5, 0.2, "other")}
        data = {8: mono(0, 1100), 2: mono(500, 1200), 3: mono(999, 1200)}
        formats = {(1000, 1): {k: len(x)//2 for k, x in data.items()}}
        with redirect_stdout(io.StringIO()):
            links, supported = relink.recover(rows, formats, data.get, False)
        self.assertEqual(len(links), 5)
        self.assertEqual(supported, {(9, 8), (5, 2)})

    def test_channels(self):
        stereo = b"".join(pack("<hh", i, 2*i) for i in range(30))
        section = stereo[4:84]
        self.assertTrue(relink.identical(section, stereo, -1, 2, 20))
        self.assertFalse(relink.identical(stereo, section[:-1]+b"X", 1, 2, 20))
        self.assertFalse(relink.identical(stereo, section, 1, 2, 21))
        self.assertFalse(relink.identical(bytes(80), bytes(80), 0, 2, 20))


if __name__ == "__main__":
    unittest.main()
