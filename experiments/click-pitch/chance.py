"""Would the rule of plan.md hold if the pitch had nothing to do with the depth, and would it hold if it had? No sound is needed

python3 chance.py rivals       the places of the opened recordings with a pitch that hangs on something else alone: on the angle at the lander, the time, the loudness, the distance, the track.
                               Parts 1 to 3 of the rule
python3 chance.py traps        made-up whales that would deceive a careless count, with an error in each angle. A true rise under a bounce off the sea floor has to be found. Parts 1 to 3
python3 chance.py clicks       made-up clicks that never change, read by the program itself, while something else changes with the depth. Parts 1 to 4
python3 chance.py power        as many tracks a visit as the open table lets us expect, whole recordings drawn from the opened ones: how often do parts 1 to 4 hold? And with the pitches dealt anew?
"""

import sys

import numpy as np
import pandas as pd

import pitch as p

FLIPS = 1000
OPENED = (("16 kHz", "seen-half-minutes.csv.gz"), ("8 kHz", "seen-half-minutes-8khz.csv.gz"))
H = p.listen.ARRAYS["BLE2018-508"]["depth"]


def opened(name=OPENED[1][1]):
    return pd.read_csv(p.HERE / name, dtype=dict(recording=str))


def rivals(n=20):
    rng = np.random.default_rng(1230)
    for title, file in OPENED:
        q = opened(file).drop(columns=["edge_whole", "echo_edge_whole"])
        print(f"The opened recordings, {title}", flush=True)
        p.angle_alone(q)
        for name, make in {
            "the time in the recording": lambda way: q.second / 600,
            "the loudness at the lander": lambda way: -0.05 * q[way + "loud"].fillna(10),
            "the noise under 700 Hz": lambda way: -0.05 * q[way + "hum"].fillna(0),
            "the distance": lambda way: q.distance / 3000,
            "the track: each keeps one pitch, higher for deeper whales": lambda way: q.groupby(p.TRACK).depth.transform("mean") / 1000,
        }.items():
            said = [p.rule(q.assign(**{way + "edge": 800 * 2 ** (make(way) + rng.normal(0, p.SCATTER, len(q))) for way in p.WAYS.values()}), FLIPS) for _ in range(n)]
            a, b = np.median([[s[3][way][0] for way in p.WAYS] for s in said], 0)
            print(f"  the pitch hangs on {name}: the rule holds in {sum(s[0] for s in said)} of {n}, r = {a:+.2f} straight and {b:+.2f} by way of the surface", flush=True)


def made(rng, days=24, tracks=4, steps=6, far=(800, 3500), swims=200, pitch=lambda z, up, way: 0 * z, down=lambda d, k: k % 2 == 0):
    """Whales that go 220 m down or up and swim up to `swims` m nearer or farther meanwhile. Each day is a visit of its own"""
    rows = []
    for d in range(days):
        for k in range(tracks):
            z = np.linspace(340, 560, steps) + rng.normal(0, 5, steps)
            x, z = rng.uniform(*far) + np.linspace(0, rng.uniform(-swims, swims), steps), z if down(d, k) else z[::-1]
            up = {"": np.degrees(np.arctan2(H - z, x)), "echo_": np.degrees(np.arctan2(H + z, x))}
            row = dict(lander="BLE2018-508", recording=f"2018{1 + d // 14:02d}{1 + 2 * (d % 14):02d}T{k:02d}0000Z", whale=0, second=30 * np.arange(steps), usual=1, copy=0.0, clicks=20, pairs=20, interval=0.6, bearing=0.0)
            row |= {"delay_ms": 1000 * (np.hypot(H + z, x) - np.hypot(H - z, x)) / p.lander.C, "up": up[""], "echo_up": up["echo_"]}
            row |= {way + c: v + rng.normal(0, 1, steps) for way in up for c, v in (("loud", 20), ("hum", -20))}
            rows.append(pd.DataFrame(row | {way + "edge": 800 * 2 ** (pitch(z, up[way], way) + rng.normal(0, p.SCATTER, steps)) for way in up}))
    return p.blurred(pd.concat(rows, ignore_index=True), rng)


def traps(n=100):
    rng, bounce = np.random.default_rng(1231), lambda up: 4 * p.ANGLES["a bounce from 1.25 m under it"](up)  # 0.4 octaves, four times the size tried in part 5
    september = lambda t: "201809" + (t.recording.str[6:8].astype(int) // 2 + 7).astype(str).str.zfill(2) + t.recording.str[8:]
    for name, make in {
        "all at one distance, so that angle and depth are one, and the angle alone does it": lambda: made(rng, far=(2330, 2370), swims=0, pitch=lambda z, up, way: bounce(up)),
        "straight the pitch hangs on the angle, by way of the surface it never changes": lambda: made(rng, pitch=lambda z, up, way: 0 * z if way else -0.03 * up),
        "the other way round": lambda: made(rng, pitch=lambda z, up, way: 0.03 * up if way else 0 * z),
        "every pitch falls, the more so the less a whale goes down": lambda: made(rng, down=lambda d, k: True, pitch=lambda z, up, way: np.linspace(0, -0.25, len(z))),
        "7 to 12 September alone have the rise": lambda: pd.concat([made(rng, days=6, tracks=40, pitch=lambda z, up, way: z / 500).assign(recording=september), made(rng, days=20, tracks=2, pitch=lambda z, up, way: -z / 2000)]),
        "no change at all": lambda: made(rng),
        "TO BE FOUND: half an octave for each doubling of the pressure": lambda: made(rng, pitch=lambda z, up, way: 0.5 * np.log2((z + 10) / 450)),
        "TO BE FOUND: the same under a bounce from 1.25 m under it": lambda: made(rng, pitch=lambda z, up, way: 0.5 * np.log2((z + 10) / 450) + bounce(up)),
    }.items():
        said = [p.rule(make(), FLIPS) for _ in range(n)]
        answers = [s for *_, s in said if len(s) == 3]
        alone = f", p < 0.05 straight in {np.mean([s['straight'][1] < 0.05 for s in answers]):.0%} and by way of the surface in {np.mean([s['by way of the surface'][1] < 0.05 for s in answers]):.0%}" if answers else ""
        print(f"{name}: holds in {sum(h for h, *_ in said)} of {n}, {np.median([w.told.sum() for _, _, w, _ in said]):.0f} of {np.median([len(w) for _, _, w, _ in said]):.0f} answers can be told from the angle{alone}", flush=True)
    print("The last part of the rule, for whales all at one distance:", flush=True)
    print("  passed" if p.angle_alone(made(rng, far=(2330, 2370), swims=0)) else "  so the answer is open")


def clicks(n=50):
    """Two tones that never change, the lower one later in the click, in noise. What the program makes of them if something else goes along with the depth, in the places of the opened recordings"""
    rng, q, at = np.random.default_rng(1233), opened(), 0.04 + 0.06 * np.arange(12)
    q = q[q.set_index(p.KEY).index.isin(p.good(q).set_index(p.KEY).index)].reset_index(drop=True)
    t = np.arange(-640, 320) / p.FS
    tone = lambda f, late, much, wide: much * np.cos(2 * np.pi * f * (t - late)) * np.exp(-0.5 * ((t - late) / wide) ** 2)
    low = {"7.5 ms late": (0.0075, 0.3, 0.0012), "9.5 ms late": (0.0095, 0.35, 0.0012), "9.5 ms late, softer and longer": (0.0095, 0.185, 0.004)}
    for name, drift, hum in [(f"the low tone {a}, the detector sets the time 0.6 ms {b}", c, 0) for a in low for b, c in (("later", 0.0006), ("earlier", -0.0006))] + [("the noise at 500 Hz grows weaker", 0, 0.5)]:
        click = np.tile(tone(1450, 0.002, 1, 0.0012) + tone(700, *next(v for k, v in reversed(low.items()) if k in name or hum)), len(at))
        heard = np.empty((11, 40, 2))  # from a whale near the surface to one far down, forty half minutes of each, the two windows
        for k, r in np.ndindex(11, 40):
            x = click + rng.normal(0, 0.1, (4, len(click))) + (hum * (1 - k / 10) + 0.05) * np.sin(2 * np.pi * 500 * np.arange(len(click)) / p.FS + np.repeat(rng.uniform(0, 2 * np.pi, len(at)), len(t)))
            row, _ = p.sounds(x, at + drift * k / 10)
            heard[k, r] = row["edge"], row["edge_whole"]
        said = []
        for _ in range(n):
            deep = np.round(10 * np.clip((q.depth - 150) / 400 + rng.normal(0, 0.08, len(q)), 0, 1)).astype(int)
            v = q.copy()
            for way in p.WAYS.values():
                v[way + "edge"], v[way + "edge_whole"] = heard[deep, rng.integers(40, size=len(q))].T
            said.append((*p.rule(v, FLIPS), p.count(v, "edge_whole")[1]["both"][0]))
        r, rise = np.median([s[3]["both"][0] for s in said]), [np.median([s[2].freed[(s[2].way == way) & (s[2].deeper >= p.STEP)].median() for s in said]) for way in p.WAYS]
        print(
            f"{name} as a whale goes deeper: the rule holds in {sum(s[0] for s in said)} of {n}, both ways together r = {r:+.2f}, in the longer window {np.median([s[4] for s in said]):+.2f}, 100 m deeper {rise[0]:+.3f} and {rise[1]:+.3f} octaves", flush=True
        )


def table_tracks(recorders, only=None):
    """Tracks of the open table with a depth in three minutes, by recording"""
    out = {}
    for r in recorders:
        m = pd.read_csv(p.MINUTES / "minutes" / f"{r}.csv.gz").dropna(subset=["depth"])
        n = m[(m.range < p.NEAR) & (m.loud >= p.TABLE)].groupby(["recording", "whale"]).size()
        out |= n[n >= 3].reset_index().recording.value_counts().to_dict()
    return {k: v for k, v in out.items() if only is None or k in only}


def deal(q, rng):
    """Each track that counts gets the pitches of another one, first to last. Tracks with both ways get both from the same one. Which half minutes count stays as it is, but for a few without a pitch in
    the longer window"""
    g, q = p.good(q), q.set_index(p.KEY)
    true = q.copy()
    parts = [dict(list(t.groupby("way"))) for _, t in g.groupby(p.TRACK, sort=False)]
    for kind in sorted({tuple(v) for v in parts}):
        same = [v for v in parts if tuple(v) == kind]
        for mine, k in zip(same, rng.permutation(len(same))):
            for way, t in mine.items():
                other, pitches = same[k][way], [p.WAYS[way] + c for c in ("edge", "edge_whole")]
                other = other.iloc[np.round(np.linspace(0, len(other) - 1, len(t))).astype(int)]
                q.loc[pd.MultiIndex.from_frame(t[p.KEY]), pitches] = true.loc[pd.MultiIndex.from_frame(other[p.KEY]), pitches].to_numpy()
    return q.reset_index()


def power(n=200):
    rng, q = np.random.default_rng(1232), opened()
    new, old = pd.Series(table_tracks(p.NEW[:2])), pd.Series(table_tracks(p.SEEN, set(pd.read_csv(p.HERE / "seen-recordings.csv", dtype=str).recording)))
    rows = dict(list(q.groupby("recording")))
    size = new.groupby(p.visits(new.index.str[:8])).sum()
    begin = pd.Series(new.index, new.index).groupby(p.visits(new.index.str[:8])).min().str[:8]
    lander = pd.read_csv(p.HERE / "recordings.csv", dtype=str).assign(day=lambda t: t.recording.str[:8]).drop_duplicates("day").set_index("day").lander
    seen = [list(v) for _, v in pd.Series(old.index).groupby(p.visits(old.index.str[:8]))]
    print(f"{size.sum()} tracks of the open table in {len(size)} visits, {size[begin == p.VISIT[0]].sum()} of them from 7 to 12 September 2018. {old.sum()} such tracks in {len(seen)} visits of the opened recordings")

    def draw():
        """For each visit whole recordings, of as many opened visits as it needs for its tracks"""
        got = []
        for day, want in zip(begin, size):
            have, k = 0, 0
            for v in rng.permutation(len(seen)):
                for recording in rng.permutation(seen[v]):
                    if have < want:
                        have += old[recording]
                        k += 1
                        if recording in rows:
                            got.append(rows[recording].assign(recording=f"{day}T{k:06d}Z", lander=lander[day]))
                if have >= want:
                    break
        return pd.concat(got, ignore_index=True)

    for title, dealt in (("as in the opened ones", False), ("the pitches of the tracks dealt anew", True)):
        hold, parts, many, few = 0, [], [], 0
        for _ in range(n):
            v = draw()
            holds, part, w, said = p.rule(deal(v, rng) if dealt else v, FLIPS)
            hold += holds
            few += len(part) == 1
            parts.append(part if len(part) > 1 else [False] * 8)
            many.append([f(w[(w.way == way) & (w.told == 1)].visit) for way in p.WAYS for f in (len, pd.Series.nunique)])
        s, (a, b, c, d) = [f"{x:.0%}" for x in np.mean(parts, 0)], np.median(many, 0)
        print(
            f"{title}: parts 1 to 4 of the rule hold in {hold / n:.0%}. Both ways together {s[0]}. Straight: r > 0 {s[1]}, up in those that go deeper {s[2]}, without September {s[3]}. By way of the surface: {s[4]}, {s[5]}, {s[6]}. The longer window {s[7]}. Too few tracks in {few / n:.0%}. {a:.0f} tracks in {b:.0f} visits and {c:.0f} in {d:.0f}",
            flush=True,
        )


if __name__ == "__main__":
    {"rivals": rivals, "traps": traps, "clicks": clicks, "power": power}[sys.argv[1]]()
