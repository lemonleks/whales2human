"""From what codascan.py kept to a table of codas, without any sound: python3 corpus.py OUT TABLE.csv.gz JOBS [FROM TO]

One row for each coda: when, how many clicks, the gaps between them, from where, how loud, how deep the caller, and the spacing of the pulses in its clicks, which tells one caller from another.
At the end stands how many codas the same rule finds when the directions of the clicks are dealt out anew within 20 s: so many of the rows are chance.
FROM and TO (YYYYMMDD) take only a part of the dates."""

import csv
import datetime
import gzip
import multiprocessing
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "whale-minutes")]

import find
import listen
import numpy as np
import place
import voice
from listen import lander
from find import LOUD, deal, kind

RATE = 16000  # of the cepstra, also where the recorder made 8000 samples a second
CLEAR, SIGN, HALVES = 6.0, 0.5, 0.05  # pulses: height over chance, sign of the peak, ms between both halves of the clicks
TALK, AROUND = 90.0, 12.0  # s between two codas of one conversation, degrees between their directions
FIELDS = "recorder recording talk second clicks lost gaps bearing height loud pitch pulses pulses_height depth range quiet kind".split()


def one(path):
    recorder, name = path.parent.name, path.stem
    cal = listen.ARRAYS[recorder]
    with np.load(path) as z:
        d = z["d"]
        cep, chain, times = (z[k] if k in z.files else np.zeros(0) for k in ("cepstra", "chain", "times"))
    if not 10 <= len(d) <= listen.MOST:
        return [], 0
    c, u = lander.directions(d, cal, 0)
    clicks = c[:, 0].astype(float), c[:, 1].astype(float), u, c[:, 8].astype(float)
    found = find.codas(*clicks, cal["up"], LOUD)
    rows, sixteen = [], listen.recorders()[recorder]["samples_per_s"] == "16000"
    for n, q in enumerate(x for x in found if x["echo_of"] is None and x["count"] <= find.MOST):
        k = kind(q)
        if not k:
            continue
        mine = cep[chain == n].astype(float)
        if len(mine) and abs(times[chain == n][0] - q["times"][0]) > 1e-3:
            raise ValueError(f"{name}: codascan.py and find.py do not agree")
        s, height, sign, apart = voice.voice(mine, RATE) if len(mine) else (np.nan, 0, 0, np.nan)
        clear = sixteen and height > CLEAR and sign > SIGN and apart < HALVES
        bearing, up = lander.azel(q["u"][None], cal["up"])
        depth = away = np.nan
        if np.isfinite(q["delay"]):
            deep, far, miss = place.fits([up[0]], [q["echo_height"]], [q["delay"]], cal["depth"])
            if np.sqrt((miss**2).mean()) < 3 and (up[0] + q["echo_height"]) / 2 >= place.LOWEST:
                depth, away = deep[0], far[0]
        rows.append(
            {
                "recorder": recorder,
                "recording": name.split(".")[1],
                "second": q["start"],
                "clicks": q["count"],
                "lost": q["holes"],
                "gaps": q["gaps"],
                "bearing": (bearing[0] + 270) % 360 - 180,  # 0 along the arm of hydrophone 2, as in the whale minutes
                "height": up[0],
                "loud": q["loud"],
                "pitch": q["khz"],
                "pulses": s if clear else np.nan,
                "pulses_height": height,
                "depth": depth,
                "range": away,
                "quiet": min(q["quiet_before"], q["quiet_after"]),
                "kind": k,
            }
        )
    chance = sum(kind(x) is not None for x in find.codas(*deal(*clicks), cal["up"], LOUD))
    return rows, chance


def talks(rows):
    """Numbers the conversations: codas from one direction, each less than 90 s after the last one"""
    start = lambda r: datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ").timestamp() + r["second"]
    open_ones, n = [], 0
    for r in sorted(rows, key=lambda r: (r["recorder"], start(r))):
        t = start(r)
        open_ones = [o for o in open_ones if t - o[0] <= TALK and o[3] == r["recorder"]]
        near = [
            o for o in open_ones if abs((o[1] - r["bearing"] + 180) % 360 - 180) * np.cos(np.radians(r["height"])) < AROUND and abs(o[2] - r["height"]) < AROUND
        ]
        if near:
            o = near[-1]
            o[:3] = t, r["bearing"], r["height"]
            r["talk"] = o[4]
        else:
            n += 1
            open_ones.append([t, r["bearing"], r["height"], r["recorder"], n])
            r["talk"] = n


def text(v, digits):
    return "" if not np.isfinite(v) else f"{v:.{digits}f}"


if __name__ == "__main__":
    if len(sys.argv) not in (4, 6):
        sys.exit(__doc__)
    lo, hi = sys.argv[4:] or ("0", "9")
    paths = [p for p in sorted(pathlib.Path(sys.argv[1]).glob("*/*Z.npz")) if lo <= p.stem.split(".")[1][:8] < hi]
    rows, chance = [], 0
    with multiprocessing.Pool(int(sys.argv[3])) as pool:
        for r, c in pool.imap(one, paths, chunksize=8):
            rows += r
            chance += c
    talks(rows)
    digits = dict(second=3, clicks=0, lost=0, bearing=1, height=1, loud=1, pitch=2, pulses=3, pulses_height=1, depth=0, range=0, quiet=2)
    with gzip.open(sys.argv[2], "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([" ".join(map(str, r[k])) if k == "gaps" else text(r[k], digits[k]) if k in digits else r[k] for k in FIELDS])
    clear = sum(np.isfinite(r["pulses"]) for r in rows)
    days = len({r["recording"][:8] for r in rows})
    print(
        f"{len(paths)} recordings, {len(rows)} codas on {days} days in {len({r['talk'] for r in rows})} conversations, {clear} with clear pulses; {chance} by chance"
    )
