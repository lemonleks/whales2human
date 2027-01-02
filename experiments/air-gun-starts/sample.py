"""From the sound at NOAA to the rows of the tables: eight long recordings and the 64 s after each, 143 MB, a minute. None is kept

python3 sample.py         fetches the files of sample.csv and holds each against its SHA-256 before it is read. Then the finder of T-2565 reads the shots and the whales, loud.py how loud the
                          sea and the whale are in each minute, and wide.py the 64 s, all three as they are. Stops if a number is not the one of stnNN.csv.gz, minutes.csv.gz or wide.csv
python3 sample.py make    how sample.csv was made: by lot two recordings before a start with a loud whale and two without any, and the same after it, each four from other stations
"""

import csv
import gzip
import hashlib
import json
import sys
import urllib.parse
import urllib.request

import numpy as np

# isort: split
import loud
import starts as s
import wide

g = s.g
BUCKET = "https://storage.googleapis.com/"


def rows(name):
    path = s.HERE / name
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        return list(csv.DictReader(f))


def by_recording():
    """The minutes of each recording, and whether one has a loud whale, none has any, or neither"""
    by = {}
    for r in rows("minutes.csv.gz"):
        by.setdefault((r["station"], r["day"], r["clock"], int(r["place"])), []).append(r)
    kinds = {k: "loud" if any(r["whale"] and float(r["whale"]) >= float(r["sea"]) + s.LOUD for r in v) else "none" if not any(r["whale"] for r in v) else "" for k, v in by.items()}
    return by, kinds


def make():
    by, kinds = by_recording()
    short = {(h["station"], h["day"], h["clock"]): names for _, (h, names) in wide.jobs(s.STATIONS)}
    long = {(h["station"], h["day"], h["clock"]): names for _, (h, names, *_) in loud.jobs(s.STATIONS, None)}
    rng, out = np.random.default_rng([s.SEED, 7]), []
    keys = sorted(by)
    for kind in ("loud", "none"):
        left = set(s.STATIONS)
        for after in (False, False, True, True):
            k = next(k for k in (keys[i] for i in rng.permutation(len(keys))) if kinds[k] == kind and (k[3] >= 0) == after and k[0] in left and short[k[:3]][k[3] + s.SIDE])
            left.discard(k[0])
            row = [*k, kind]
            for name in (long[k[:3]][k[3] + s.SIDE], short[k[:3]][k[3] + s.SIDE]):
                about = json.load(urllib.request.urlopen(f"{BUCKET}storage/v1/b/{g.a.BUCKET}/o/{urllib.parse.quote(name, safe='')}", timeout=60))
                url = f"{BUCKET}{g.a.BUCKET}/{urllib.parse.quote(name)}?generation={about['generation']}"
                raw = urllib.request.urlopen(url, timeout=300).read()
                row += [name, url, len(raw), hashlib.sha256(raw).hexdigest()]
            out.append(row)
    with open(s.HERE / "sample.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("station day clock place whale long_name long_url long_bytes long_sha256 short_name short_url short_bytes short_sha256".split())
        w.writerows(out)


def same(what, here, there):
    if here != there:
        raise SystemExit(f"{what}: {here} here, {there} in the table")


def main():
    (minutes, kinds), short, held = by_recording(), {(r["station"], r["day"], r["clock"], int(r["place"])): r for r in rows("wide.csv")}, {}
    g.a.fetch = held.__getitem__  # nothing else can be read
    text = lambda *v: ["" if x is None else str(x) for x in v]
    for r in rows("sample.csv"):
        for k in ("long", "short"):
            raw = urllib.request.urlopen(r[k + "_url"], timeout=300).read()
            if hashlib.sha256(raw).hexdigest() != r[k + "_sha256"] or len(raw) != int(r[k + "_bytes"]) or f"/{urllib.parse.quote(r[k + '_name'])}?" not in r[k + "_url"]:
                raise SystemExit(f"{r[k + '_url']} is not the file of sample.csv")
            held[r[k + "_name"]] = raw
        name, key = r["long_name"], (r["station"], r["day"], r["clock"], int(r["place"]))
        same(f"{name}, loud whale or none", kinds.get(key), r["whale"])
        recorder, _, stamp, _ = name.split("/")[-1].split(".")
        day, clock = f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}", stamp[9:15]
        x = g.work((r["station"], day, name))
        state = s.SHOTS if g.has_shots(x) else s.NONE if len(x["shots"]) < g.FEW else s.UNCLEAR
        row = next(q for q in rows(f"{r['station']}.csv.gz") if (q["recorder"], q["day"], q["clock"]) == (recorder, day, clock))
        whales = sum(map(bool, x["pieces"]))
        same(f"{name}, shots and whales", text(int(state), x["loud"], x["leak"], whales, len(x["pieces"])), [row[c] for c in ("shots", "loud", "leak", "whale", "pieces")])
        _, (t, env) = g.levels(*g.read(name))
        here = []
        for i, w in enumerate(g.pieces(t)):
            floor, found = loud.background(t[w], env[w]), loud.whale(t[w], env[w], g.number(name) + i)
            here.append([round(loud.db(floor), 2), round(loud.db(floor) + loud.strongest(found[1]), 2) if found else None])
        same(f"{name}, the minutes", here, [[float(m["background"]), float(m["whale"]) if m["whale"] else None] for m in minutes[key]])
        same(f"{r['short_name']}", text(*wide.ear(r["short_name"])), [short[key][c] for c in ("clicks", "deep", "leak", "background")])
        held.clear()
        print(
            f"{r['station']} {day} {clock}, {'with shots' if int(r['place']) >= 0 else 'before the shots'}: both SHA-256 right, {len(x['shots'])} shots, a whale in {whales} of 11 minutes, {short[key]['clicks']} clicks of one in the 64 s after it, as in the tables"
        )


if __name__ == "__main__":
    make() if sys.argv[1:] == ["make"] else main()
