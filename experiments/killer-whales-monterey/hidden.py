"""Do loud clicks hide the killer whales until the sperm whales fall silent? The check of a yes to question 2 in plan.md.

python3 hidden.py FILE.npz                 lays the calls of each encounter that counts for it over the hours before: over clicks, and over the rest
python3 hidden.py FILE.npz trial           all encounters with sperm whales before them, also without comparable moments (development months)
python3 hidden.py FILE.npz levels LABELS   calls confirmed by ear in April 2018, laid over clicks and over the rest, fainter and fainter (development months)
"""

import datetime
import json
import pathlib
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import monterey
import silence as s

MOST, TIMES, LEAST = 24, 8, 10  # calls of an encounter, hosts for each of them, hosts of each kind that it needs
FAINTER = (0, 6)  # dB: as they were, and as if the killer whales were twice as far away


class Laid:
    """Lays windows of 5 s with a call over other windows and asks the detector."""

    def __init__(self, first):
        self.first, self.detect, self.pool = first, monterey.Detector(), ThreadPoolExecutor(12)

    def sound(self, windows, call=False):
        """Windows are numbered from the first midnight. From those with a call the mean is taken out."""

        def one(k):
            d = self.first + datetime.timedelta(seconds=int(k) * 5)
            return monterey.sound(d.date().isoformat(), d.hour * 3600 + d.minute * 60 + d.second, 5)

        x = np.array(list(self.pool.map(one, windows)))
        return x - x.mean(axis=1, keepdims=True) if call else x

    def found(self, hosts, calls, fainter):
        """The share of the hosts in which the detector finds the call laid over them. Call number k modulo their number comes over host k."""
        x = hosts + calls[np.arange(len(hosts)) % len(calls)] * np.float32(10 ** (-fainter / 20))
        v = np.rint(np.concatenate([self.detect(x[i : i + 120].reshape(-1)) for i in range(0, len(x), 120)]) * 100).astype(int)
        orca = v[:, s.NAMES.index("orca_call")]
        return float(np.mean((orca > s.LIMIT["orca_call"]) & (orca - v[:, s.NAMES.index("humpback_song")] >= s.LEAD)))


def check(m, laid, trial=False):
    starts, (shift, long) = s.begins(m.orca), s.QUESTIONS["around the call"]
    count = s.Yardsticks(m, long, shift=shift)(starts + shift)[0]
    if trial:
        count = np.any([m.look(starts + shift, long, shift=shift)[0] for shift, long in s.QUESTIONS.values()], axis=0)
    noticed = {f: [] for f in FAINTER}
    for t in starts[count]:
        name = (laid.first + datetime.timedelta(minutes=int(t))).strftime("%Y-%m-%d %H:%M")
        rng, alarms = np.random.default_rng(zlib.crc32(name.encode())), m.alarms["orca_call"]
        near = s.around(alarms, t)
        a = rng.permutation(near[~m.is_whale[near // s.TICK]])[:MOST]  # a call found under clicks says nothing about those that clicks hide
        host = np.arange((t - 240) * s.TICK, (t - 60) * s.TICK)
        kinds = [rng.permutation(host[m.is_whale[host // s.TICK] == w])[: TIMES * len(a)] for w in (True, False)]
        if min(map(len, kinds)) < LEAST:
            print(f"{name}: {len(a)} calls without clicks, {len(kinds[0])} windows with clicks and {len(kinds[1])} without: too few", flush=True)
            continue
        calls, kinds = laid.sound(a, True), [laid.sound(k) for k in kinds]
        words = []
        for f in FAINTER:
            share = [laid.found(k, calls, f) for k in kinds]
            noticed[f].append([s.noticed(alarms, t, x) for x in share])
            words.append(f"{f} dB fainter {share[0]:.0%} and {share[1]:.0%}, noticed {noticed[f][-1][0]:.0%} and {noticed[f][-1][1]:.0%}")
        print(f"{name}: {len(a)} calls of {len(near)}, found over clicks and over the rest: " + "; ".join(words), flush=True)
    hidden = []
    for f in FAINTER:
        over, rest = np.array(noticed[f]).reshape(-1, 2).T
        hidden.append(s.hides(over, rest, count.sum()))
        print(f"{f} dB fainter: {len(over)} of {count.sum()} encounters checked, noticed over clicks {sum(over):.1f}, over the rest {sum(rest):.1f}")
    print("clicks may hide the calls, a yes does not count" if any(hidden) else "clicks do not hide the calls")


def levels(m, laid, labels):
    heard = json.loads(pathlib.Path(labels).read_text())["annotations"]
    start = laid.first.replace(tzinfo=datetime.UTC).timestamp()
    k = np.array([round(a["recording_start_utc_epoch"] + a["annotation_offset_s"] - start) // 5 for a in heard if a["label"] == 1])
    rng = np.random.default_rng(s.SEED)
    k = np.intersect1d(k, m.alarms["orca_call"])
    calls = laid.sound(rng.permutation(k[~m.is_whale[k // s.TICK]])[:60], True)
    host = np.arange(0, 30 * s.DAY * s.TICK)  # April 2018
    host = host[s.far(host // s.TICK, m.orca, s.FRESH) & (m.sum(m.there, host // s.TICK, host // s.TICK + 1) == 1)]
    kinds = [laid.sound(rng.permutation(host[m.is_whale[host // s.TICK] == w])[:480]) for w in (True, False)]
    print(f"{len(calls)} calls confirmed by ear over {len(kinds[0])} windows with clicks and {len(kinds[1])} without:")
    for f in (0, 3, 6, 9, 12, 15):
        print(f"  {f:2d} dB fainter: found {laid.found(kinds[0], calls, f):.0%} and {laid.found(kinds[1], calls, f):.0%}", flush=True)


if __name__ == "__main__":
    file, *rest = sys.argv[1:] or [""]
    if not file or rest and rest != ["trial"] and (rest[0] != "levels" or len(rest) != 2):
        sys.exit(__doc__)
    with np.load(file) as f:
        minutes, first = s.Minutes(f), datetime.datetime.fromisoformat(str(f["first"]))
    if rest[:1] == ["levels"]:
        levels(minutes, Laid(first), rest[1])
    else:
        check(minutes, Laid(first), bool(rest))
