"""Every buzz of buzz-sides.csv in one table, with what two blind readers say of it (plan-look-rest.md)

    python3 buzzes.py LIST.json FOLDER     LIST as for hear.py: [[recorder, recording, [files]], ...], FOLDER: what hear.py keeps. Writes buzzes.csv, prints what is in it

Joins buzz-sides.csv, the three readings (look.csv, look-south.csv, look-rest.csv) and the tables of whales and recorders. late1_us to late4_us: how much later the sound of the beam in which the
buzz was found comes to each hydrophone, for hunt.py. No sound is needed"""

import collections
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys

import numpy as np

import buzz_sides
import way

HERE = pathlib.Path(__file__).resolve().parent
ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
READINGS = {"gulf": "look.csv", "south": "look-south.csv", "rest": "look-rest.csv"}
PLACES = {q: f"Gulf of Maine: {q}" for q in ("Northeast Channel", "Jordan Basin", "Wilkinson Basin")} | {"Gulf of Maine, second site": "Gulf of Maine: 85 km inside"}
AROUND = 45  # s before and after its track in which a whale can own a row, as in hear.py
STOPS = .25  # as in buzz_sides.py: this share of the whale's usual clicks at most goes on in the buzz


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def whales(recorders):
    """Calculated distance and depth of every whale followed, m, where its echoes gave them, and from when to when it was followed. Two whales of a recording can have the same rounded bearing"""
    out = collections.defaultdict(list)
    for rec in recorders:
        path = HERE.parent / "whale-minutes" / "whales" / f"{rec}.csv.gz"
        if path.exists():
            for r in csv.DictReader(gzip.open(path, "rt")):
                out[rec, r["recording"], r["bearing"]].append((float(r["first"]) - AROUND, float(r["last"]) + AROUND, r["range"], r["depth"]))
    return out


def delays(folder, rec, stamp, rows):
    """For each buzz of a recording: when the sound from its beam comes to the four hydrophones, in millionths of a second after the first"""
    cal, tracks = buzz_sides.listen.array(rec, stamp), collections.defaultdict(list)
    with np.load(next((pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"))) as z:
        z = {n: z[n] for n in z.files if n in ("where", "clicks", "aims", "heard")}
    for k in np.unique(z["where"][:, 0]):
        tracks[buzz_sides.bearing(z, k, cal)].append(k)

    def fits(k, second):
        """Two tracks can have the same rounded bearing: the one in whose beam a quick row begins then, else the one that was followed nearest to it"""
        w, beam = z["where"][z["where"][:, 0] == k, 1], np.flatnonzero((z["aims"][:, 0] == k) & (z["aims"][:, 1] == 0))[0]
        t = way.beam(z, beam, z["clicks"][z["clicks"][:, 0] == k, 1])[0]
        return not any(abs(t[i] - second) < .011 for i, _ in way.buzzes(t)), max(w[0] - second, second - w[-1], 0)
    for r in rows:
        t, k = float(r["second"]) + float(r["lasts"] or 0) / 2, tracks[r["bearing"]]
        k = min(k, key=lambda q: fits(q, float(r["second"]))) if len(k) > 1 else k[0]
        w = z["where"][z["where"][:, 0] == k]
        late = buzz_sides.late(np.array([np.interp(t, w[:, 1], w[:, q]) for q in (2, 3, 4)]), cal)[0]
        r["late"] = (late - late.min()) * 1e6


def main(jobs, folder):
    files = {(rec, name.split(".")[1]): f for rec, name, f in json.load(open(jobs))}
    sites = {r["recorder"]: r for p in ("whale-minutes", "pace-and-size") for r in csv.DictReader(open(HERE.parent / p / "recorders.csv"))}
    rows = table("buzz-sides.csv")
    known = whales({r["recorder"] for r in rows})
    copy_of = {(r["recorder"], r["recording"], r["bearing"]): r["same_whale_as"] for r in table("tracks.csv")}  # an echo or a second track: of which whale
    said, trusted = collections.defaultdict(list), {}
    for name, file in READINGS.items():
        for r in table(file):
            if r["kind"] == "found":
                said[r["recorder"], r["recording"], r["bearing"]].append([float(r["second"]), name, r["one"], r["two"]])
        told = (HERE / file.replace(".csv", "-said.txt")).read_text()
        trusted[name] = "none counts as a buzz for both" not in told and "The readers cannot tell" not in told
    out, lost = [], []
    for r in rows:
        key, at = (r["recorder"], r["recording"], r["bearing"]), float(r["second"])
        mine = [x for x in said[key] if abs(x[0] - at) < .0051]
        assert len(mine) == 1, (key, at, mine)
        said[key].remove(mine[0])
        out.append((r, mine[0]))
    for key, left in said.items():  # a side could not be read
        for x in left:
            lost.append(key)
            out.append((dict(recorder=key[0], recording=key[1], bearing=key[2], second=f"{x[0]:.3f}", lasts="", clicks="", level="", side="", halves="", owner="", goes_on=""), x))
    out.sort(key=lambda o: (o[0]["recorder"], o[0]["recording"], float(o[0]["second"]), o[0]["bearing"]))
    name = lambda r: f"{r['recorder']}_{r['recording']}_{float(r['second']):.2f}_{float(r['bearing']):+.1f}"

    def same(r):
        """The same sound in another beam: it overlaps in time and comes from the same side, or both belong to one whale and its echo"""
        def animal(q):
            return copy_of.get((q["recorder"], q["recording"], q["owner"])) or q["owner"]
        a, b = float(r["second"]), float(r["second"]) + float(r["lasts"] or 0)
        return [q for q, _ in near[r["recorder"], r["recording"]] if q is not r and r["side"] and q["side"] and float(q["second"]) <= b and float(q["second"]) + float(q["lasts"]) >= a
                and (abs((float(q["side"]) - float(r["side"]) + 180) % 360 - 180) <= 6 or r["owner"] and animal(q) == animal(r))]
    near = collections.defaultdict(list)
    for r, x in out:
        near[r["recorder"], r["recording"]].append((r, x))
    for (rec, stamp), k in near.items():
        delays(folder, rec, stamp, [r for r, _ in k])
    written = []
    for r, (_, reading, one, two) in out:
        rec, stamp, second = r["recorder"], r["recording"], float(r["second"])
        site = sites[rec]
        start = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") + dt.timedelta(seconds=second)
        same_whale = copy_of.get((rec, stamp, r["owner"]), "")
        k = known.get((rec, stamp, same_whale or r["owner"]), [])
        k = k if len(k) < 2 else [q for q in k if q[0] <= second <= q[1]]
        far, deep = k[0][2:] if len(k) == 1 else ("", "")
        twin = same(r)
        link = files[rec, stamp][0]
        written.append(dict(
            buzz=name(r), recorder=rec, place=PLACES.get(site["place"], site["place"]), latitude=site.get("latitude", site.get("lat", "")), longitude=site.get("longitude", site.get("lon", "")), recorder_depth_m=site["depth_m"],
            start_utc=f"{start:%Y-%m-%dT%H:%M:%SZ}", second_in_recording=f"{second:.1f}", lasts_s=f"{float(r['lasts']):.1f}" if r["lasts"] else "", clicks=r["clicks"], db_over_noise=f"{float(r['level']):.0f}" if r["level"] else "",
            side_deg=f"{float(r['side']):.0f}" if r["side"] else "", side_halves_deg=f"{float(r['halves']):.1f}" if r["halves"] else "", whale=r["owner"], same_whale_as=same_whale, whale_distance_m=far, whale_depth_m=deep,
            usual_clicks_stop="" if r["goes_on"] == "" else "yes" if float(r["goes_on"]) <= STOPS else "no", reader_one=one, reader_two=two, both_say_buzz=(both := ("yes" if one + two == "BB" else "no") if trusted[reading] else "not said"),
            firm="yes" if both == "yes" and r["goes_on"] and float(r["goes_on"]) <= STOPS else "",
            **{f"late{q + 1}_us": f"{r['late'][q]:.0f}" for q in range(4)}, reading=reading, same_sound=" ".join(sorted(name(q) for q in twin)), recording=link if link.startswith("http") else ARCHIVE + link))
    part = HERE / "buzzes.part"
    with open(part, "w", newline="") as f:
        o = csv.DictWriter(f, list(written[0]), lineterminator="\n")
        o.writeheader()
        o.writerows(written)
    part.replace(HERE / "buzzes.csv")
    assert len({w["buzz"] for w in written}) == len(written)

    def once(some):
        """Sounds, not rows: one that stands in the beams of two whales counts once"""
        seen, n = set(), 0
        for w in some:
            if w["buzz"] not in seen:
                n += 1
            seen |= {w["buzz"], *w["same_sound"].split()}
        return n
    print(f"{len(written)} rows, {len(lost)} without a side. {once(written)} sounds, if one in the beams of two whales counts once")
    for word in ("yes", "no", "not said"):
        k = [w for w in written if w["both_say_buzz"] == word]
        if k:
            print(f"a buzz for both, {word}: {len(k)} rows, {once(k)} sounds, on {len({(w['recorder'], w['start_utc'][:10]) for w in k})} days at {len({w['recorder'] for w in k})} recorders; with a known whale {sum(bool(w['whale']) for w in k)}, "
                  f"whose usual clicks stop {sum(w['usual_clicks_stop'] == 'yes' for w in k)}; with its distance {sum(bool(w['whale_distance_m']) for w in k)}")
    hours, heard = collections.Counter(), collections.defaultdict(set)
    for r in table("whales.csv"):
        if copy_of[r["recorder"], r["recording"], r["bearing"]]:
            continue
        site = sites[r["recorder"]]["place"]
        hours[PLACES.get(site, site)] += float(r["followed"]) / 3600
        heard[PLACES.get(site, site)].add((r["recorder"], r["recording"]))
    print("place: recordings with whales, hours of whales followed, rows, a buzz for both, firm, days with one for both")
    for place in sorted(hours, key=lambda q: -hours[q]):
        k = [w for w in written if w["place"] == place]
        c = [w for w in k if w["both_say_buzz"] == "yes"]
        print(f"   {place}: {len(heard[place])}, {hours[place]:.0f}, {len(k)}, {len(c)}, {sum(bool(w['firm']) for w in c)}, {len({(w['recorder'], w['start_utc'][:10]) for w in c})}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
