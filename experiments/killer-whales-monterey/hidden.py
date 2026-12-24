"""Do loud clicks hide the killer whales until the sperm whales fall silent? The check of a yes in plan.md.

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


def main(file, trial=False):
    with np.load(file) as f:
        m, first = s.Minutes(f), datetime.datetime.fromisoformat(str(f["first"]))
    starts, count = s.begins(m.orca), np.zeros(len(s.begins(m.orca)), bool)
    for shift, long in s.QUESTIONS.values():
        count |= m.look(starts + shift, long)[0] if trial else s.Yardsticks(m, long)(starts + shift)[0]
    detect, noticed = monterey.Detector(), []

    def sound(k):
        d = first + datetime.timedelta(seconds=int(k) * 5)
        return monterey.sound(d.date().isoformat(), d.hour * 3600 + d.minute * 60 + d.second, 5)

    def found(x):
        v = np.rint(detect(x.reshape(-1).astype(np.float32)) * 100).astype(int)
        orca = v[:, s.NAMES.index("orca_call")]
        return float(np.mean((orca > s.LIMIT["orca_call"]) & (orca - v[:, s.NAMES.index("humpback_song")] >= s.LEAD)))

    for t in starts[count]:
        name = (first + datetime.timedelta(minutes=int(t))).strftime("%Y-%m-%d %H:%M")
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        a = m.alarms["orca_call"]
        a = rng.permutation(a[(a >= (t - 60) * s.TICK) & (a < (t + 60) * s.TICK)])[:MOST]
        host = np.arange((t - 240) * s.TICK, (t - 60) * s.TICK)
        kinds = [rng.permutation(host[m.is_whale[host // s.TICK] == w])[: TIMES * len(a)] for w in (True, False)]
        if min(map(len, kinds)) < LEAST:
            print(f"{name}: {len(a)} alarms, {len(kinds[0])} windows with clicks and {len(kinds[1])} without: too few", flush=True)
            continue
        with ThreadPoolExecutor(12) as p:
            calls = np.array(list(p.map(sound, a)))
            calls -= calls.mean(axis=1, keepdims=True)
            share = [found(np.array(list(p.map(sound, k))) + calls[np.arange(len(k)) % len(a)]) for k in kinds]
        noticed.append([s.noticed(m.alarms["orca_call"], t, x) for x in share])
        print(
            f"{name}: {len(a)} alarms, found over clicks {share[0]:.0%} of {len(kinds[0])}, over the rest {share[1]:.0%} of {len(kinds[1])}; "
            f"noticed as an encounter {noticed[-1][0]:.0%} and {noticed[-1][1]:.0%}",
            flush=True,
        )
    over, rest = np.array(noticed).reshape(-1, 2).T
    print(
        f"{len(over)} of {count.sum()} encounters checked, noticed over clicks {sum(over):.1f}, over the rest {sum(rest):.1f}: "
        + ("clicks may hide the calls, a yes does not count" if s.hides(over, rest, count.sum()) else "clicks do not hide the calls")
    )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] == ["trial"]) if len(sys.argv) in (2, 3) else sys.exit(__doc__)
