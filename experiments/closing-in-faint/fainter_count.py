"""Real faint whales against loud ones made as faint. plan-fainter.md

    python3 fainter_count.py hours     hours of following by loudness, real and copies. Looks at no buzz
    python3 fainter_count.py try       made-up buzzes put into these minutes: does the rule find what was put in?
    python3 fainter_count.py count     the answers, once, after the plan is public

Reads the folder fainter/: minutes.csv.gz and copies.csv of fainter.py, tracks.csv and buzzes.csv made of its outputs by the programs in ../closing-in"""

import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

import after_tables
import again
import night

HERE = pathlib.Path(__file__).resolve().parent
COPIES = HERE / "fainter"
CUTS = (15, 18, 21, 24, 27)
NAMES = ("under 15 dB", "15 to 18", "18 to 21", "21 to 24", "24 to 27", "27 or more")
LEVELS, ASKED = (3, 6, 9, 12), (6, 12)  # dB taken; those that the question is about
NEAR, SIDE, FEW = 3, 6, 20  # s, degrees, buzzes
QUICK = (  # rows of quick clicks that lie in the added recordings themselves, from which second to which. No whale was followed there, but something clicked (by lander.detect and way.buzzes)
    ("AMAR384.20181130T074618Z", 318.94, 327.99), ("AMAR384.20181219T054618Z", 147.92, 149.03), ("AMAR384.20181219T054618Z", 173.23, 177.27), ("AMAR384.20181219T054618Z", 267.44, 268.58), ("AMAR384.20181219T054618Z", 271.95, 276.21),
    ("AMAR384.20181219T054618Z", 280.72, 282.5), ("AMAR384.20181219T054618Z", 297.55, 298.68), ("AMAR384.20181219T054618Z", 404.62, 405.84), ("AMAR384.20181231T080618Z", 162.38, 165.61), ("AMAR384.20181231T080618Z", 183.52, 184.64),
    ("AMAR384.20181231T080618Z", 431.95, 433.13), ("AMAR384.20181231T080618Z", 443.62, 444.81), ("AMAR384.20190715T014618Z", 130.07, 133.43), ("AMAR384.20190715T014618Z", 433.0, 433.29), ("AMAR384.20190715T014618Z", 476.81, 478.91),
    ("AMAR384.20190817T210618Z", 113.51, 114.5), ("AMAR384.20190817T210618Z", 309.15, 310.38), ("AMAR705.20191029T015956Z", 382.81, 384.08), ("AMAR705.20200314T095956Z", 254.97, 255.21))
LOUD = 25  # dB, the middle of a whole track: such a whale was loud, not only another one in its recording


def turn(a, b):
    return abs((float(a) - float(b) + 180) % 360 - 180)


def stamp_of(copy, db):
    """The recording of which this is a copy"""
    return f"{night.start(copy) - dt.timedelta(seconds=db):%Y%m%dT%H%M%SZ}"


def read(name):
    path = COPIES / name
    with (gzip.open(path, "rt") if name.endswith(".gz") else open(path)) as f:
        return list(csv.DictReader(f))


def levels():
    """How many dB were taken from each copy"""
    out = {}
    for r in read("copies.csv"):
        db = int(r["db_taken"])
        key = r["recorder"], f"{night.start(r['recording'].split('.')[1]) + dt.timedelta(seconds=db):%Y%m%dT%H%M%SZ}"
        assert key not in out, "two copies of one name"
        out[key] = db
    return out


def copies():
    """The minutes of the copies like those of the real recordings: each whale once, no days of other animals, no recordings in which the array does not fit. n: buzzes for both readers, all: rows of the rule"""
    level = levels()
    other = {(r["recorder"], r["day"]) for r in night.table(night.TABLES / "days.csv") if r["kind"] == "other"}
    fit = {(rec, r["recording"]) for rec in {k[0] for k in level} for r in night.table(night.TABLES / "recordings" / f"{rec}.csv.gz") if float(r["fit"] or 0) >= night.FIT}
    echo, count = {}, collections.Counter()
    for r in read("tracks.csv"):  # in the order of the numbers of the whales
        k = r["recorder"], r["recording"]
        echo[*k, str(count[k])] = r["same_whale_as"]
        count[k] += 1
    first_set = again.load(again.FIRST)  # depths, filled in between two known ones as there
    placed = {(w, int((t - night.start(s)).total_seconds() // 60)): z for w, t, s, z in zip(first_set["whale"], first_set["when"], first_set["recording"], first_set["depth"])}
    stays = {(r["recorder"], r["recording"], r["bearing"]): r["same_whale_as"] or r["bearing"] for r in night.table(again.FIRST / "tracks.csv")}
    middle = {(rec, r["recording"], r["bearing"]): float(r["loud"]) for rec in {k[0] for k in level} for r in night.table(night.TABLES / "whales" / f"{rec}.csv.gz") if r["loud"]}
    quick = {q[0] for q in QUICK}
    sea = {(r["recorder"], r["recording"]): r["sea_from"].removesuffix(".flac") in quick for r in read("copies.csv")}
    device = {(r["recorder"], r["recording"].split(".")[1]): r["recording"] for r in read("copies.csv")}
    out, where = collections.defaultdict(list), {}
    for r in read("minutes.csv.gz"):
        rec, copy = r["recorder"], r["recording"]
        db = level[rec, copy]
        first = stamp_of(copy, db)
        if not int(r["clicks"]) or echo[rec, copy, r["whale"]] or (rec, first[:8]) in other or (rec, first) not in fit:
            continue
        m = int(r["minute"])
        where[rec, copy, r["bearing"], m] = len(out["h"])
        whale = stays.get((rec, first, r["original"]), "")
        for name, v in dict(recorder=rec, recording=copy, first=first, whale=f"{rec}_{copy}_{r['bearing']}", minute=m, h=1 / 60, db=float(r["loud"]), date=f"{night.start(first) + dt.timedelta(minutes=m + .5):%Y%m%d}", level=db,
                            depth=placed.get((f"{rec}_{first}_{whale}", m), np.nan), was=middle.get((rec, first, whale), np.nan), of=f"{rec}_{first}_{whale}", sea=sea[rec, device[rec, first]], n=0., all=0.).items():
            out[name].append(v)
    d, counted = {k: np.array(v) for k, v in out.items()}, set()
    for word in ("n", "all"):
        counted.clear()
        for r in read("buzzes.csv") if (COPIES / "buzzes.csv").exists() else []:
            i = where.get((r["recorder"], r["buzz"].split("_")[1], r["same_whale_as"] or r["whale"], int(float(r["second_in_recording"]) // 60)))
            if i is not None and (word == "all" or r["both_say_buzz"] == "yes") and not set(r["same_sound"].split()) & counted:
                counted.add(r["buzz"])
                d[word][i] += 1
    return d


def together():
    """Real minutes and those of the copies in one table"""
    real, copy = after_tables.both(), copies()
    d = {k: np.concatenate([real[k], copy[k]]) for k in ("recorder", "date", "h", "n", "all", "db", "depth", "whale")}
    d["real"] = np.arange(len(d["h"])) < len(real["h"])
    d["level"] = np.r_[np.zeros(len(real["h"])), copy["level"]]
    d["class"] = np.searchsorted(CUTS, d["db"], side="right")
    d["asked"] = d["real"] | np.isin(d["level"], ASKED)
    first = len(again.load(again.FIRST)["h"])
    d["clean"] = d["asked"] & np.r_[np.ones(len(real["h"]), bool), ~copy["sea"]]
    d["apart"] = np.r_[np.arange(len(real["h"])) >= first, (copy["was"] >= LOUD) & np.isin(copy["level"], ASKED)]
    return d, copy


def ratio(d, k, of="n", more=None):
    group = np.char.add(np.char.add(d["recorder"], " "), d["class"].astype(str))
    if more is not None:
        group = np.char.add(np.char.add(group, " "), more)
    real, n, h = d["real"], d[of], d["h"]
    k = k & (d["class"] < len(CUTS))
    k &= np.isin(group, np.intersect1d(group[k & real], group[k & ~real]))  # only classes that have both
    if not k.any():
        return np.nan, 0, np.inf, 0, 0, 0, 0
    return *night.ratio(real[k], h[k], n[k], d["date"][k], group[k]), n[k & real].sum(), h[k & real].sum(), n[k & ~real].sum(), h[k & ~real].sum()


def verdict(q):
    if min(q[3], q[5]) < FEW:
        return "too few buzzes, open"
    out = ["hearing is enough"] if q[1] > .5 and q[2] < 2 else []
    out += ["faint whales buzz less than loud ones made as faint"] if q[2] < 1 else ["more than loud ones made as faint"] if q[1] > 1 else []
    return ", but ".join(out) or "open"


def tell(text, q, end=""):
    print(f"   {text}: " + (f"{q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})" if q[3] and q[5] else "no number, one side has no buzz") + f", real {q[3]:.0f} in {q[4]:.0f} h, copies {q[5]:.0f} in {q[6]:.0f} h{end}")


def hours():
    d, copy = together()
    for c, name in enumerate(NAMES):
        k = d["class"] == c
        print(f"{name}: real {d['h'][k & d['real']].sum():.1f} h, " + ", ".join(f"copies less {db} dB {d['h'][k & (d['level'] == db)].sum():.1f} h" for db in LEVELS))
    first = again.load(again.FIRST)
    print(f"all: real {d['h'][d['real']].sum():.0f} h, of these the originals of the copies {first['h'].sum():.0f} h; " + ", ".join(f"copies less {db} dB {d['h'][d['level'] == db].sum():.0f} h" for db in LEVELS))


def try_():
    d, _ = together()
    rng = np.random.default_rng(1)
    _, at = np.unique(d["date"], return_inverse=True)
    animals, who = np.unique(np.char.add(d["whale"], d["level"].astype(str)), return_inverse=True)
    rate = np.array([.16, .27, .74, 1.9, 4.2, 8])[d["class"]]  # as in loud.txt
    for true in (1, .5, .25):
        said = collections.Counter()
        for _ in range(200):
            m = d["h"] * rate * np.where(d["real"], 1, 1 / true) * rng.gamma(2, .5, at.max() + 1)[at] * rng.gamma(1, 1, len(animals))[who]
            d["made"] = rng.poisson(m).astype(float)
            said[verdict(ratio(d, d["asked"], "made"))] += 1
        print(f"real whales buzz {true:g} times as often as copies: " + ", ".join(f"{q} {v}" for q, v in said.most_common()) + " of 200")


def found_again(copy):
    """Of the buzzes of the first count: is there a row in the copy, and a buzz for both readers?"""
    first = night.table(HERE.parent / "closing-in" / "buzzes.csv")
    d = again.load(again.FIRST)
    minutes = {(w, int((t - night.start(s)).total_seconds() // 60)): v for w, t, s, v in zip(d["whale"], d["when"], d["recording"], d["db"])}
    rows, old, seen, out, taken = collections.defaultdict(list), collections.defaultdict(list), set(), [], levels()
    for r in read("buzzes.csv"):
        rows[r["recorder"], r["buzz"].split("_")[1]].append(r)
    loud = {(w, m, db): v for w, m, db, v in zip(copy["of"], copy["minute"], copy["level"], copy["db"])}  # the same whale, by the clicks that both have
    side = lambda r: r["side_deg"] or r["buzz"].split("_")[3]
    for r in first:
        old[r["recorder"], r["buzz"].split("_")[1]].append(float(r["second_in_recording"]))
        rec, stamp, second = r["recorder"], r["buzz"].split("_")[1], float(r["second_in_recording"])
        whale = r["same_whale_as"] or r["whale"]
        if r["both_say_buzz"] != "yes" or (f"{rec}_{stamp}_{whale}", int(second // 60)) not in minutes or set(r["same_sound"].split()) & seen:
            continue
        seen.add(r["buzz"])
        for db in LEVELS:
            name = f"{night.start(stamp) + dt.timedelta(seconds=db):%Y%m%dT%H%M%SZ}"
            if (rec, name) not in taken:
                continue
            here = [q for q in rows.get((rec, name), ()) if abs(float(q["second_in_recording"]) - second) <= NEAR and turn(side(q), side(r)) <= SIDE]
            out.append((db, minutes[f"{rec}_{stamp}_{whale}", int(second // 60)], loud.get((f"{rec}_{stamp}_{whale}", int(second // 60), db), np.nan), bool(here), any(q["both_say_buzz"] == "yes" for q in here), stamp[:8], float(r["db_over_noise"]), r["buzz"]))
    fresh = collections.Counter()
    for (rec, name), k in rows.items():
        db = taken[rec, name]
        fresh[db] += sum(q["both_say_buzz"] == "yes" and not any(abs(float(q["second_in_recording"]) - s) <= NEAR for s in old.get((rec, stamp_of(name, db)), ())) for q in k)
    return np.array(out, dtype=[("db", int), ("was", float), ("loud", float), ("rule", bool), ("both", bool), ("date", "U8"), ("strong", float), ("buzz", "U64")]), fresh


def readers(rows):
    """The four conditions, from the answers themselves: all controls there, 24 of 30 again, 3 of 30 new at most, 2 of 40 empty moments at most, for loud and for faint whales"""
    both = {k: [r["one"] + r["two"] == "BB" for r in rows if (r["here"] or r["kind"]) == k] for k in ("again, both said B", "again, neither said B", "aside", "none", "faint")}
    print("Both readers see a buzz: " + ", ".join(f"{k} {sum(v)} of {len(v)}" for k, v in both.items()))
    yes, no, _, none, faint = both.values()
    return [len(v) for v in both.values()] == [30, 30, 60, 40, 40] and sum(yes) >= 24 and sum(no) <= 3 and max(sum(none), sum(faint)) <= 2


def count():
    if not readers(read("look-rest.csv")):
        sys.exit("NO COUNT: the readers do not meet the conditions of the plan")
    d, copy = together()
    every = d["asked"]
    print("Buzzes heard in an hour from real whales for each one from loud whales made as faint, like recorder and loudness, under 27 dB")
    q = ratio(d, every)
    tell("PLANNED", q, f". VERDICT: {verdict(q)}")
    deep = np.where(np.isnan(d["depth"]), "?", np.searchsorted((400, 600), d["depth"], side="right").astype(str))
    tell("like depth as well (under 400 m, to 600, deeper, unknown)", ratio(d, every, more=deep))
    tell(f"only recordings of the second set against copies of whales that had {LOUD} dB or more themselves", ratio(d, d["apart"]))
    tell("without the copies to which a recording with quick clicks of its own was added", ratio(d, d["clean"]))
    source, own = {(r["recorder"], r["recording"].split(".")[1], int(r["db_taken"])): r["sea_from"].removesuffix(".flac") for r in read("copies.csv")}, levels()
    yes = [r for r in read("buzzes.csv") if r["both_say_buzz"] == "yes"]
    taken = [r for r in yes for rec, name in [(r["recorder"], r["buzz"].split("_")[1])] if any(q == source[rec, stamp_of(name, own[rec, name]), own[rec, name]] and a - NEAR <= float(r["second_in_recording"]) <= b + NEAR for q, a, b in QUICK)]
    print(f"   of the {len(yes)} rows of the copies that are a buzz for both, {len(taken)} lie within {NEAR} s of such quick clicks")
    for db in LEVELS:
        tell(f"only the copies with {db} dB less", ratio(d, d["real"] | (d["level"] == db)))
    tell("all rows of the rule, whatever the readers say", ratio(d, every, "all"))
    print("By class of loudness, no vote. The planned number is one for all of them")
    for c, name in enumerate(NAMES[:-1]):
        tell(name, ratio(d, every & (d["class"] == c)))
    print("By loudness: buzzes in an hour, real | " + " | ".join(f"less {db} dB" for db in LEVELS))
    for c, name in enumerate(NAMES):
        k = d["class"] == c
        print(f"   {name}: " + " | ".join(f"{d['n'][k & s].sum() / max(d['h'][k & s].sum(), 1e-9):.2f} ({d['n'][k & s].sum():.0f} in {d['h'][k & s].sum():.1f} h)" for s in (d["real"], *(d["level"] == db for db in LEVELS))))
    out, fresh = found_again(copy)
    rng = np.random.default_rng(5)
    print("Buzzes of the first count found again: by the rule, by both readers as well")
    days, at = np.unique(out["date"], return_inverse=True)
    w = np.stack([np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) for _ in range(2000)], 1)[at]
    for db in LEVELS:
        k = out["db"] == db
        both = (w[k] * out["both"][k][:, None]).sum(0) / w[k].sum(0)
        print(f"   {db} dB less: of {k.sum()} the rule {out['rule'][k].sum()}, {out['rule'][k].mean():.0%}, both readers {out['both'][k].sum()}, {out['both'][k].mean():.0%} ({np.percentile(both, 2.5):.0%} to {np.percentile(both, 97.5):.0%}). "
              f"The whale is no longer followed in that minute for {np.isnan(out['loud'][k]).sum()}. A buzz for both where the original had no row: {fresh[db]}")
        for c, name in enumerate(NAMES):
            m = k & (np.searchsorted(CUTS, out["loud"], side="right") == c) & np.isfinite(out["loud"])
            if m.sum():
                print(f"      whale then {name}: {out['both'][m].sum()} of {m.sum()}, by the rule {out['rule'][m].sum()}")


if __name__ == "__main__":
    {"hours": hours, "try": try_, "count": count}[sys.argv[1]]()
