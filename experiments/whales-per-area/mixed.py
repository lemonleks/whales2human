"""If a whale that clicks nearby is there, is it followed, and at the right distance? python3 mixed.py DISTANCES.csv SAMPLE.csv.gz RECORDINGS.json.gz,SAMPLE.json.gz MIXED.csv FOUND OUT [PROCESSES]

The sound of a recording with one whale nearer than 5 km is added to the sound of a drawn recording of the same recorder, one from December to May and one from June to November for each whale.
Then all goes the usual way (hear.py of ../whale-distances). The sea of both recordings adds up, so it is a little harder than real life. MIXED.csv says which whale was put where"""

import csv
import gzip
import multiprocessing
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "whale-distances"))
import stack
from places import listen, recordings

FAR, MOST = 5000, 40  # m, whales of each recorder
plain, held = listen.sound, {}


def both(parts):
    """The sum of two recordings, as long as the shorter one. It is asked for twice, by listen.py and by stack.py"""
    if parts not in held:
        held.clear()
        (x, rate), (y, other) = (plain([p]) for p in parts)
        assert rate == other
        n = min(x.shape[1], y.shape[1])
        held[parts] = (x[:, :n] - x[:, :n].mean(1, keepdims=True)) + (y[:, :n] - y[:, :n].mean(1, keepdims=True)), rate
    return held[parts]


listen.sound = both


def one(job):
    recorder, name, parts, found, out = job
    parts = tuple(map(tuple, parts))
    return listen.one((recorder, name, parts, found)) or stack.one((recorder, name, parts, found, out))


if __name__ == "__main__":
    distances, sample, lists, table, found, out = sys.argv[1:7]
    found, out = pathlib.Path(found), pathlib.Path(out)
    files = {(r, n.split(".")[1]): (n, p[0]) for f in lists.split(",") for r, n, p in recordings(f)}
    w = pd.read_csv(distances, dtype={"recorder": str})
    w = w[w.groupby(["recorder", "recording"]).whale.transform("size") == 1]
    s = pd.read_csv(gzip.open(sample, "rt"), dtype={"recorder": str})
    s = s[s.why == "drawn"]
    s["season"] = np.where(s.recording.str[4:6].astype(int).between(6, 11), "June to November", "December to May")
    rng, jobs, rows = np.random.default_rng(3), [], []
    for recorder, g in w[(w.distance < FAR) & w.recorder.isin(s.recorder)].groupby("recorder"):
        some = g.sample(min(MOST, len(g)), random_state=3)
        for season in ("December to May", "June to November"):
            hosts = s[(s.recorder == recorder) & (s.season == season)].recording.to_numpy()
            for r, host in zip(some.itertuples(), rng.choice(hosts, len(some), replace=False)):
                a, b = files[recorder, host], files[recorder, r.recording]
                jobs.append((recorder, f"{a[0]}.{r.recording}", [a[1], b[1]], found, out))
                rows.append((recorder, host, season, r.recording, r.whale, r.bearing, getattr(r, "_4"), r.to, r.distance, r.low, r.high))
        (out / recorder).mkdir(parents=True, exist_ok=True)
        (found / recorder).mkdir(parents=True, exist_ok=True)
    with open(table, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [("recorder", "host", "season", "giver", "whale", "bearing", "from", "to", "distance", "low", "high"), *rows]
        )
    with multiprocessing.Pool(int((sys.argv[7:] or [1])[0]), maxtasksperchild=20) as pool:
        wrong = [e for e in pool.imap_unordered(one, jobs) if e]
    print(len(jobs), "mixtures,", len(wrong), "problems", *wrong[:5], sep="\n")
