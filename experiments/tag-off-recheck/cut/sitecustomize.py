"""Cuts depth records at the moment the tag came off the whale, in every Python process that has this folder on PYTHONPATH.

    PYTHONPATH=experiments/tag-off-recheck/cut python PROGRAM.py ARGUMENTS

Programs and files stay unchanged. scipy.io.loadmat returns the arrays of a tag only up to that moment. Child processes load this
file too, so programs that share work out are covered. The moments (seconds from the start of the record) are those of
@boris-timofeenko, #1953: six from T-298, ten from his find.py. Each cut is reported on stderr.

With MEND=1 the 33 sensor faults that @sergey-nechaev lists in #1927 (faults.csv) are first replaced in the depth by a straight
line, a second wider on each side. MEND=only does that and cuts nothing.

With NINE=1 nine more records are cut, whose off times are in deployments.csv of T-1632 and came to #1953 later. Six of these tags
came off at the surface, sw16_133b at 135 m, sw16_134a at 80 m and sw16_115b at 25 m (3,220 and 13,510 s: at the earlier times 115b and 134a still rise as fast as a whale).
"""
import csv
import os
import re
import sys
from pathlib import Path

OFF = {"sw14_106a": 30625, "sw14_106b": 32120, "sw14_114b": 23360, "sw14_119a": 33440, "sw14_119b": 31580, "sw15_061b": 26800,
       "sw15_061c": 21860, "sw15_078a": 35570, "sw15_085a": 34230, "sw15_090b": 32480, "sw15_090c": 30140, "sw15_091a": 31520,
       "sw15_091b": 29540, "sw15_097a": 23060, "sw15_100b": 33920, "sw16_133a": 22280}
if os.environ.get("NINE"):
    OFF |= {"sw14_114a": 27988, "sw15_078c": 36143, "sw15_090a": 36851, "sw15_100a": 20510, "sw16_103a": 22118, "sw16_115a": 16776,
            "sw16_115b": 3220, "sw16_133b": 16260, "sw16_134a": 13510}   # the second of two times, where #1953 gives two
try:
    import scipy.io
except ImportError:
    scipy = None
else:
    import numpy as np
    real, MEND = scipy.io.loadmat, os.environ.get("MEND", "")
    FAULTS = {}
    for row in csv.DictReader(open(Path(__file__).with_name("faults.csv"))):
        FAULTS.setdefault(row["tag"], []).append((float(row["start_s"]), float(row["end_s"])))

    def mended(p, fs, found):
        q, good, wide = np.asarray(p, float).ravel().copy(), np.ones(p.size, bool), round(fs)
        for a, b in found:
            good[max(0, round(a * fs) - wide):round(b * fs) + wide + 1] = False
        i = np.arange(len(q))
        q[~good] = np.interp(i[~good], i[good], q[good])
        return q.reshape(p.shape)

    def loadmat(path, *a, variable_names=None, **k):
        tag = re.search(r"sw\d\d_\d{3}[a-z]", Path(str(path)).name)
        mend, cut = tag and MEND and tag[0] in FAULTS, tag and tag[0] in OFF and MEND != "only"
        if not mend and not cut:
            return real(path, *a, variable_names=variable_names, **k)
        names = None if variable_names is None else sorted({variable_names} if isinstance(variable_names, str) else {*variable_names, "fs"})
        m = real(path, *a, variable_names=names, **k)
        if mend and "p" in m:
            m["p"] = mended(np.asarray(m["p"]), float(np.ravel(m["fs"])[0]), FAULTS[tag[0]])
            print(f"[mended {tag[0]}: {len(FAULTS[tag[0]])} faults]", file=sys.stderr)
        if not cut:
            return m
        whole = max(max(v.shape) for v in m.values() if hasattr(v, "shape") and np.ndim(v))
        n = int(OFF[tag[0]] * float(np.ravel(m["fs"])[0]))
        for x, v in m.items():
            if hasattr(v, "shape") and np.ndim(v) and max(v.shape) == whole:
                m[x] = v[:n] if v.shape[0] == whole else v[:, :n]
        print(f"[cut {tag[0]}: {whole} to {n} samples]", file=sys.stderr)
        return m

    scipy.io.loadmat = loadmat
