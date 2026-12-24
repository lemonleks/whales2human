"""Which ten minutes of the test are made again from the sound? The rule stands in plan.md, "Checked before the test".

python3 sample.py FILE.npz LINES OUT.jsonl.gz          their lines from the scan, for second/scan.py
python3 sample.py FILE.npz LINES OUT.jsonl.gz trial    from all encounters, also those that do not count (development months)
"""

import datetime
import gzip
import hashlib
import json
import pathlib
import sys

import numpy as np

import silence as s

MOST = 12


def main(file, folder, out, trial=False):
    with np.load(file) as f:
        m, first = s.Minutes(f), datetime.datetime.fromisoformat(str(f["first"]))
    starts, (shift, long) = s.begins(m.orca), s.QUESTIONS["after the call"]
    starts = starts if trial else starts[s.Yardsticks(m, long, shift=shift)(starts + shift)[0]]
    when = [first + datetime.timedelta(minutes=int(t)) for t in starts]
    when = sorted(when, key=lambda t: hashlib.sha256(t.strftime("%Y-%m-%d %H:%M").encode()).hexdigest())[:MOST]
    want = {}
    for t in when:
        for back in (1, 121):
            at = t - datetime.timedelta(minutes=back)
            want[at.date().isoformat(), (at.hour * 60 + at.minute) // 10 * 600] = None
    for f in sorted(pathlib.Path(folder).rglob("*.jsonl*")):
        with (gzip.open if f.suffix == ".gz" else open)(f, "rt") as lines:
            for line in lines:
                r = json.loads(line)
                if (r["day"], r["start"]) in want:
                    want[r["day"], r["start"]] = line
    with gzip.open(out, "wt") as f:
        f.writelines(want.values())
    print(f"{len(when)} encounters, {len(want)} stretches of ten minutes")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5) or sys.argv[4:] not in ([], ["trial"]):
        sys.exit(__doc__)
    main(*sys.argv[1:4], trial=len(sys.argv) == 5)
