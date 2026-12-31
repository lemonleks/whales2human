"""Score the frozen Blake gap comparison using archived derived tables."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import gzip
import hashlib
from pathlib import Path
import random
import re
import subprocess

HERE = Path(__file__).resolve().parent
PIN = "9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c"
METHODS = "transfer last median mean trend mirror early late reverse".split()
VOTES = ("transfer", "early", "late", "reverse")
RECORDERS = ("BLE2018-384", "BLE2019-705")
FLOW = ("propeller", "witness abstained", "no reference", "witness outside cadence",
        "gap outside doubled band", "unfair window", "ordinary mark in window", "eligible")


def inputs():
    plan = (HERE / "plan.md").read_text(encoding="utf-8")
    hashes = dict(re.findall(r"^\| `([^`]+)` \| `([a-f0-9]{64})` \|$", plan, re.M))
    assert len(hashes) == 8
    result = {}
    for name, expected in hashes.items():
        raw = subprocess.check_output(["git", "show", f"{PIN}:experiments/{name}"])
        assert hashlib.sha256(raw).hexdigest() == expected, name
        if name.endswith(".gz"):
            raw = gzip.decompress(raw)
        result[name] = list(csv.DictReader(raw.decode("utf-8").splitlines()))
    return result


def index(rows, key):
    result = {}
    for row in rows:
        k = key(row)
        assert k not in result, k
        result[k] = row
    return result


def key(row):
    return row["target"], int(row["t4"])


def track(row):
    return row["recording"], int(row["whale"])


def ships(data):
    listed, flagged = {}, {}
    for recorder in RECORDERS:
        whales = index(data[f"whale-minutes/whales/{recorder}.csv.gz"], track)
        beats = index((r for r in data["whale-minutes/beats.csv.gz"] if r["recorder"] == recorder), track)
        assert whales.keys() == beats.keys(), recorder
        listed[recorder] = {k[0] for k in whales}
        flagged[recorder] = {k[0] for k, row in whales.items()
                             if F(row["uneven"]) >= 8 and F(beats[k]["power"]) >= 6}
    return listed, flagged


def filenames(view):
    for field, recorder, number in zip(("file_a", "file_b"), RECORDERS, (384, 705)):
        filename = view[field].rsplit("/", 1)[-1]
        match = re.fullmatch(rf"AMAR{number}\.(\d{{8}}T\d{{6}}Z)\.flac", filename)
        assert match, filename
        yield recorder, match[1]


def plausible(peak, anchor, end, h2):
    return all(3*h2 <= 10*length <= 7*h2 for length in (peak-anchor, end-peak))


def classify(proposal, searches, reference, excluded):
    anchor = int(proposal["t4"])
    gaps = sorted(int(proposal[f"t{i+1}"])-int(proposal[f"t{i}"]) for i in range(4))
    assert gaps[0] > 0
    h2 = gaps[1] + gaps[2]
    row = dict(h2=h2, reference=reference)
    if proposal["transfer"]:
        d = int(proposal["next_w"]) - int(proposal["w4"])
        transfer = anchor + d
        row["witness_step"] = d
        for method, center in zip(VOTES, (transfer, transfer-1920, transfer+1920, transfer)):
            search = searches[method]
            assert int(search["center"]) == center
            nearest = int(search["nearest"])
            near = int(search["near"])
            assert near == (abs(nearest-center) <= 64)
            delta = int(search["delta"])
            assert abs(delta) <= 64
            row.update({f"{method}_center": center, f"{method}_nearest": nearest,
                        f"{method}_near": near, f"{method}_peak": center + delta,
                        f"{method}_wave_hit": int(search["hit"])})
        if reference is not None:
            assert 2400 <= reference-anchor <= 19200
            row["gap"] = reference-anchor
    if excluded:
        reason = "propeller"
    elif not proposal["transfer"]:
        reason = "witness abstained"
    elif reference is None:
        reason = "no reference"
    elif not 2*h2 <= 5*d <= 3*h2:
        reason = "witness outside cadence"
    elif not 4*h2 <= 5*(reference-anchor) <= 6*h2:
        reason = "gap outside doubled band"
    elif not all(plausible(row[f"{method}_center"]+edge, anchor, reference, h2)
                 for method in VOTES[:3] for edge in (-64, 64)):
        reason = "unfair window"
    elif any(row[f"{method}_near"] for method in VOTES[:3]):
        reason = "ordinary mark in window"
    else:
        reason = "eligible"
        row["weight"] = 1
        for method in VOTES:
            row[method] = int(row[f"{method}_wave_hit"] == 1 and
                              plausible(row[f"{method}_peak"], anchor, reference, h2))
    row["reason"] = reason
    return row


def coverage(data):
    tables = {Path(name).stem: rows for name, rows in data.items() if name.startswith("unmarked-blake/")}
    views = index(tables["views"], lambda r: r["target"])
    proposals = index(tables["proposals"], key)
    refs = index(tables["withheld"], key)
    stages = index(tables["stages"], key)
    hits = defaultdict(dict)
    for row in tables["hits"]:
        k, method = key(row), row["method"]
        assert method not in hits[k]
        assert row["hit"] in ("0", "1")
        hits[k][method] = row
    assert hits.keys() == proposals.keys()
    assert refs.keys() == {k for k, row in proposals.items() if row["transfer"]}
    assert stages.keys() <= refs.keys()
    dates, listings, blocked, rows = defaultdict(set), Counter(), set(), []
    listed, flagged = ships(data)
    for target, view in views.items():
        panel = view["panel"]
        dates[panel].add(view["date"])
        files = tuple(filenames(view))
        if any(stamp in flagged[recorder] for recorder, stamp in files):
            blocked.add(target)
        else:
            listings[panel, sum(stamp in listed[recorder] for recorder, stamp in files)] += 1
    for k, proposal in proposals.items():
        target, anchor = k
        view = views[target]
        assert view["witness"] == proposal["witness"]
        searches = hits[k]
        assert {m: proposal[m] for m in METHODS if proposal[m]} == {m: s["center"] for m, s in searches.items()}
        ref = refs.get(k, {}).get("reference")
        row = classify(proposal, searches, int(ref) if ref else None, target in blocked)
        stage = stages.get(k)
        if stage is not None:
            assert int(stage["center"]) == row["transfer_center"]
            assert stage["hit"] == searches["transfer"]["hit"]
            row["stage"] = stage["stage"]
        rows.append(dict(target=target, witness=view["witness"], date=view["date"], panel=view["panel"],
                         anchor=anchor, **row))
    return dates, listings, Counter(views[t]["panel"] for t in blocked), rows


def margin(n, transfer, early, late):
    return 100 * (transfer-max(early, late)) / n


def span(values):
    if not values:
        return "undefined"
    values.sort()
    edges = []
    for q in (0.025, 0.975):
        position = q * (len(values)-1)
        i = int(position)
        edges.append(values[i] + (position-i)*(values[min(i+1, len(values)-1)]-values[i]))
    return edges


def uncertainty(by_date, totals):
    rng = random.Random(5229)
    draws = []
    count = len(by_date)
    for _ in range(20000):
        selected = [by_date[rng.randrange(count)] for _ in range(count)]
        n, *votes = map(sum, zip(*selected))
        if n:
            draws.append(margin(n, *votes))
    empty_draws = 20000-len(draws)
    deletions = []
    for date in by_date:
        n, *votes = [total-removed for total, removed in zip(totals, date)]
        if n:
            deletions.append(margin(n, *votes))
    return span(draws), empty_draws, deletions


def fmt_interval(pair):
    return "undefined" if pair == "undefined" else f"{pair[0]:+.3f} to {pair[1]:+.3f}"


def summarize(panel, dates, panel_rows, listed, blocked):
    reasons = Counter(row["reason"] for row in panel_rows)
    print(f"{panel} roster: {sum(listed)+blocked} pairs, {len(dates)} dates, {blocked} flagged pairs")
    print(f"{panel} unflagged pairs by listed instruments (both/one/neither): {'/'.join(map(str, listed))}")
    print(f"{panel} flow: {len(panel_rows)} histories; " + "; ".join(f"{g}={reasons[g]}" for g in FLOW))
    eligible = [r for r in panel_rows if r["reason"] == "eligible"]
    dates = sorted(dates)
    by_date = []
    print(f"{panel} date counts (n/transfer/early/late/reverse)")
    for date in dates:
        rows = [r for r in eligible if r["date"] == date]
        scores = (len(rows), *(sum(r[m] for r in rows) for m in VOTES))
        by_date.append(scores[:4])
        print(f"{panel} {date} " + "/".join(map(str, scores)))
    n, transfer, early, late = totals = tuple(map(sum, zip(*by_date)))
    active = sum(bool(day[0]) for day in by_date)
    reverse = sum(r["reverse"] for r in eligible)
    rival = "early" if early >= late else "late"
    wins = sum(r["transfer"] > r[rival] for r in eligible)
    losses = sum(r["transfer"] < r[rival] for r in eligible)
    print(f"{panel} eligible {n} on {active} dates: transfer {transfer}, early {early}, late {late}, reverse {reverse}")
    print(f"{panel} against {rival}: {wins} wins, {losses} losses")
    found = [r for r in eligible if r["transfer"]]
    isolated = sum(abs(r["transfer_nearest"]-r["transfer_center"]) > 192 for r in found)
    stages = sorted(Counter(r.get("stage", "not traced") for r in found).items())
    print(f"{panel} transfer hits guaranteed >8 ms from a mark: {isolated}/{transfer}; stages {dict(stages)}")
    band, empty_draws, deletions = uncertainty(by_date, totals)
    deletion_bounds = (min(deletions), max(deletions)) if deletions else "undefined"
    gain = margin(*totals) if n else None
    gains = ((f"{gain:+.3f} pp (early {100*(transfer-early)/n:+.3f}, late {100*(transfer-late)/n:+.3f})")
             if n else "undefined")
    print(f"{panel} gain {gains}; 95% {fmt_interval(band)} ({empty_draws} empty draws); "
          f"date deletion {fmt_interval(deletion_bounds)} ({len(dates)-len(deletions)} undefined)")
    verdict = "descriptive"
    if panel == "R":
        verdict = "inconclusive"
        if n >= 20 and active >= 4 and band != "undefined" and len(deletions) == len(dates):
            supported = 20*(transfer-max(early, late)) >= 3*n and band[0] > 0 and min(deletions) > 0
            verdict = "supported" if supported else "did not hold"
    print(f"{panel} verdict: {verdict}")


def self_test():
    p = dict(t0="0", t1="8000", t2="16000", t3="24000", t4="32000", w4="33000", next_w="41000",
             transfer="40000")
    searches = {method: dict(center=str(center), hit=str(int(method == "transfer")), delta="0",
                             near="0", nearest="32000")
                for method, center in zip(VOTES, (40000, 38080, 41920, 40000))}
    row = classify(p, searches, 48000, False)
    assert row["reason"] == "eligible" and [row[m] for m in VOTES] == [1, 0, 0, 0]
    searches["early"]["hit"] = "1"
    row = classify(p, searches, 48000, False)
    assert row["reason"] == "eligible" and [row[m] for m in VOTES] == [1, 1, 0, 0]
    searches["early"].update(near="1", nearest="38144")
    assert classify(p, searches, 48000, False)["reason"] == "ordinary mark in window"
    print("Three synthetic comparisons passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--ledger", type=Path, help="write the restricted per-history audit CSV")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    dates, listings, blocked, rows = coverage(inputs())
    for panel in ("R", "F"):
        summarize(panel, dates[panel], [r for r in rows if r["panel"] == panel],
                  [listings[panel, n] for n in (2, 1, 0)], blocked[panel])
    if args.ledger is not None:
        fields = list(dict.fromkeys(k for row in rows for k in row))
        with args.ledger.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fields)
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
