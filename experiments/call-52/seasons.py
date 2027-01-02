"""The seasons before the first one, with the same ear: plan-seasons.md

python3 seasons.py listen OUT YEAR [YEAR ...]    August of YEAR to February of the next one, each day a file in OUT/YEAR, the whole table in OUT/YEAR-table
python3 seasons.py merge OUT YEAR [YEAR ...]     one table of all seasons in OUT/all. And what the repository keeps of it: seasons/days.csv, seasons/finds.csv
python3 seasons.py make OUT SEED                 the pictures: OUT/pictures-1, OUT/key-1.csv and so on, 30 bouts at a time. The hashes of keys and pictures in seasons/hashes.txt
python3 seasons.py recover OUT YEAR [YEAR ...]   into ten days by lot of each season 60 made sequences and 60 copies of PMEL's recording are laid, 15 dB over the noise: seasons/recovery.csv
python3 seasons.py tell FOLDER KEYS              the row of the plan's table for each season. FOLDER has days.csv and finds.csv, KEYS has key-1.csv, a-1.csv, b-1.csv and so on
"""

import csv
import hashlib
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ear as e
import look

STATION, BEGIN = ("OO", "AXBA1", "HDH"), "2014-08-08"
SEEN = "2025-02-01 2024-11-20 2025-01-05 2024-11-01 2024-10-22 2025-02-14 2024-08-02 2024-08-04 2025-02-03 2024-11-11".split()  # the ten days of step 2. No second of them is read
LEVEL, TRIES, DAYS, BATCH = 15, 60, 10, 30
NONE = "no known pictures"  # stands in hashes.txt in place of a hash


def span(year):
    return max(f"{year}-08-01", BEGIN), str(np.datetime64(f"{int(year) + 1}-03-01") - 1)


def season(day):
    return int(day[:4]) - (day[5:7] < "03")


def wanted(year):
    a, b = span(year)
    return [d for d in np.arange(np.datetime64(a), np.datetime64(b) + 1).astype(str) if d not in SEEN]


def listen(out, *years):
    for y in years:
        days = wanted(y)
        cuts = [0] + [i for i in range(1, len(days)) if np.datetime64(days[i]) - np.datetime64(days[i - 1]) > np.timedelta64(1, "D")] + [len(days)]
        for a, b in zip(cuts, cuts[1:]):  # unbroken runs of days, so that no read goes on into a day that is left out
            e.listen(*STATION, days[a], days[b - 1], pathlib.Path(out) / y, 5)
        (pathlib.Path(out) / f"{y}-table").mkdir(exist_ok=True)
        e.table(pathlib.Path(out) / y, pathlib.Path(out) / f"{y}-table", *span(y), SEEN)


def write(file, names, rows):
    with open(file, "w", newline="") as f:
        w = csv.DictWriter(f, names, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def merge(out, *years):
    assert len(set(years)) == len(years), "a season twice"
    days, finds = [], []
    for y in sorted(years):
        here = [list(csv.DictReader(open(pathlib.Path(out) / f"{y}-table" / f))) for f in ("days.csv", "finds.csv")]
        assert [d["day"] for d in here[0]] == wanted(y) and {d["station"] for d in here[0]} == {" ".join(STATION)}, f"{y}: one row for each day of this station"
        days += here[0]
        finds += here[1]
    whole, public, by = pathlib.Path(out) / "all", HERE / "seasons", {}
    whole.mkdir(exist_ok=True)
    public.mkdir(exist_ok=True)
    for r in finds:
        by.setdefault(r["day"], []).append(r)
    assert set(by) <= {d["day"] for d in days}
    for d in days:  # the repository does not keep all rows of a day, but their hash: who makes them again from the sound can compare
        rows = by.get(d["day"], [])
        d["falls"], d["rises"] = (sum(r["kind"] == k and float(r["db"]) >= e.LEAST for r in rows) for k in ("falls", "rises"))
        d["sha256"] = hashlib.sha256("\n".join(",".join(r.values()) for r in rows).encode()).hexdigest()[:16]
    form = [r for r in finds if e.good({k: float(v) for k, v in r.items() if k not in ("day", "kind")} | {"db": e.LEAST})]  # every check but the score
    names = "day kind s db hz every calls length silence fall off alone good".split()
    for folder in (whole, public):
        write(folder / "days.csv", list(days[0]), days)
        write(folder / "finds.csv", names, finds if folder == whole else form)
    b = [e.strongest(k) for k in e.bouts(e.load(whole)[1])]
    for y in sorted(years):
        rows, mine = [d for d in days if season(d["day"]) == int(y)], [r for r in b if season(r["day"]) == int(y)]
        hours = [sum(float(d["hours_of_starts"]) for d in rows if d["day"][5:7] in m) for m in (("08", "09", "10", "11", "12", "01", "02"), ("12",), ("01",))]
        print(
            f"{y} to {int(y) + 1}: {sum(float(d['hours']) > 0 for d in rows)} of {len(rows)} days with sound, {hours[0]:,.0f} h, {hours[1]:.0f} in December, {hours[2]:.0f} in January. {sum(d['falls'] for d in rows)} places over {e.LEAST} dB, {len(mine)} bouts"
        )
        for r in mine:
            print(f"   {r['day']} {r['s']:.0f} s, {r['hz']:.2f} Hz, {r['db']:.1f} dB")


def batches(bouts):
    return [bouts[i : i + BATCH] for i in range(0, len(bouts), BATCH)]


def make(out, seed):
    out, lines = pathlib.Path(out), []
    bouts = e.bouts(e.load(out / "all")[1])
    for n, _ in enumerate(batches(bouts), 1):
        try:
            look.make(out / "all", int(seed) + n - 1, out / f"pictures-{n}", out / f"key-{n}.csv", (n - 1) * BATCH, n * BATCH)
        except SystemExit as why:  # published like a hash, and the other batches go on
            lines.append(f"{NONE}  key-{n}.csv")
            print(f"batch {n}: {why}")
            continue
        lines += [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(out)}" for f in (out / f"key-{n}.csv", *sorted((out / f"pictures-{n}").glob("*.png")))]
    (HERE / "seasons/hashes.txt").write_text("\n".join(["SHA-256 of the keys and of the pictures, public before anybody answers", *lines]) + "\n")


def recover(out, *years):
    days, lines = e.load(pathlib.Path(out) / "all")[0], []
    for y in years:
        rng, sound, used = np.random.default_rng([52, int(y)]), [], []
        long = int(1500)
        for d in rng.permutation([d["day"] for d in days if season(d["day"]) == int(y) and d["hours"] >= 20]):
            got = [(fs, x) for _, fs, x in e.pieces(*STATION, str(d)) if len(x) > 3600 * fs]
            if got:
                sound.append(got)
                used.append(str(d))
            if len(used) == DAYS:
                break
        n = ["", ""]
        if len(used) == DAYS:
            recording, n = e.example(sound[0][0][0]), [0, 0]
            for what in (0, 1):
                for _ in range(TRIES):  # first the day by lot, then any second of it
                    got = sound[rng.integers(DAYS)]
                    room = np.array([len(x) / fs - long for fs, x in got])
                    fs, x = got[rng.choice(len(got), p=room / room.sum())]
                    a, pitch = int(rng.integers(0, len(x) - long * int(fs))), 50.1 if what else rng.uniform(e.LOW + 0.5, e.HIGH - 0.5)
                    x, k, z = x[a : a + long * int(fs)].astype(float), int(rng.integers(300, 700) * fs), recording if what else e.made(rng, fs, pitch)
                    x[k : k + len(z)] += z * np.sqrt(2 * e.density(x, fs, pitch) * 10 ** (LEVEL / 10))
                    n[what] += any(e.good(r) and k / fs - 90 < r["s"] < (k + len(z)) / fs and abs(r["hz"] - pitch) < 1.5 for r in e.finds(x.astype(np.float32), fs)[0])
        lines.append(dict(season=y, made=n[0], recording=n[1], tries=TRIES if len(used) == DAYS else 0, days=" ".join(used)))
        print(f"{y} to {int(y) + 1}: {n[0]} of {TRIES} made sequences, {n[1]} of {TRIES} copies of the recording" if lines[-1]["tries"] else f"{y}: only {len(used)} days with 20 hours", flush=True)
    write(HERE / "seasons/recovery.csv", "season made recording tries days".split(), lines)


def tell(folder, keys):
    (days, rows), keys = e.load(folder), pathlib.Path(keys)
    bouts = [e.strongest(b) for b in e.bouts(rows)]
    public = dict(reversed(q.split("  ")) for q in (HERE / "seasons/hashes.txt").read_text().splitlines()[1:])
    yes, unread = [], []
    for n, part in enumerate(batches(bouts), 1):
        if public[f"key-{n}.csv"] == NONE:
            print(f"batch {n}: the known pictures could not be made")
            unread += part
            continue
        fine, confirmed = look.judged(part, keys / f"key-{n}.csv", public[f"key-{n}.csv"], keys / f"a-{n}.csv", keys / f"b-{n}.csv")
        yes += confirmed
        unread += [] if fine else part
    years, recovery = sorted({season(d["day"]) for d in days}), list(csv.DictReader(open(HERE / "seasons/recovery.csv")))
    assert [int(r["season"]) for r in recovery] == years, "one line of recovery.csv for each season"
    for y, r in zip(years, recovery):
        confirmed, mine, here = ([q for q in k if season(q["day"]) == y] for k in (yes, bouts, days))
        says = look.answer(confirmed, mine, not any(q in unread for q in mine), here)
        found = f"Found at {LEVEL} dB: {r['made']} and {r['recording']} of {r['tries']}" if int(r["tries"]) else "Not enough days to try the ear"
        if says.startswith("NOT HEARD") and not (int(r["tries"]) and int(r["made"]) >= 54 and int(r["recording"]) >= 40):
            says = "NOT DECIDED: the ear finds too few of the laid sequences, or there are too few days to try"
        print(f"{y} to {y + 1}: {says}. Bouts {len(mine)}, confirmed {len(confirmed)}. {found}")


if __name__ == "__main__":
    {"listen": listen, "merge": merge, "make": make, "recover": recover, "tell": tell}[sys.argv[1]](*sys.argv[2:])
