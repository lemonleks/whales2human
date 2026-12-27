"""The certain buzzes of the Gulf of Maine, each heard again: from which side do its own clicks come, which of the whales followed at that time is there, and do that one's loud usual clicks stop?

    python3 gulf.py FOLDER SOUND     FOLDER: outputs of hear.py. SOUND: the recordings, fetched if they are not there (67, 3.4 GB). Writes gulf-buzzes.csv

A side is the direction in which the four hydrophones add up best over all clicks of the buzz. It is sure if both halves of the clicks agree to 3 degrees.
The usual clicks of each whale, from 40 s before the buzz to 40 s after it, are read in the same way. A buzz belongs to a whale if that one was read so, is 3 degrees or less from it, and every other
one is at least 3 degrees farther and twice as far. Firm: the whale is known and its loud usual clicks stop in the buzz. Lengths under 11 m are not given: at four of the six buzzes that had one the
first and the second half of the whale's clicks give two different spacings of the pulses, 2.4 and 4.8 ms or 2.8 and 4.7"""

import csv
import datetime as dt
import pathlib
import sys
import urllib.request

import numpy as np

import way

HERE = pathlib.Path(__file__).resolve().parent
sys.path[1:1] = [str(HERE.parent / "whale-minutes"), str(HERE.parent / "pace-and-size")]
from rows import listen, tables  # noqa: E402

lander = listen.lander
FS, W = lander.FS, 24
FREQ = np.fft.rfftfreq(2 * W, 1 / FS)
USED = (FREQ >= 1500) & (FREQ <= 7600)
LAG = np.arange(-900, 901) * 1e-6
NEAR, FAR = 3, 3  # degrees
FILES = "https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/"
WHERE = {"2022": ("aeon1/aeon_aeon1_amar511", "wav"), "2023": ("aeon1-nec/aeon_aeon1-nec_amar700", "flac"), "2024": ("aeon1-nec/aeon_aeon1-nec_amar370", "flac"),
         "AE22023-705": ("aeon2-ecs/aeon_aeon2-ecs_amar705", "flac"), "AEON2-507": ("aeon2/aeon_aeon2_amar507", "flac"), "AEON2ECS-507": ("aeon2-ecs/aeon_aeon2-ecs_amar507", "flac"),
         "AEON4-504": ("aeon4/aeon_aeon4_amar504", "wav"), "AEON4JOB-929": ("aeon4-job/aeon_aeon4-job_amar929", "flac")}


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def sphere():
    n = 12000
    z = 1 - (2 * np.arange(n) + 1) / n
    a = np.pi * (1 + 5 ** .5) * np.arange(n)
    r = np.sqrt(1 - z ** 2)
    return np.c_[r * np.cos(a), r * np.sin(a), z]


SPHERE = sphere()


def late(v, cal):
    """When the sound from these directions comes to each hydrophone, s, as in hear.py"""
    return -(np.atleast_2d(v) @ np.linalg.inv(cal["T"]).T @ lander.VERT.T) / lander.C


def crossed(x, at, aim):
    """Cross spectra of the four hydrophones around these times (samples at the middle of the array), each window where the sound from the aim comes"""
    s = np.round(at[:, None] + aim[None] * FS).astype(int)
    ok = (s.min(1) > W) & (s.max(1) < x.shape[1] - W)
    at, s = at[ok], s[ok]
    if not len(s):
        return np.zeros((0, 4, 4, USED.sum()), complex)
    k = s[..., None] + np.arange(-W, W)
    y = np.fft.rfft(x[np.arange(4)[None, :, None], k] * np.hanning(2 * W), axis=2)[..., USED]
    y *= np.exp(2j * np.pi * FREQ[USED] * ((at[:, None] - s + W) / FS)[..., None])
    return y[:, :, None] * y[:, None].conj()


def direction(c, cal, one=False, about=None):
    """Where the hydrophones add up best. Over many clicks each frequency counts by how well they agree in it (Knapp and Carter 1976), which tells the true side from its doubles: the hydrophones
    stand farther apart than a wave is long. about: only within 12 degrees of this direction. Gives the direction and how much of the possible sum it reaches"""
    pairs = [(i, j) for i in range(4) for j in range(i)]
    turn = np.exp(2j * np.pi * FREQ[USED][:, None] * LAG[None])
    r, most = [], 0
    for i, j in pairs:
        w = c[i, j]
        if not one:
            g = np.clip(np.abs(w) / np.sqrt(np.maximum((c[i, i] * c[j, j]).real, 1e-30)), 0, .98)
            w = w / np.maximum(np.abs(w), 1e-30) * g ** 2 / (1 - g ** 2)
        r.append((w @ turn).real)
        most += np.abs(w).sum()

    def value(v):
        d = late(v, cal)
        return sum(np.interp(d[:, i] - d[:, j], LAG, q) for (i, j), q in zip(pairs, r))
    grid = SPHERE if about is None else SPHERE[SPHERE @ about > np.cos(np.radians(12))]
    best = grid[np.argmax(value(grid))]
    for wide in (4, 1, .25):  # degrees
        a, b = np.linalg.svd(best[None])[2][1:]
        g = np.radians(np.linspace(-wide, wide, 41))
        near = best + np.tan(g)[:, None, None] * a + np.tan(g)[None, :, None] * b
        near = (near / np.linalg.norm(near, axis=2, keepdims=True)).reshape(-1, 3)
        best = near[np.argmax(value(near))]
    return best, float(value(best)[0] / most)


def side(x, t, aim, cal, about=None):
    """Direction of the clicks at these seconds of x, how far its two halves lie apart, and how well it fits"""
    each = crossed(x, t * FS, aim)
    if len(each) < 5:
        return None
    each /= np.einsum("caaf->c", each).real[:, None, None, None]  # a loud click of somebody else counts no more than any other
    best, fit = direction(each.mean(0), cal, about=about)
    return best, angle(*(direction(e.mean(0), cal, about=about)[0] for e in (each[::2], each[1::2]))), fit


def goes_on(x, first, beam, usual, support, v0, start, end, cal):
    """Loud usual clicks from the side of a whale in a second of the buzz against those of the 12 s before. Loud: less than 8 dB under their middle one before. In the buzz every loud sound of the beam
    is taken whose own side is 6 degrees or less from the whale, because the click list of a whale ends 30 s after it was last found"""
    c = usual[(usual >= start - 12) & (usual < start - 1)]
    if start - 12 < support[0] or start - 1 > support[1] or len(c) < 5 or not len(beam) or end - start < 1.8:
        return np.nan
    k = np.abs(beam[:, 1].astype(float)[:, None] - c[None]).argmin(0)
    v = np.where(np.abs(beam[k, 1] - c) < .004, beam[k, 2], np.nan)
    if np.isfinite(v).sum() < 5:
        return np.nan
    loud = np.nanmedian(v) - 8
    t = beam[(beam[:, 2] >= loud) & (beam[:, 1] >= start + .5) & (beam[:, 1] < end - .3), 1].astype(float)
    each = crossed(x, (t - first) * FS, late(v0, cal)[0])
    own = sum(angle(direction(e, cal, one=True)[0], v0) <= 6 for e in each)
    return own / (end - start - .8) / (np.sum(v >= loud) / 11)


def metres(ms):
    return 4.833 + 1.453 * ms - .001 * ms**2 if ms < 4.25 else 1.257 * ms + 5.736


def main(folder, store):
    import soundfile
    sites = {r["recorder"]: r for p in ("whale-minutes", "pace-and-size") for r in csv.DictReader(open(HERE.parent / p / "recorders.csv"))}
    long = {}
    for r in csv.DictReader(open(HERE / "whales.csv")):
        long[r["recorder"], r["recording"], r["bearing"]] = r["pulses"]
    out, others, apart, tracks = [], [], [], {}
    for r in sorted((r for r in csv.DictReader(open(HERE / "look.csv")) if r["kind"] == "found" and r["one"] + r["two"] == "BB"), key=lambda r: (r["recorder"], r["recording"])):
        rec, stamp = r["recorder"], r["recording"]
        path = next((pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"))
        link = f"{FILES}{WHERE[rec][0]}.1-2-3-4.16000/audio/{path.stem.split('.')[0]}.{stamp}.{WHERE[rec][1]}"
        file = pathlib.Path(store) / link.rsplit("/", 1)[1]
        if not file.exists():
            urllib.request.urlretrieve(link, file)
        cal = listen.array(rec, stamp)
        with np.load(path) as z:
            where, clicks, aims, beams = z["where"], z["clicks"], z["aims"], z["heard"]

            def track(whale, m):
                w = where[where[:, 0] == whale]
                v = np.array([np.interp(m, w[:, 1], w[:, q]) for q in (2, 3, 4)])
                return v / np.linalg.norm(v), np.abs(w[:, 1] - m).min()

            def bearing(whale):
                w = where[where[:, 0] == whale]
                return f"{tables.compass(np.unwrap(lander.azel(w[:, 2:], cal['up'])[0], period=360).mean()):.1f}"
            k = next(k for k, (whale, aside, *_) in enumerate(aims) if not aside and bearing(whale) == r["bearing"])
            t, v, _ = way.beam(z, k, clicks[clicks[:, 0] == aims[k, 0], 1])
        i, j = min(way.buzzes(t), key=lambda q: abs(t[q[0]] - float(r["second"])))
        t, v = t[i:j + 1], v[i:j + 1]
        first = max(t[0] - 45, 0)
        x = soundfile.read(file, start=int(first * FS), frames=int((t[-1] + 45 - first) * FS), always_2d=True)[0].T
        first = int(first * FS) / FS
        aim = late(track(aims[k, 0], (t[0] + t[-1]) / 2)[0], cal)[0]
        plain = t[v <= np.median(v) + 8]  # without loud clicks of others
        own, halves, fit = side(x, plain - first, aim, cal)
        near = []
        for whale in np.unique(where[:, 0]):
            v0, away = track(whale, (t[0] + t[-1]) / 2)
            c = clicks[clicks[:, 0] == whale, 1]
            c = c[(c > t[0] - 40) & (c < t[-1] + 40) & ((c < t[0] - .5) | (c > t[-1] + .5))]
            got = side(x, c - first, late(v0, cal)[0], cal) if len(c) >= 5 else None
            if got is None and away > 45:
                continue
            beam = beams[beams[:, 0] == np.flatnonzero((aims[:, 0] == whale) & (aims[:, 1] == 0))[0]]
            measured = bool(got and got[1] <= NEAR)
            v0 = got[0] if measured else v0
            s = where[where[:, 0] == whale, 1]
            near.append((angle(own, v0), whale, goes_on(x, first, beam, clicks[clicks[:, 0] == whale, 1], (s[0] - 30, s[-1] + 30), v0, t[0], t[-1], cal), measured))
        near.sort(key=lambda q: q[0])
        sure = halves <= NEAR
        mine = near[0] if sure and near and near[0][3] and near[0][0] <= NEAR and (len(near) < 2 or near[1][0] >= max(near[0][0] + FAR, 2 * near[0][0])) else None
        far = [q[2] <= .25 for q in near if sure and q[0] > 15 and np.isfinite(q[2])]
        others += far
        if mine and np.isfinite(mine[2]) and far:
            apart.append((mine[2] <= .25, far, stamp[:8]))
        tracks[r["number"]] = rec, stamp, own, [track(q, (t[0] + t[-1]) / 2)[0] for q in np.unique(where[:, 0])]
        ms = long.get((rec, stamp, bearing(mine[1])), "") if mine else ""
        ms = ms if ms and metres(float(ms)) >= 11 else ""
        azimuth, height = lander.azel(own[None], cal["up"])
        start = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") + dt.timedelta(seconds=float(t[0]))
        ways = late(own, cal)[0]
        out.append(dict(start_utc=start.strftime("%Y-%m-%dT%H:%M:%SZ"), place={"Gulf of Maine, second site": "85 km inside"}.get(sites[rec]["place"], sites[rec]["place"]), recorder=rec, latitude=sites[rec]["latitude"],
                        longitude=sites[rec]["longitude"], depth_m=sites[rec]["depth_m"], second_in_recording=f"{t[0]:.1f}", lasts_s=f"{t[-1] - t[0]:.1f}", clicks=len(t), gap_s=f"{np.percentile(np.diff(t), 20):.3f}",
                        db_over_noise=f"{np.median(v):.0f}", side=f"{float(np.squeeze(tables.compass(azimuth))):.0f}" if sure else "", height=f"{float(np.squeeze(height)):.0f}" if sure else "", halves_deg=f"{halves:.1f}", fit=f"{fit:.2f}",
                        nearest_whale_deg=f"{near[0][0]:.1f}" if sure and near else "", next_whale_deg=f"{near[1][0]:.1f}" if sure and len(near) > 1 else "", whose="known" if mine else "not known",
                        usual_clicks_stop="" if not mine else "not known" if np.isnan(mine[2]) else "yes" if mine[2] <= .25 else "no", whale_m=f"{metres(float(ms)):.1f}" if ms else "",
                        firm="yes" if mine and mine[2] <= .25 else "", picture=r["number"],
                        **{f"late{q + 1}_us": f"{(ways[q] - ways.min()) * 1e6:.0f}" for q in range(4)}, recording=link))
    out.sort(key=lambda r: r["start_utc"])
    with open(HERE / "gulf-buzzes.csv", "w", newline="") as f:
        o = csv.DictWriter(f, out[0], lineterminator="\n")
        o.writeheader()
        o.writerows(out)
    report(out, others, apart, tracks)


def report(out, others, apart, tracks):
    def days(k):
        return len({(r["recorder"], r["start_utc"][:10]) for r in k})
    def separate(k):
        ends = []  # recording, start of the last row, side
        for name, a, g in sorted((r["recording"], float(r["second_in_recording"]), float(r["side"])) for r in k):
            same = [e for e in ends if e[0] == name and a - e[1] < 15 and abs((g - e[2] + 180) % 360 - 180) <= 6]
            if same:
                same[0][1:] = a, g
            else:
                ends.append([name, a, g])
        return len(ends)
    sure, known, firm = [r for r in out if r["side"] != ""], [r for r in out if r["whose"] == "known"], [r for r in out if r["firm"]]
    print(f"{len(out)} buzzes that both readers call certain, {separate(out)} if those less than 15 s apart from the same side count once, on {days(out)} days. Side sure in {len(sure)}")
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 6), (6, 15), (15, 181)):
        print(f"   nearest whale {a} to {b} degrees off: {sum(r['nearest_whale_deg'] != '' and a <= float(r['nearest_whale_deg']) < b for r in sure)}")
    chance = [min(angle(v, w) for w in whales) <= NEAR for rec, stamp, v, _ in tracks.values() for r2, s2, _, whales in tracks.values() if r2 == rec and s2 != stamp]
    print(f"   against the whales of other recordings of the same recorder {np.mean(chance):.0%} would have one 3 degrees or less off")
    print(f"The whale is known for {len(known)} on {days(known)} days. Its loud usual clicks stop in {sum(r['usual_clicks_stop'] == 'yes' for r in known)} of {sum(r['usual_clicks_stop'] in ('yes', 'no') for r in known)}. Those of whales more than 15 degrees off in {sum(others)} of {len(others)}")
    print(f"   where both can be read: its own in {sum(x[0] for x in apart)} of {len(apart)}, the others in {sum(sum(x[1]) for x in apart)} of {sum(len(x[1]) for x in apart)}. By day " + ", ".join(
        f"{d}: {sum(x[0] for x in apart if x[2] == d)}/{sum(x[2] == d for x in apart)} and {sum(sum(x[1]) for x in apart if x[2] == d)}/{sum(len(x[1]) for x in apart if x[2] == d)}" for d in sorted({x[2] for x in apart})))
    print(f"Firm: {len(firm)}, {separate(firm)} if those less than 15 s apart from the same side count once, on {days(firm)} days. Without the three days with the most buzzes {sum(r['start_utc'][:10] not in ('2022-04-26', '2023-06-23', '2023-07-22') for r in firm)}")
    pairs = [(x, y) for x in out for y in out if x["recording"] == y["recording"] and 0 <= float(y["second_in_recording"]) - float(x["second_in_recording"]) < float(x["lasts_s"]) + 5 and abs((float(x["side"]) - float(y["side"]) + 180) % 360 - 180) > 15]
    print("Two whales, the second buzz begins in the first or less than 5 s after it: " + ", ".join(f"{x['start_utc']} {x['side']} and {y['side']} degrees" for x, y in pairs))
    for name, k in (("all", out), ("firm", firm)):
        m, big = [float(r["whale_m"]) for r in k if r["whale_m"]], [r for r in k if r["whale_m"] and float(r["whale_m"]) >= 12.5]
        print(f"Length read for {len(m)} of {name}: middle {np.median(m):.1f} m, 12.5 m or longer {len(big)} on {days(big)} days")
        for place in ("Jordan Basin", "85 km inside", "Northeast Channel"):
            q = [r for r in k if r["place"] == place]
            if q:
                print(f"   {place}: {len(q)} on {days(q)} days, months " + " ".join(sorted({r["start_utc"][5:7] for r in q})) + f", from {min(r['start_utc'][5:10] for r in q)} to {max(r['start_utc'][5:10] for r in q)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
