"""Four trains of the page from the sound at MBARI to the time between their pulses, 16 MB, a quarter of a minute

python3 sample.py              each piece is held against its SHA-256 in sample.csv, then ../monterey-2026/sample.py makes the finds, the train and the spacing again. Stops if one is not as in the tables
python3 sample.py make TABLES  how they were drawn: by lot two trains in the band during the row, one in the band on the second hydrophone in 2023, and one of the other large size of June 2026. TABLES is
                               the release of finds, unpacked
"""

import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "monterey-2026"), str(HERE)]
import row  # noqa: I001
import sample as s

DRAW = (("2025-09-09", "2026-02-10", 8.5, 9.0, 2), ("2023-04-15", "2023-08-31", 8.5, 9.0, 1), ("2026-06-11", "2026-06-25", 7.4, 8.0, 1))


def make(tables):
    q, r, out, finds = row.trains(), np.random.default_rng(1231), [], []
    for first, last, low, high, n in DRAW:
        k = q[q.date.between(first, last) & q.spacing_ms.between(low, high)]
        for t in k.iloc[np.sort(r.choice(len(k), n, replace=False))].itertuples():
            one, near = s.cut("train", t.date, t.begin_s, t.end_s, tables)
            out.append(one)
            finds += near
            print(t.date, f"{t.begin_s:.1f} s, {t.spacing_ms:.2f} ms, one of {len(k)}")
    s.keep(HERE, out, finds)


if __name__ == "__main__":
    make(sys.argv[2]) if sys.argv[1:2] == ["make"] else s.main(HERE)
