"""The certain buzzes of the Gulf of Maine, each heard again: from which side do its own clicks come, which of the whales followed at that time is there, and do that one's loud usual clicks stop?

    python3 gulf-buzzes.py FOLDER SOUND     FOLDER: outputs of hear.py. SOUND: the recordings, fetched if they are not there (67, 3.4 GB). Writes gulf-buzzes.csv

Sides and owners as in buzz_sides.py. Firm: the whale is known and its loud usual clicks stop in the buzz. Lengths under 11 m are not given: at four of the six buzzes that had one the first and the second
half of the whale's clicks give two different spacings of the pulses, 2.4 and 4.8 ms or 2.8 and 4.7"""

import csv
import datetime as dt
import pathlib
import sys
import urllib.request

import numpy as np
import soundfile

from buzz_sides import FS, NEAR, bearing, lander, late, listen, owner, read, tables

HERE = pathlib.Path(__file__).resolve().parent
FILES = "https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/"
WHERE = {"2022": ("aeon1/aeon_aeon1_amar511", "wav"), "2023": ("aeon1-nec/aeon_aeon1-nec_amar700", "flac"), "2024": ("aeon1-nec/aeon_aeon1-nec_amar370", "flac"),
         "AE22023-705": ("aeon2-ecs/aeon_aeon2-ecs_amar705", "flac"), "AEON2-507": ("aeon2/aeon_aeon2_amar507", "flac"), "AEON2ECS-507": ("aeon2-ecs/aeon_aeon2-ecs_amar507", "flac"),
         "AEON4-504": ("aeon4/aeon_aeon4_amar504", "wav"), "AEON4JOB-929": ("aeon4-job/aeon_aeon4-job_amar929", "flac")}


def metres(ms):
    return 4.833 + 1.453 * ms - .001 * ms**2 if ms < 4.25 else 1.257 * ms + 5.736


# degrees from north = SIGN * side of the array + DEGREES, from ships that passed (T-3158, ../whale-distances)
NORTH = {"2022": (-1, -128.1), "2023": (-1, -33.2), "2024": (-1, -127.1), "AEON2-507": (1, 95.7), "AEON2ECS-507": (1, 75.2), "AE22023-705": (1, -86.9), "AEON4-504": (1, -12.9), "AEON4JOB-929": (1, 9.4)}


def by_chance(aim, cal):
    """A beam also lets through what comes from beside it. Of the directions along the horizon from which it does (likeness 0.7 or more, 4 to 7.6 kHz, as way.py asks): how many are less than 3 degrees off?"""
    f, d = np.arange(4000, 7601, 100.), np.radians(np.arange(-90, 90.5, .5))
    v = np.cos(d)[:, None] * aim + np.sin(d)[:, None] * np.cross(cal["up"], aim)
    turn = late(v, cal) - late(aim, cal)
    heard = (np.abs(np.exp(2j * np.pi * f * turn[..., None]).sum(1)) ** 2).mean(1) / 16 >= .7
    return np.mean(np.abs(np.degrees(d[heard])) < 3)


def piece(file, first, last):
    """The four hydrophones between two seconds, and at which second it begins"""
    first = max(int(first * FS), 0)
    return soundfile.read(file, start=first, frames=int(last * FS) - first, always_2d=True)[0].T, first / FS


def main(folder, store):
    sites = {r["recorder"]: r for p in ("whale-minutes", "pace-and-size") for r in csv.DictReader(open(HERE.parent / p / "recorders.csv"))}
    long = {}
    for r in csv.DictReader(open(HERE / "whales.csv")):
        long[r["recorder"], r["recording"], r["bearing"]] = r["pulses"]
    out, others, apart, chance = [], [], [], []
    for r in sorted((r for r in csv.DictReader(open(HERE / "look.csv")) if r["kind"] == "found" and r["one"] + r["two"] == "BB"), key=lambda r: (r["recorder"], r["recording"])):
        rec, stamp = r["recorder"], r["recording"]
        path = next((pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"))
        link = f"{FILES}{WHERE[rec][0]}.1-2-3-4.16000/audio/{path.stem.split('.')[0]}.{stamp}.{WHERE[rec][1]}"
        file = pathlib.Path(store) / link.rsplit("/", 1)[1]
        if not file.exists():
            urllib.request.urlretrieve(link, file)
        cal = listen.array(rec, stamp)
        with np.load(path) as z:
            z = {n: z[n] for n in z.files}
        k = next(k for k, (whale, aside, *_) in enumerate(z["aims"]) if not aside and bearing(z, whale, cal) == r["bearing"])
        second = float(r["second"])
        x, first = piece(file, second - 45, second + 90)
        t, v, own, halves, fit, near, whales = read(z, x, first, cal, k, second)
        chance.append(by_chance(whales[int(np.searchsorted(np.unique(z["where"][:, 0]), z["aims"][k, 0]))], cal))
        sure, mine = halves <= NEAR, owner(halves, near)
        far = [q[2] <= .25 for q in near if sure and q[0] > 15 and np.isfinite(q[2])]
        others += far
        if mine and np.isfinite(mine[2]) and far:
            apart.append((mine[2] <= .25, far, stamp[:8]))
        ms = long.get((rec, stamp, bearing(z, mine[1], cal)), "") if mine else ""
        ms = ms if ms and metres(float(ms)) >= 11 else ""
        azimuth, height = lander.azel(own[None], cal["up"])
        start = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") + dt.timedelta(seconds=float(t[0]))
        ways = late(own, cal)[0]
        out.append(dict(start_utc=start.strftime("%Y-%m-%dT%H:%M:%SZ"), place={"Gulf of Maine, second site": "85 km inside"}.get(sites[rec]["place"], sites[rec]["place"]), recorder=rec, latitude=sites[rec]["latitude"],
                        longitude=sites[rec]["longitude"], depth_m=sites[rec]["depth_m"], second_in_recording=f"{t[0]:.1f}", lasts_s=f"{t[-1] - t[0]:.1f}", clicks=len(t), gap_s=f"{np.percentile(np.diff(t), 20):.3f}",
                        db_over_noise=f"{np.median(v):.0f}", bearing=f"{(NORTH[rec][0] * float(np.squeeze(tables.compass(azimuth))) + NORTH[rec][1]) % 360:.0f}" if sure else "", height=f"{float(np.squeeze(height)):.0f}" if sure else "", halves_deg=f"{halves:.1f}", fit=f"{fit:.2f}",
                        nearest_whale_deg=f"{near[0][0]:.1f}" if sure and near else "", next_whale_deg=f"{near[1][0]:.1f}" if sure and len(near) > 1 else "", whose="known" if mine else "not known",
                        usual_clicks_stop="" if not mine else "not known" if np.isnan(mine[2]) else "yes" if mine[2] <= .25 else "no", whale_m=f"{metres(float(ms)):.1f}" if ms else "",
                        firm="yes" if mine and mine[2] <= .25 else "", picture=r["number"],
                        **{f"late{q + 1}_us": f"{(ways[q] - ways.min()) * 1e6:.0f}" for q in range(4)}, recording=link))
    out.sort(key=lambda r: r["start_utc"])
    with open(HERE / "gulf-buzzes.csv", "w", newline="") as f:
        o = csv.DictWriter(f, out[0], lineterminator="\n")
        o.writeheader()
        o.writerows(out)
    report(out, others, apart, chance)


def report(out, others, apart, chance):
    def days(k):
        return len({(r["recorder"], r["start_utc"][:10]) for r in k})
    def separate(k):
        ends = []  # recording, start of the last row, side
        for name, a, g in sorted((r["recording"], float(r["second_in_recording"]), float(r["bearing"])) for r in k):
            same = [e for e in ends if e[0] == name and a - e[1] < 15 and abs((g - e[2] + 180) % 360 - 180) <= 6]
            if same:
                same[0][1:] = a, g
            else:
                ends.append([name, a, g])
        return len(ends)
    sure, known, firm = [r for r in out if r["bearing"] != ""], [r for r in out if r["whose"] == "known"], [r for r in out if r["firm"]]
    print(f"{len(out)} buzzes that both readers call certain, {separate(out)} if those less than 15 s apart from the same side count once, on {days(out)} days. Side sure in {len(sure)}")
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 6), (6, 15), (15, 181)):
        print(f"   nearest whale {a} to {b} degrees off: {sum(r['nearest_whale_deg'] != '' and a <= float(r['nearest_whale_deg']) < b for r in sure)}")
    print(f"   less than 3 degrees: {sum(r['nearest_whale_deg'] != '' and float(r['nearest_whale_deg']) < 3 for r in sure)}. If the sounds came evenly from all along the horizon that such a beam lets through, it would be {np.mean(chance):.0%}")
    print(f"The whale is known for {len(known)} on {days(known)} days. Its loud usual clicks stop in {sum(r['usual_clicks_stop'] == 'yes' for r in known)} of {sum(r['usual_clicks_stop'] in ('yes', 'no') for r in known)}. Those of whales more than 15 degrees off in {sum(others)} of {len(others)}")
    print(f"   where both can be read: its own in {sum(x[0] for x in apart)} of {len(apart)}, the others in {sum(sum(x[1]) for x in apart)} of {sum(len(x[1]) for x in apart)}. By day " + ", ".join(
        f"{d}: {sum(x[0] for x in apart if x[2] == d)}/{sum(x[2] == d for x in apart)} and {sum(sum(x[1]) for x in apart if x[2] == d)}/{sum(len(x[1]) for x in apart if x[2] == d)}" for d in sorted({x[2] for x in apart})))
    print(f"Firm: {len(firm)}, {separate(firm)} if those less than 15 s apart from the same side count once, on {days(firm)} days. Without the three days with the most buzzes {sum(r['start_utc'][:10] not in ('2022-04-26', '2023-06-23', '2023-07-22') for r in firm)}")
    pairs = [(x, y) for x in out for y in out if x["recording"] == y["recording"] and 0 <= float(y["second_in_recording"]) - float(x["second_in_recording"]) < float(x["lasts_s"]) + 5 and abs((float(x["bearing"]) - float(y["bearing"]) + 180) % 360 - 180) > 15]
    print("Two whales, the second buzz begins in the first or less than 5 s after it: " + ", ".join(f"{x['start_utc']} {x['bearing']} and {y['bearing']} degrees" for x, y in pairs))
    for name, k in (("all", out), ("firm", firm)):
        m, big = [float(r["whale_m"]) for r in k if r["whale_m"]], [r for r in k if r["whale_m"] and float(r["whale_m"]) >= 12.5]
        print(f"Length read for {len(m)} of {name}: middle {np.median(m):.1f} m, 12.5 m or longer {len(big)} on {days(big)} days")
        for place in ("Jordan Basin", "85 km inside", "Northeast Channel"):
            q = [r for r in k if r["place"] == place]
            if q:
                print(f"   {place}: {len(q)} on {days(q)} days, months " + " ".join(sorted({r["start_utc"][5:7] for r in q})) + f", from {min(r['start_utc'][5:10] for r in q)} to {max(r['start_utc'][5:10] for r in q)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
