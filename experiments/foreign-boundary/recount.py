"""Recount adjacent returns independently. Python 3.10+, standard library."""
import csv
import runpy
from contextlib import redirect_stdout
from io import StringIO
from math import dist
import hashlib
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from itertools import groupby
from pathlib import Path


def check(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected revision of {path.name}")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def gaps(r):
    return tuple(float(r[f"ICI{i}"]) for i in range(1, 5))


def eligible_fives(raw):
    # For five-click donors require exactly four in-duration gaps.
    for r in raw:
        if float(r["nClicks"]) != 5:
            continue
        x = gaps(r)
        limit = float(r["Duration"]) + 0.0001
        if min(x) < .001 or sum(x) >= limit:
            continue
        if any(float(r[f"ICI{i}"] or 0) > 0 and
               sum(float(r[f"ICI{j}"] or 0) for j in range(1, i+1)) < limit
               for i in range(5, 41)):
            continue
        yield r


def ballot(pool, target):
    y = gaps(target)
    ranked = ((sum((a-b)**2 for a, b in zip(x, y)), label)
              for x, label in pool)
    return Counter(label for _, label in sorted(ranked)[:5])


def votes(raw, target):
    return ballot([(gaps(r), r["guy_coda_type"]) for r in eligible_fives(raw)], target)


def count(rows, mask=(), exclude=False, *, pairs=None):
    data = []
    for line, r in enumerate(rows, 2):
        if exclude and r["Tag"] == "sw061b":
            continue
        start = float(r["TsTo"])
        form = "" if line in mask else r["guy_coda_type"].strip()
        data.append((r["REC"], start, start + float(r["Duration"]), line,
                     form, r["Focal"], r["Tag"]))
    hits = set()
    eligible = prior = rivals = wins = 0
    expected = weight = Fraction()
    for rec, block in groupby(sorted(data), key=lambda x: x[0]):
        g = list(block)
        for i in range(1, len(g)):
            a, b = g[i-1:i+1]
            if (a[5], b[5]) != ("0.0", "1.0") or not (a[4] and b[4]):
                continue
            if not 0 <= b[1] - a[2] <= 10:
                continue
            recent = [r[4] for r in g[:i] if r[5] == "1.0" and r[4]][-5:]
            if len(recent) < 2 or a[4] in recent:
                continue
            eligible += 1
            if pairs is not None:
                key = (rec, a[1], b[1])
                if key in pairs:
                    raise ValueError("Ambiguous return identity")
                pairs.add(key)
            hit = a[4] == b[4]
            if hit:
                hits.add((rec, a[1], b[1]))
                prior += any(r[6] == a[6] and r[5] == "1.0" and
                             r[2] < a[1] and r[4] == a[4] for r in data)
            options = {a[4]} | {r[4] for r in g[:i-1] if r[5] == "0.0"
                                and b[1]-60 <= r[1] < a[1] and r[4]
                                and r[4] not in recent}
            if len(options) > 1:
                rivals += 1
                wins += hit
                weight += Fraction(1, len(options))
                expected += Fraction(int(b[4] in options), len(options))
    return hits, (len(hits), eligible, prior, wins, rivals, expected, weight)


def follow_up(raw, full):
    print("Post hoc checks on the full repair")
    before, after = set(), set()
    count(raw, pairs=before)
    count(full, pairs=after)
    print("eligible pairs retained", len(before & after),
          "added", len(after - before), "lost", len(before - after))

    a, b = full[173:175]
    assert a["Date"] == b["Date"] == "02-03-2015"
    assert a["Tag"] == b["Tag"] == "sw061b"
    label = b["guy_coda_type"]
    prior = [r for r in full if r["Tag"] == b["Tag"] and r["Focal"] == "1.0"
             and float(r["TsTo"]) + float(r["Duration"]) < float(a["TsTo"])]
    matching = [r for r in prior if r["guy_coda_type"].strip() == label]
    print("earlier focal rows", len(prior), "same form", len(matching),
          "unchanged", sum(r in raw for r in matching))

    # S19A uses both numeric and Hebrew month names across tags.
    excluded = {"02-03-2015", "02-מרץ-2015"}
    other_dates = [r for r in raw if r["Date"] not in excluded]
    print("excluded rows across both date spellings", len(raw) - len(other_dates))
    for line, target in [(175, a), (176, b)]:
        print("excluding 2 March 2015", line, votes(other_dates, target).most_common())

    fives = [r for r in prior if float(r["nClicks"]) == 5]
    print("earlier focal fives", len(fives), "same form",
          sum(r["guy_coda_type"] == label for r in fives))
    pool = [(gaps(r), r["guy_coda_type"]) for r in eligible_fives(other_dates)]
    test = [r for r in eligible_fives(raw) if r["Date"] in excluded]
    unanimous = [r for r in test if ballot(pool, r)[label] == 5]
    print("other-date donors", len(pool), "test", len(test), "source positives",
          sum(r["guy_coda_type"] == label for r in test))
    print("unanimous calls for", label, len(unanimous), "source labels",
          Counter(r["guy_coda_type"] for r in unanimous).most_common())

    # Same-tag, same-bout C definition in #4340. Roles need not be individuals.
    for i, r in enumerate(full, 2):
        lead = float(a["TsTo"]) - float(r["TsTo"])
        if (r["Tag"] == a["Tag"] and r["Bout"] == a["Bout"]
                and r["Focal"] == "0.0" and r["Whale"] != a["Whale"]
                and r["guy_coda_type"] == label and lead > float(r["Duration"])):
            print("C line", i, "lead seconds", round(lead, 4),
                  "same recording", r["REC"] == a["REC"],
                  "original form", raw[i-2]["guy_coda_type"] if i <= len(raw)+1 else None,
                  "unchanged row", r in raw)


def final_checks(tables, dialogue, omit):
    """Retrospective checks. Preserve adjacency and identify rows by source line."""
    raw, full = tables["original"], tables["full"]
    a, b = full[173:175]
    changed = {i for i, (x, y) in enumerate(zip(raw, full), 2) if x != y}
    assert changed == omit
    appended = set(range(len(raw) + 2, len(full) + 2))
    hits, summary = count(full, mask=changed | appended)
    print("mask changed and appended", len(changed), len(appended), *summary,
          "same hits as original", hits == count(raw)[0])

    start = float(a["TsTo"])
    earlier = [r for r in raw if r["Tag"] == a["Tag"] and float(r["TsTo"]) < start]
    donors = list(eligible_fives(earlier))
    assert all(float(r["TsTo"]) + float(r["Duration"]) < start for r in donors)
    print("earlier same-tag donors", len(donors))
    for line, target in [(175, a), (176, b)]:
        print("same-tag before A", line, votes(earlier, target).most_common())

    # Audit retained option sets as well as numerators and denominators.
    parent = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "foreign-history" / "score.py"))
    for name, rows in tables.items():
        marks = [parent["mark"](i, r) for i, r in enumerate(rows, 2)]
        with redirect_stdout(StringIO()):
            cases = list(parent["parent"](marks))
        options = {(x.rec, x.start, y.start): opts for x, y, _, opts in cases}
        matches = {(x.rec, x.start, y.start) for x, y, _, _ in cases if x.form == y.form}
        keys = set()
        independent, _ = count(rows, pairs=keys)
        assert len(cases) == len(keys) and options.keys() == keys and matches == independent
        if name == "original":
            base = options
        print("parent", name, "pairs", len(keys), "hits", len(matches),
              "added", len(keys - base.keys()), "lost", len(base.keys() - keys),
              "changed options", sum(options[k] != base[k] for k in keys & base.keys()))
        if name == "full":
            key = (a["REC"], start, float(b["TsTo"]))
            history, = [h for x, y, h, _ in cases if (x.rec, x.start, y.start) == key]
            print("extra pair options", sorted(options[key]), "recent B", [r.form for r in history])

    # Compare four split fragments to the nearest start on the same S01 recording.
    source = [r for r in read(dialogue) if r["REC"] == a["REC"]]
    parts = [r for r in full if r["REC"] == a["REC"] and 7181 < float(r["TsTo"]) < 7185]
    assert len(parts) == 4
    aligned = [min(source, key=lambda s: abs(float(s["TsTo"]) - float(r["TsTo"])))
               for r in parts]
    assert len({s["TsTo"] for s in aligned}) == 4
    for r, s in zip(parts, aligned):
        assert r["Whale"] == s["Whale"] and float(r["nClicks"]) == float(s["nClicks"]) == 5
    print("S01 distinct fragments", len(parts), "largest start difference ms",
          round(1000 * max(abs(float(r["TsTo"]) - float(s["TsTo"]))
                           for r, s in zip(parts, aligned)), 4),
          "largest gap difference s", max(abs(x-y) for r, s in zip(parts, aligned)
                                          for x, y in zip(gaps(r), gaps(s))))

    pool = [r for r in eligible_fives(raw) if r["Date"] not in {"02-03-2015", "02-מרץ-2015"}]
    for label, sample in [
        ("same-day source forms", [r for r in eligible_fives(raw)
                                   if r["Date"] in {"02-03-2015", "02-מרץ-2015"}]),
        ("earlier focal five-click forms", [r for r in full if r["Tag"] == a["Tag"]
            and r["Focal"] == "1.0" and float(r["nClicks"]) == 5
            and float(r["TsTo"]) + float(r["Duration"]) < start]),
    ]:
        print(label, Counter(r["guy_coda_type"] for r in sample).most_common())
    print("other-date donor forms", Counter(r["guy_coda_type"] for r in pool).most_common())
    for line, target in [(175, a), (176, b)]:
        nearest = sorted((dist(gaps(r), gaps(target)), r["Date"].replace("מרץ", "03").replace("מאי", "05"))
                         for r in pool)[:5]
        print("other-date neighbours ms", line, [(round(x*1000, 3), day) for x, day in nearest])


def main(source, dialogue, repair):
    check(source, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    check(dialogue, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    check(repair / "mend.py", "ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17")
    check(repair / "rows.csv", "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    raw = read(source)
    omit = {3608} | {int(r["line"]) for r in read(repair / "rows.csv")}
    assert len(omit) == 77
    tables = {"original": raw}
    with tempfile.TemporaryDirectory() as tmp:
        for name, args in [("clicks", ["--clicks"]), ("full", []),
                           ("S01", ["--s01", dialogue])]:
            dest = Path(tmp) / name
            subprocess.run([sys.executable, "-I", repair / "mend.py", source,
                            dest, *args], check=True, stdout=subprocess.DEVNULL)
            tables[name] = read(dest)
    tables["omit"] = [r for i, r in enumerate(raw, 2) if i not in omit]
    base = count(raw)[0]
    print("version hits eligible prior_same_tag wins rivals expected total_weight")
    for name, rows in tables.items():
        hits, summary = count(rows)
        print(name, *summary)
        print(name+"-without-sw061b", *count(rows, exclude=True)[1])
        print("added", len(hits-base), "lost", len(base-hits))
        if name in ("full", "S01"):
            a, b = rows[173:175]
            assert hits-base == {(a["REC"], float(a["TsTo"]), float(b["TsTo"]))}
            for line in (175, 176):
                r = rows[line-2]
                ballot = votes(raw, r)
                print(line, r["guy_coda_type"], ballot.most_common())
                assert ballot.most_common(1)[0][0] == r["guy_coda_type"]
            for mask in [(175,), (176,), (175, 176)]:
                h, s = count(rows, mask)
                print("mask", mask, *s, "same hits as original", h == base)

    follow_up(raw, tables["full"])
    final_checks(tables, dialogue, omit)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
