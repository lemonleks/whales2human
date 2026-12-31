"""Seventeen original recordings to check the ear and the clocks with, 66 MB, without the rest of the archive

python3 sample.py WORK         fetches the files of sample.csv into WORK, holds each against its SHA-256, reads it as read.py does and compares it with its row in hours/.
                               Then the three pairs of the two instruments, against two.csv. Stops at the first difference
"""

import hashlib
import sys

import numpy as np
import pandas as pd

import ear
import read
from season import HERE
from two import best, height, peaky


def main(work):
    q = pd.read_csv(HERE / "sample.csv", dtype=str)
    hours = {d: pd.read_csv(HERE / "hours" / f"{d}.csv", dtype=str, keep_default_na=False).set_index("file") for d in q.deployment.unique()}
    line, sounds = read.Line(), {}
    for r in q.itertuples():
        path = work / f"{r.deployment}-{r.file}.DAT"
        if not path.exists():
            path.write_bytes(line.get(r.url.split(".amazonaws.com/")[1])[0])
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != r.sha256:
            raise SystemExit(f"{r.url} is not the file of sample.csv")
        said, row = read.heard(data), hours[r.deployment].loc[r.file]
        if any(str(v) != row[k] if k == "begin" else abs(float(v) - float(row[k])) > 1e-6 for k, v in said.items()):
            raise SystemExit(f"{r.file}: {said} here, {row.to_dict()} in hours/")
        print(f"{r.why}: {said['begin']} UTC, {r.deployment}, {row.name}: score {said['score']}, {said['clicks']} clicks from {said['start']} to {said['end']} s, as in hours/")
        x = read.sound(data, longest=10**6)[0]
        sounds[r.hour, r.deployment] = peaky(height(x - np.median(x))), x
    x = sounds["2016-12-03 03:00:00", "3444"][1]
    a, b = (int(float(hours["3444"].loc[q.file[q.hour == "2016-12-03 03:00:00"].iloc[0]][k]) * ear.FS) for k in ("start", "end"))
    values, n = np.unique(x[a:b], return_counts=True)
    print(f"the fault: in the marked seconds {n.max() / n.sum():.1%} of the samples are {values[n.argmax()]:.0f}")
    two = pd.read_csv(HERE / "two.csv").set_index("hour")
    for hour in q[q.deployment == "3445"].hour:
        shift, r, other = best(sounds[hour, "3444"][0], sounds[hour, "3445"][0])
        if (shift, r, other) != tuple(two.loc[hour, ["shift_s", "r", "next_best"]]):
            raise SystemExit(f"{hour}: {shift, r, other} here, {two.loc[hour].to_dict()} in two.csv")
        print(f"{hour}: the clicks fit best with a shift of {shift} s, r = {r}, at any other shift {other} at the most, as in two.csv")


if __name__ == "__main__":
    main(read.outside(sys.argv[1]))
