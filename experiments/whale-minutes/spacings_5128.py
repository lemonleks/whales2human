"""Does the verdict of #5128 (@khakhulin) hang on the short spacings? Its own functions, with other spacings at the entrance of the Gulf of Maine. See spacings.md

python3 -B spacings_5128.py FOLDER     FOLDER: this repository at commit 6e8ddb367ab10e37f4b1029516fb3bfe4009e681 of #5128. Its program checks the tables by their SHA-256
"""

import pathlib
import sys

import numpy as np

import spacings

sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "experiments/pace-labels") if len(sys.argv) == 2 else sys.exit(__doc__))
import rows
import score

w = spacings.table()
other = {(r, s, str(n)): (a, b) for r, s, n, a, b in zip(w.recorder, w.recording, w.whale, w.by_2310, w.tallest)}
CHOICES = {  # spacing of the table, by the rule of T-2310, tallest good peak from 4.3 ms on
    "as published": lambda own, by, tall: own,
    "those under 3.3 ms left out": lambda own, by, tall: own if own >= spacings.SHORT else np.nan,
    "those under 4.3 ms left out": lambda own, by, tall: own if own >= spacings.LONG else np.nan,
    "by the rule of T-2310 alone": lambda own, by, tall: by,
    "by this rule, or else the table from 4.3 ms on": lambda own, by, tall: by if by > 0 else own if own >= spacings.LONG else np.nan,
    "the tallest good peak from 4.3 ms on": lambda own, by, tall: tall,
}
read = rows.read
for title, choice in CHOICES.items():

    def changed(path):
        key = pathlib.Path(path).name[:-7]
        for r in read(path):
            if path.startswith("whales/") and key in spacings.ENTRANCE:
                s = choice(float(r["pulses"] or "nan"), *other[key, r["recording"], r["whale"]])
                r["pulses"] = f"{s:.2f}" if s > 0 else ""
            yield r

    rows.read = changed
    train, test = (rows.prepare(panel)[0] for panel in rows.load()[0])
    gain = score.gains(score.predict(train, test))
    _, low, high, *_ = score.interval(np.array([r.day for r in test]), gain)
    print(f"{title}: {len(test)} targets in the Gulf of Maine, gain {gain.mean():+.2f} ({low:+.2f} to {high:+.2f})")
