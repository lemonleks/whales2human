"""If a whale that clicks nearby is there, is it followed? python3 planted.py planted.csv DISTANCES.csv SAMPLE.csv.gz FOUND ...

The clicks of a whale nearer than 5 km that was alone in its recording, and their echoes, are put among the clicks of drawn recordings (draw.py) of the same recorder, two from December to
May and two from June to November. They keep their times, directions and loudness. Those that the sea there would have hidden are left out, and of two within 8 ms the louder one stays, as in
../whale-minutes/planted.py. Counted are the minutes for which the whale is followed there, against those in its own recording."""

import csv
import gzip
import multiprocessing
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "whale-distances"))
from places import listen, tables

FAR, EACH = 5000, 2  # m; recordings for each whale and season
LEAST = 10 * np.log10(15)  # dB over the noise, the limit of lander.detect
long = lambda s: (s[-1] - s[0]) / 60 + 1  # minutes, each window is one minute long


def load(path):
    with np.load(path) as z:
        return z["d"], z["noise"]


def one(job):
    recorder, giver, whale, distance, host, season, mine_path, host_path = job
    (d, noise), (e, back) = load(mine_path), load(host_path)
    cal = listen.array(recorder, giver)
    s, _, t = tables.alone(listen.whales(d, cal, len(noise)))[whale]
    own = d[np.isin(d[:, 0], t.astype("f4")) | np.isin(d[:, 0], listen.echoes(d, cal))].copy()
    own = own[own[:, 0] < len(back) - 0.05]
    there = s[s <= len(back) - 30]  # as much of it as has room there
    if len(there) < 5:
        return None
    level = back[np.minimum(own[:, 0].astype(int), len(back) - 1)]
    own[:, 1] += own[:, 5] - level
    own[:, 5] = level
    own = own[np.isfinite(own[:, 1]) & (own[:, 1] >= LEAST)]
    both, mine = np.concatenate([own, e]), np.r_[np.ones(len(own), bool), np.zeros(len(e), bool)]
    o = np.argsort(both[:, 0], kind="stable")
    both, mine = both[o], mine[o]
    while len(close := np.flatnonzero(np.diff(both[:, 0]) < 0.008)):
        gone = np.where(both[close, 1] < both[close + 1, 1], close, close + 1)
        both, mine = np.delete(both, gone, 0), np.delete(mine, gone)
    ours = both[mine, 0]
    found = [long(s) for s, _, t in tables.alone(listen.whales(both, listen.array(recorder, host), len(back))) if np.isin(t.astype("f4"), ours).mean() >= 0.5]
    fine = back[np.isfinite(back)]
    return (
        recorder,
        giver,
        whale,
        distance,
        host,
        season,
        f"{np.median(fine):.1f}" if len(fine) else "",
        f"{long(there):.1f}",
        f"{min(sum(found), long(there)):.1f}",
    )


if __name__ == "__main__":
    out, distances, sample, *folders = sys.argv[1:]
    paths = {}
    for folder in folders:
        for p in pathlib.Path(folder).glob("*/*Z.npz"):
            paths.setdefault((p.parent.name, p.name.split(".")[1]), p)
    w = pd.read_csv(distances, dtype={"recorder": str})
    w = w[w.groupby(["recorder", "recording"]).whale.transform("size") == 1]
    s = pd.read_csv(gzip.open(sample, "rt"), dtype={"recorder": str})
    s = s[(s.why == "drawn") & [k in paths for k in zip(s.recorder, s.recording)]]
    s["season"] = np.where(s.recording.str[4:6].astype(int).between(6, 11), "June to November", "December to May")
    hosts, rng, jobs = {k: g.recording.to_numpy() for k, g in s.groupby(["recorder", "season"])}, np.random.default_rng(1), []
    for r in w[(w.distance < FAR) & w.recorder.isin(s.recorder)].itertuples():
        if (r.recorder, r.recording) in paths:
            for season in ("December to May", "June to November"):
                for host in rng.choice(hosts[r.recorder, season], EACH, replace=False):
                    jobs.append((r.recorder, r.recording, r.whale, r.distance, host, season, paths[r.recorder, r.recording], paths[r.recorder, host]))
    with multiprocessing.Pool(6) as pool:
        rows = [r for r in pool.imap(one, jobs, chunksize=8) if r]
    head = ["recorder", "giver", "whale", "distance", "host", "season", "noise", "minutes", "followed"]
    with open(out, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *rows])
    t = pd.DataFrame(rows, columns=head).astype({"minutes": float, "followed": float, "distance": float})
    t["place"] = t.recorder.map({"2022": "entrance", "2023": "entrance", "2024": "entrance"}).fillna(
        t.recorder.map(lambda r: "Jordan Basin" if r.startswith("AEON4") else "85 km inside")
    )
    print("Share of the minutes in which a planted whale is followed again; share of the whales that are followed at all; how many")
    for keys, g in t.groupby(["place", "season"]):
        near, far = g[g.distance < 3000], g[g.distance >= 3000]
        print(
            f"  {keys[0]:13s} {keys[1]:17s} {g.followed.sum() / g.minutes.sum():.2f} {np.mean(g.followed > 0):.2f} {len(g):5d} | under 3 km {near.followed.sum() / max(near.minutes.sum(), 1):.2f} | 3 to 5 km {far.followed.sum() / max(far.minutes.sum(), 1):.2f}"
        )
