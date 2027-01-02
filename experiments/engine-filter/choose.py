#!/usr/bin/env python3
"""Which recordings the test reads. No sound is needed, only tables of this repository and the archive's list of files.

    python3 choose.py ships.csv test.csv

ships.csv   every recording of @lemonleks' tables (T-3158, ../whale-minutes/ships-*.csv.gz) in which half or more of the 5 s blocks sound from within 20 degrees of a ship that gave its position by radio
test.csv    what is read:
  deep      all of them at Blake Escarpment and Savannah Deep that the archive holds with four microphones in one file (16,000 samples a second)
  shallow   12 at each of the five shallower places, by lot, every ship once
  whale     those in which @lemonleks' tables also have a sperm whale (T-2986). They are shown and have no vote
  quiet     30 without a ship and without a whale, by lot: no whale in T-2986, the level at 128 to 1,024 Hz in the quieter half of the recorder, no ship of T-3158 within 6 hours, none that our echo tools have read
"""
import bisect, collections, csv, datetime, gzip, json, math, pathlib, random, re, sys, urllib.parse, urllib.request

UP = pathlib.Path(__file__).resolve().parent.parent; W = UP / "whale-minutes"
STORE = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
NEAR, HALF, DEEP, EACH, QUIET, HOURS, SEED = 20., .5, 790, 12, 30, 6, 31122026
table = lambda p: list(csv.DictReader(gzip.open(p, "rt") if p.suffix == ".gz" else open(p)))
when = lambda s: datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ")


def bearing(a, b): return math.degrees(math.atan2(a, b)) % 360


def ships():
    R = {r["recorder"]: r for r in table(W / "recorders.csv")}; way, about, heard = collections.defaultdict(list), {}, collections.defaultdict(list); o = []
    for r in table(W / "ships-passed.csv.gz"): k = r["recorder"], r["recording"], r["ship"]; way[k].append((float(r["second"]), float(r["east"]), float(r["north"]))); about[k] = r["length"], r["knots"]
    for r in table(W / "ships-heard.csv.gz"): heard[r["recorder"], r["recording"]].append((float(r["second"]), bearing(float(r["y"]), float(r["x"]))))
    for (rec, stamp, ship), p in sorted(way.items()):
        if (rec, stamp) not in heard or not R[rec]["north"]: continue
        p.sort(); t = [q[0] for q in p]; north = float(R[rec]["north"]); on = blocks = 0; near = math.inf
        for s, b in heard[rec, stamp]:
            i = bisect.bisect(t, s)
            if i in (0, len(t)): continue
            f = (s - t[i - 1]) / ((t[i] - t[i - 1]) or 1); e, n = (p[i - 1][q] + f * (p[i][q] - p[i - 1][q]) for q in (1, 2)); near = min(near, math.hypot(e, n)); blocks += 1; on += abs((b - north - bearing(e, n) + 180) % 360 - 180) <= NEAR
        if blocks and on >= HALF * blocks: o.append(dict(recorder=rec, recording=stamp, place=R[rec]["place"], depth_m=int(float(R[rec]["depth_m"])), ship=ship, length_m=about[rec, stamp, ship][0], knots=about[rec, stamp, ship][1], nearest_m=round(near), blocks_from_ship=on, blocks=blocks))
    return o, R


def store(rec):
    """The four-channel files of one recorder: time -> (name, bytes, MD5)."""
    o, page = {}, ""; site, amar = rec[:3].lower(), rec.split("-")[1]
    folder = f"amar{amar}" if rec == "VAC2018-510" else f"adeon_{site}_amar{amar}"       # that one has a folder name of its own
    while True:
        q = json.load(urllib.request.urlopen(STORE + urllib.parse.urlencode(dict(prefix=f"adeon/audio/{site}/{folder}.1-2-3-4.16/audio/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))), timeout=90))
        for f in q.get("items", []):
            m = re.search(r"\.(\d{8}T\d{6}Z)\.flac$", f["name"])
            if m: o[m[1]] = f["name"], int(f["size"]), f["md5Hash"]
        page = q.get("nextPageToken")
        if not page: return o


def write(p, R):
    with open(p, "w", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(R)


def main(all_ships, test):
    S, R = ships(); write(all_ships, S); rng = random.Random(SEED); F = {rec: store(rec) for rec in sorted({s["recorder"] for s in S})}; S = [s for s in S if s["recording"] in F[s["recorder"]]]; o = []
    whales = {(p.name[:-7], r["recording"]) for p in (W / "minutes").glob("*.csv.gz") for r in table(p)}
    own = {(r["recorder"], r["stamp"]) for n in ("known", "new") for p in (UP / "one-against-four" / n).glob("*.csv") for r in table(p) if "stamp" in r} | {tuple(r["recording"].rsplit("_", 1)) for r in table(UP / "echo-version-4" / "new" / "atlantic-recordings.csv.gz")}
    assert not own & {(s["recorder"], s["recording"]) for s in S}, "our echo tools have read one of these"
    o += [dict(kind="whale", **s) for s in S if (s["recorder"], s["recording"]) in whales]; rest = [s for s in S if (s["recorder"], s["recording"]) not in whales]; o += [dict(kind="deep", **s) for s in rest if s["depth_m"] >= DEEP]
    for place in sorted({s["place"] for s in rest if s["depth_m"] < DEEP}):
        q = [s for s in rest if s["place"] == place]; rng.shuffle(q); had = {s["ship"] for s in o}; n = 0
        for s in q:
            if n < EACH and s["ship"] not in had: had.add(s["ship"]); o.append(dict(kind="shallow", **s)); n += 1
    listed = collections.defaultdict(list)
    for r in {(r["recorder"], r["recording"]) for r in table(W / "ships-passed.csv.gz")}: listed[r[0]].append(when(r[1]))
    calm = {}
    for rec in F:
        if not F[rec]: continue
        T = table(W / "recordings" / f"{rec}.csv.gz"); level = lambda r: sum(float(r[k]) for k in ("hz128", "hz256", "hz512", "hz1024")); half = sorted(map(level, T))[len(T) // 2]
        calm[rec] = [r for r in T if r["whales"] == "0" and float(r["seconds"]) >= 290 and level(r) < half and r["recording"] in F[rec] and (rec, r["recording"]) not in own and all(abs((when(r["recording"]) - x).total_seconds()) >= HOURS * 3600 for x in listed[rec])]; rng.shuffle(calm[rec])
    days, n = set(), 0
    while n < QUIET:
        for rec in sorted(calm):
            while calm[rec] and n < QUIET:
                r = calm[rec].pop()
                if r["recording"][:8] in days: continue
                days.add(r["recording"][:8]); n += 1; o.append({**dict.fromkeys(o[0], ""), "kind": "quiet", "recorder": rec, "recording": r["recording"], "place": R[rec]["place"], "depth_m": int(float(R[rec]["depth_m"]))}); break
    for r in o: r["file"], r["bytes"], r["md5"] = F[r["recorder"]][r["recording"]]
    write(test, o)
    for k in ("deep", "shallow", "whale", "quiet"): q = [r for r in o if r["kind"] == k]; print(f"{k}: {len(q)} recordings, {len({r['ship'] for r in q} - {''})} ships, {len({r['recording'][:8] for r in q})} dates, {len({(r['recorder'], r['recording'][:8]) for r in q})} recorder-days, {len({r['recorder'] for r in q})} recorders, ship within 5 km in {sum(r['nearest_m'] != '' and r['nearest_m'] < 5000 for r in q)}, {sum(r['bytes'] for r in q) / 1e9:.2f} GB")


if __name__ == "__main__": main(*sys.argv[1:])
