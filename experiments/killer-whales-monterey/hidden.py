"""Did loud clicks hide the killer whales until the sperm whales fell silent? The check of a yes to question 2 in plan.md.

python3 hidden.py FILE.npz         lays the alarms of each encounter that counts over the hours before it: over clicks, and over the rest
python3 hidden.py FILE.npz trial   all encounters with sperm whales before them, also without comparable moments (development months)
"""

import datetime
import pathlib
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import monterey
import silence as s

MOST, TIMES, LEAST = 24, 8, 10  # alarms of an encounter, hosts for each of them, hosts of each kind that it needs
HALF = 0.5


def main(file, trial=False):
    with np.load(file) as f:
        m, first = s.Minutes(f), datetime.datetime.fromisoformat(str(f["first"]))
    shift, long = s.QUESTIONS["around the call"]
    starts = s.begins(m.orca)
    if trial:
        starts = starts[m.look(starts + shift, long)[0]]
    else:
        r = s.compare(m, starts, shift, long, s.Yardsticks(m, long), moves=False)
        starts = r["when"] if r else []
    detect = monterey.Detector()
    whale = np.diff(m.whale) == 1

    def sound(k):
        d = first + datetime.timedelta(seconds=int(k) * 5)
        return monterey.sound(d.date().isoformat(), d.hour * 3600 + d.minute * 60 + d.second, 5)

    def found(x):
        v = np.rint(detect(x.reshape(-1).astype(np.float32)) * 100).astype(int)
        orca = v[:, s.NAMES.index("orca_call")]
        return float(np.mean((orca > s.LIMIT["orca_call"]) & (orca - v[:, s.NAMES.index("humpback_song")] >= s.LEAD)))

    shares = []
    for t in starts:
        rng = np.random.default_rng(zlib.crc32((first + datetime.timedelta(minutes=int(t))).strftime("%Y-%m-%d %H:%M").encode()))
        a = m.alarms["orca_call"]
        a = rng.permutation(a[(a >= (t - 60) * s.TICK) & (a < (t + 60) * s.TICK)])[:MOST]
        host = np.arange((t - 240) * s.TICK, (t - 60) * s.TICK)
        kinds = [rng.permutation(host[whale[host // s.TICK] == w])[: TIMES * len(a)] for w in (True, False)]
        name = (first + datetime.timedelta(minutes=int(t))).strftime("%Y-%m-%d %H:%M")
        if min(map(len, kinds)) < LEAST:
            print(f"{name}: {len(a)} alarms, {len(kinds[0])} windows with clicks and {len(kinds[1])} without: too few", flush=True)
            continue
        with ThreadPoolExecutor(12) as p:
            calls = np.array(list(p.map(sound, a)))
            calls -= calls.mean(axis=1, keepdims=True)
            shares.append([found(np.array(list(p.map(sound, k))) + calls[np.arange(len(k)) % len(a)]) for k in kinds])
        print(
            f"{name}: {len(a)} alarms, found over clicks {shares[-1][0]:.0%} of {len(kinds[0])}, over the rest {shares[-1][1]:.0%} of {len(kinds[1])}",
            flush=True,
        )
    if shares:
        w, q = np.mean(shares, axis=0)
        print(
            f"{len(shares)} encounters: over clicks {w:.0%}, over the rest {q:.0%}: "
            + ("clicks do not explain it" if w >= HALF * q else "clicks may hide the calls, a yes to question 2 does not count")
        )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] == ["trial"]) if len(sys.argv) in (2, 3) else sys.exit(__doc__)
