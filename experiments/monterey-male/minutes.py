"""python3 minutes.py TABLES DATE FROM TO OUT.csv: what is heard in each minute of a day between two times (UTC, 19:00), from MBARI's sound

TABLES is a folder with the finds of the day, as in ../monterey-2026/README.md. A minute has a spacing if it holds 16 loud clicks and its odd and even clicks agree, as a train has in ../monterey-lengths/lengths.py.
"""

import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
for folder in ("monterey-sizes", "monterey-lengths"):
    sys.path.insert(0, str(HERE.parent / folder))
import lengths as l


def heard(tables, date, begin, end):
    (file,) = (f for f in pathlib.Path(tables).rglob("MARS-*.txt") if l.name(f) == date)
    t, day = l.z.m.load(file) / l.z.m.TICK, l.opened(date)

    def one(minute):
        k = t[(t >= 60 * minute) & (t < 60 * minute + 60)]
        n, c = l.cepstra(*l.sound(day, k[0] - 0.4, k[-1] + 0.4), k) if len(k) >= l.CLICKS else (0, None)
        return f"{minute // 60:02d}:{minute % 60:02d}", len(k), n if len(k) >= l.CLICKS else None, round(l.spacing(c), 3) if n >= l.CLICKS else None

    with ThreadPoolExecutor(6) as pool:
        return pd.DataFrame(pool.map(one, range(begin, end)), columns=["utc", "finds", "loud_clicks", "spacing_ms"]).astype({"loud_clicks": "Int64"})


if __name__ == "__main__":
    a, b = (int(x[:2]) * 60 + int(x[3:]) for x in sys.argv[3:5])
    q = heard(sys.argv[1], sys.argv[2], a, b)
    q.to_csv(sys.argv[5], index=False)
    s = q[q.spacing_ms.notna()]
    print(f"{len(q)} minutes, {q.finds.sum():,} finds, {len(s)} minutes with a spacing, {s.spacing_ms.between(8.5, 9.0).sum()} of them 8.5 to 9.0 ms, middle {s.spacing_ms.median():.2f}")
