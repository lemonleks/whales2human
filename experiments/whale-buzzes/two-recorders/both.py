"""Does the second recorder at Blake Escarpment, 281 m away, hear the same quick row of clicks? The rule is in plan.md, public before the count

    python3 both.py draw CLOSING-IN FOLDER...     rows.csv: every row of ../buzzes.csv for which the other recorder was on, and for each three moments on the same track without a row.
                                                  CLOSING-IN: experiments/closing-in of the branch research/closing-in of github.com/lemonleks/whales2human, FOLDER: what its hear.py keeps
    python3 both.py count SOUND                   both.csv and what it says. SOUND: a folder for the recordings, those that are not there are fetched from NOAA (40 MB each)

Needs numpy and soundfile"""

import collections
import csv
import datetime as dt
import functools
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


FS = 16000
FIRST, SECOND = "BLE2018-384", "BLE2019-705"
LEAST, SLACK, GAP = 2.5, 1, 150  # a pulse stands out of its 41 ms by so many times the usual jitter; ms by which two pulses may differ; ms from one pulse to the next in a run
LOUD, SAME = 8, 40  # the same for the usual clicks around a row; ms between their delay and that of the row, if it is one whale
SEARCH = 250  # ms around the delay of the two recordings: 281 m of water are 190
SHIFTS = [s * 1500 for s in range(-16, 17) if abs(s) > 2]  # ms by which the other recorder is moved to see what chance gives
FEWEST, LONGEST, PAD, EDGE = 20, 8, 30, 14  # shifts that must fit; s of a row that are used; s around it; s from the end of a recording
SET_UP = """20191030T050618Z_137.24 20191030T100618Z_95.53 20191102T094618Z_58.47 20191102T100618Z_14.52 20191102T160618Z_147.17 20191105T180618Z_21.96 20191030T104618Z_5.13 20191030T104618Z_58.01
20191030T104618Z_172.88 20191031T104618Z_157.19 20191030T045956Z_467.17 20191030T095956Z_425.99 20191102T093956Z_387.29 20191102T095956Z_344.56 20191102T155957Z_475.78 20191105T175958Z_350.42 20191030T103956Z_336.16
20191030T103956Z_389.33 20191030T103956Z_504.75 20191031T103958Z_488.42""".split()  # the ten buzzes that both have in the table, at either: the numbers above were set with them


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


@functools.cache
def seconds(stamp):
    return (dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") - dt.datetime(2018, 1, 1)).total_seconds()


def delays():
    """How much later a click is on the clock of the first, for each two recordings: the middle over the whales that both heard by their usual clicks (T-3512)"""
    out = collections.defaultdict(list)
    with gzip.open(HERE.parents[1] / "two-landers" / "table.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            out[r["recording_384"].split(".")[1], r["recording_705"].split(".")[1]].append(float(r["later_at_384"]))
    return {k: float(np.median(v)) for k, v in out.items()}


def partner(recorder, stamp, second, lasts, spans, later):
    """The recording of the other recorder that covers these seconds, and what to add to a second to get to it"""
    for a, b, s in spans[SECOND if recorder == FIRST else FIRST]:
        if abs(seconds(stamp) - a) < 1300:
            pair = (stamp, s) if recorder == FIRST else (s, stamp)
            d = later.get(pair) or later[min(later, key=lambda k: abs(seconds(k[0]) - seconds(pair[0])))]
            more = seconds(stamp) - a + (-d if recorder == FIRST else d)
            if EDGE <= second - 2 + more and second + min(lasts, LONGEST) + 2 + more <= b - a - EDGE:
                return s, more, pair in later


def draw(programs, *folders):
    sys.path.insert(0, programs)
    import buzzes

    rng = np.random.default_rng(281)
    spans = {}
    for name in (FIRST, SECOND):
        with gzip.open(HERE.parents[1] / "whale-minutes" / "recordings" / f"{name}.csv.gz", "rt") as f:
            spans[name] = [(seconds(r["recording"]), seconds(r["recording"]) + float(r["seconds"]), r["recording"]) for r in csv.DictReader(f)]
    rows, later, busy, out = table(HERE.parent / "buzzes.csv"), delays(), collections.defaultdict(list), []
    for r in rows:
        busy[r["buzz"].rsplit("_", 2)[0]].append((float(r["second_in_recording"]), float(r["second_in_recording"]) + float(r["lasts_s"] or 0)))
    for r in rows:
        rec, stamp, _, bearing = r["buzz"].split("_")
        at, lasts = float(r["second_in_recording"]), max(float(r["lasts_s"] or 0), .5)
        found = partner(rec, stamp, at, lasts, spans, later) if rec in spans else None
        if not found:
            continue
        row = dict(kind="row", buzz=r["buzz"], set_up="yes" if r["buzz"].rsplit("_", 1)[0].split("_", 1)[1] in SET_UP else "", second=at, lasts_s=lasts, other=found[0], add_s=round(found[1], 4), own_delay="yes" if found[2] else "")
        out.append(row | {f"late{k}_us": r[f"late{k}_us"] for k in range(1, 5)})
        cal, name = buzzes.buzz_sides.listen.array(rec, stamp), f"{float(bearing):.1f}"
        for path in (p for f in folders for p in (pathlib.Path(f) / rec).glob(f"*.{stamp}.npz")):
            with np.load(path) as z:
                clicks, track = z["clicks"], z["where"]
            whale = next((k for k in np.unique(track[:, 0]) if buzzes.buzz_sides.bearing({"where": track}, k, cal) == name), None)
            if whale is not None:
                break
        else:
            raise SystemExit(f"no track for {r['buzz']}")
        t, long = clicks[clicks[:, 0] == whale, 1], min(lasts, LONGEST)
        free = [s for s in np.arange(np.ceil(t[0]), t[-1] - long, .5) if np.sum(np.abs(t - s - long / 2) < 5) >= 4 and all(s + long + 3 < a or s - 3 > b for a, b in busy[f"{rec}_{stamp}"]) and partner(rec, stamp, s, long, spans, later)]
        for s in rng.permutation(free)[:3]:
            aim = dict(bearing=name, second=s + long / 2, lasts=0)
            buzzes.delays(next(f for f in folders if path.is_relative_to(f)), rec, stamp, [aim])
            found = partner(rec, stamp, s, long, spans, later)
            out.append(row | dict(kind="usual clicks", second=s, other=found[0], add_s=round(found[1], 4)) | {f"late{k}_us": round(float(v)) for k, v in enumerate(aim["late"], 1)})
    with open(HERE / "rows.csv", "w", newline="") as f:
        o = csv.DictWriter(f, out[0], lineterminator="\n")
        o.writeheader()
        o.writerows(out)
    print(collections.Counter((r["kind"], r["set_up"]) for r in out))


def white(x, level):
    """2.5 to 7.6 kHz, the noise equally loud at all frequencies"""
    f = np.fft.rfftfreq(len(x), 1 / FS)
    noise = np.interp(f, np.linspace(0, FS / 2, 257), level(x))
    edge = lambda q: 0.5 + 0.5 * np.sin(np.pi * np.clip(q, -0.5, 0.5))
    return np.fft.irfft(np.fft.rfft(x) / np.maximum(noise, 1e-12) * edge((f - 2500) / 200) * edge((7600 - f) / 200), len(x))


def pulses(e, least=LEAST):
    """The ms at which the energy stands out of the 41 around it"""
    e = np.log(np.convolve(e, [.5, 1, .5], "same") + 1e-12)
    over = e - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(e, 20, "edge"), 41), 1)
    d = over / (np.median(np.abs(over)) / .6745)
    return np.flatnonzero((d[1:-1] > d[:-2]) & (d[1:-1] >= d[2:]) & (d[1:-1] > least)) + 1


def energy(y):
    return np.mean(y[:len(y) // 16 * 16].reshape(-1, 16) ** 2, 1)


def common(a, b, around, run=True):
    """The longest run of pulses of the first that the second has as well at one common delay, or simply most of them, and this delay"""
    if not len(a):
        return 0, around
    there = np.zeros(b[-1] + 5000, bool)
    for s in range(-SLACK, SLACK + 1):
        there[np.maximum(b + s, 0)] = True
    best = 0, around
    for d in range(around - SEARCH, around + SEARCH + 1):
        both = a[there[np.clip(a + d, 0, len(there) - 1)]]
        if len(both) > best[0]:
            best = max(best, (max(map(len, np.split(both, np.flatnonzero(np.diff(both) > GAP) + 1))) if run else len(both), d))
    return best


def count(sound):
    import soundfile

    sys.path.insert(0, str(HERE.parent / "by-ear"))  # another listen.py than that of the drawing
    import listen

    readers = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv")}
    even = {r["buzz"]: float(r["more_even_than"]) >= .95 for r in table(HERE.parent / "ear-of-a-model" / "even.csv")}
    base = {rec: next(r["recording"] for r in readers.values() if r["recorder"] == rec and "2019-10-28" < r["start_utc"] < "2019-11-12") for rec in (FIRST, SECOND)}

    def path(recorder, stamp):
        head, name = base[recorder].rsplit("/", 1)
        p = sound / f"{name.split('.')[0]}.{stamp}.flac"
        if not p.exists():
            part = p.with_suffix(".part")
            part.write_bytes(listen.fetch(f"{head}/{p.name}"))
            part.rename(p)
        return p
    rows = table(HERE / "rows.csv")
    for r in rows:
        rec, stamp, *_ = r["buzz"].split("_")
        at, long = float(r["second"]), min(float(r["lasts_s"]), LONGEST)
        with soundfile.SoundFile(path(rec, stamp)) as f:
            begin = max(at - PAD + 5, 0)
            f.seek(int(begin * FS))
            x = f.read(int((at + long + PAD - 5 - begin) * FS), always_2d=True)
        f = np.fft.rfftfreq(len(x), 1 / FS)
        late = np.array([float(r[f"late{k}_us"]) for k in range(1, 5)]) * 1e-6
        beam = energy(white(np.fft.irfft((np.fft.rfft(x.T) * np.exp(2j * np.pi * f * late[:, None])).sum(0), len(x)), listen.level))
        zero, one, usual = round((at - begin) * 1000), pulses(beam), pulses(beam, LOUD)
        one, usual = one[(one >= zero - 100) & (one <= zero + long * 1000 + 100)] - zero, usual[(usual < zero - 500) | (usual > zero + long * 1000 + 500)] - zero
        start = max(0, at + float(r["add_s"]) - 2 * PAD)
        with soundfile.SoundFile(path(SECOND if rec == FIRST else FIRST, r["other"])) as f:
            f.seek(int(start * FS))
            y = f.read(int((long + 4 * PAD) * FS), always_2d=True)
        two, there = pulses(sum(energy(white(c, listen.level)) for c in y.T)), round((at + float(r["add_s"]) - start) * 1000)
        fit = [s for s in SHIFTS if there + s - SEARCH - 100 >= 0 and there + s + SEARCH + 100 + long * 1000 <= len(y) / 16]
        run, delay = common(one, two, there)
        chance = [common(one, two, there + s)[0] for s in fit]
        whole = usual[(usual + there + min(SHIFTS) >= 0) & (usual + there + max(SHIFTS) < len(y) / 16)]  # those that find a place at each shift
        clicks, own = common(whole, two, there, run=False)
        none = [common(whole, two, there + s, run=False)[0] for s in SHIFTS]
        r |= dict(pulses=len(one), run=run, delay_ms=delay - there, shifts=len(fit), most_by_shifts=max(chance, default=0), middle_by_shifts=float(np.median(chance)) if chance else 0, both="yes" if len(fit) >= FEWEST and run > max(chance) else "",
                  usual_clicks=len(whole), usual_common=clicks, usual_by_shifts=max(none), usual_delay_ms=own - there, whale_at_both="yes" if clicks > max(none) else "")
        b = readers[r["buzz"]]
        r["what"] = r["kind"] if r["kind"] != "row" else {"BB": "both a buzz", "NN": "both none"}.get(b["reader_one"] + b["reader_two"], "between")
        r["even"] = "yes" if even[r["buzz"]] else ""
        r["day"] = b["start_utc"][:10]
    with open(HERE / "both.csv", "w", newline="") as f:
        o = csv.DictWriter(f, ["kind", "buzz", "set_up", "what", "even", "second", "lasts_s", "own_delay", "pulses", "run", "delay_ms", "shifts", "middle_by_shifts", "most_by_shifts", "both", "usual_clicks", "usual_common", "usual_by_shifts", "usual_delay_ms", "whale_at_both"], extrasaction="ignore", lineterminator="\n")
        o.writeheader()
        o.writerows(rows)
    rng = np.random.default_rng(1)

    def tell(name, k):
        k = [r for r in k if r["shifts"] >= FEWEST]
        if k:
            days, at = np.unique([r["day"] for r in k], return_inverse=True)
            top, all_ = np.bincount(at, [r["both"] == "yes" for r in k]), np.bincount(at)
            w = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), 4000)
            low, high = np.percentile(w @ top / np.maximum(w @ all_, 1), (2.5, 97.5))
            print(f"{name}: the other recorder has the same quick row for {int(top.sum())} of {len(k)}, {top.sum() / len(k):.0%} ({low:.0%} to {high:.0%}), {len(days)} dates. Longest common run {np.median([r['run'] for r in k]):.0f} in the middle, "
                  f"at the shifts {np.median([r['middle_by_shifts'] for r in k]):.0f}. At the delay of the whale's own usual clicks, within {SAME} ms: "
                  f"{sum(r['both'] == 'yes' and r['whale_at_both'] == 'yes' and abs(r['delay_ms'] - r['usual_delay_ms']) <= SAME for r in k)} of {sum(r['both'] == 'yes' and r['whale_at_both'] == 'yes' for r in k)}")
    print(f"{sum(r['shifts'] < FEWEST for r in rows)} of {len(rows)} have too few shifts and do not count")
    new = [r for r in rows if not r["set_up"]]
    tell("The ten that it was set up with, at either recorder", [r for r in rows if r["set_up"] and r["kind"] == "row"])
    for what in ("both a buzz", "between", "both none", "usual clicks"):
        tell(what, [r for r in new if r["what"] == what])
    tell("both a buzz, with an even row", [r for r in new if r["what"] == "both a buzz" and r["even"]])
    tell("both a buzz, without", [r for r in new if r["what"] == "both a buzz" and not r["even"]])


if __name__ == "__main__":
    if sys.argv[1:2] == ["draw"] and len(sys.argv) > 3:
        draw(*sys.argv[2:])
    elif sys.argv[1:2] == ["count"] and len(sys.argv) == 3:
        count(pathlib.Path(sys.argv[2]))
    else:
        sys.exit(__doc__)
