"""Check target windows against a producer's inventory of search intervals.

    python3 -I tools/audio_coverage.py freeze reference.csv periods.csv manifest.csv
    python3 -I tools/audio_coverage.py check received.csv windows.csv [--manifest manifest.csv]

Use canonical stream IDs. The producer declares the periods of complete logging.
A match verifies the export against that declaration only. See audio-coverage.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_overlap as ao  # noqa: E402

PERIOD = ("stream", "start", "end", "purpose", "source", "coverage_status")
MANIFEST = (*PERIOD, "clock_s", "rows", "sha256")
STATES = ("overlap", "incomplete", "missing_search_log", "covered_no_match")
STAMP = re.compile(
    r"-?\d+(?:\.\d{1,6})?|\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)"
)


def read(path, fields):
    """Use T-5295's microsecond clock. Reject ambiguous headers and finer inputs."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        header = next(csv.reader(f), [])
    unexpected = set(header) - set(fields) - {"clock_s"}
    if unexpected or len(set(header)) != len(header):
        raise ao.Fault(f"{path.name}: repeated or unexpected column, check the header against {fields}")
    rows = ao.table(path, fields)
    for r in rows:
        where = r["where"]
        if not re.fullmatch(r"\d+(?:\.\d{1,6})?", r.get("clock_s") or "0"):
            raise ao.Fault(f"{where}: use nonnegative clock_s in seconds, at most six decimals")
        for key in ("start", "end"):
            if r[key] and not STAMP.fullmatch(r[key]):
                raise ao.Fault(f"{where}: use seconds or ISO times to microsecond precision")
        if fields == ao.WINDOWS:
            if not all(r[k] for k in ("encounter", "block", "role", "date")):
                raise ao.Fault(f"{where}: missing window identifier, role or date")
            if r["role"].lower() == "target" and r["role"] != "target":
                raise ao.Fault(f"{where}: use lowercase target")
        elif fields == ao.USED:
            if not r["purpose"] or r["evidence"] not in ao.EVIDENCE:
                raise ao.Fault(f"{where}: missing purpose or invalid evidence")
            if r["purpose"].lower() == "search" and r["purpose"] != "search":
                raise ao.Fault(f"{where}: use lowercase search")
        else:
            if r["coverage_status"] != "complete":
                raise ao.Fault(f"{where}: declare only complete periods, leave gaps out")
            if "a" not in r or r["purpose"] != "search" or not r["source"]:
                raise ao.Fault(f"{where}: declare a timed search period with a source")
            if fields == MANIFEST and not (r["rows"].isdecimal() and re.fullmatch("[0-9a-f]{64}", r["sha256"])):
                raise ao.Fault(f"{where}: invalid manifest count or digest")
    return rows


def searches(used):
    by_stream = defaultdict(list)
    for row in used:
        if row["purpose"] == "search":
            by_stream[row["stream"]].append(row)
    return by_stream


def margin(x, y):
    """Positive for nominal overlap. Zero when one interval ends as the other starts."""
    return min(x["b"] - y["a"], y["b"] - x["a"])


def inventory(period, rows):
    """Bind each period to its scope and the multiset of possibly relevant searches."""
    items = []
    for u in rows:
        if "a" not in u or margin(period, u) > -period["clock"] - u["clock"]:
            items.append(json.dumps([u.get("a"), u.get("b"), u["clock"], u["evidence"],
                                     u["endpoint"], u["source"]], separators=(",", ":")))
    scope = [period[k] for k in ("stream", "a", "b", "clock", "purpose", "source", "coverage_status")]
    data = json.dumps([scope, sorted(items)], separators=(",", ":")).encode()
    return str(len(items)), hashlib.sha256(data).hexdigest()


def freeze(used, periods):
    by_stream = searches(used)
    manifest = []
    for p in periods:
        count, digest = inventory(p, by_stream[p["stream"]])
        manifest.append(dict(p, rows=count, sha256=digest))
    return manifest


def check(used, windows, manifest=()):
    """Return (encounter, date, status, reasons). A certain pair wins even on a damaged day."""
    by_stream = searches(used)
    spans = defaultdict(list)
    changed = defaultdict(list)
    for p in manifest:
        s, c = p["stream"], p["clock"]
        if inventory(p, by_stream[s]) != (p["rows"], p["sha256"]):
            changed[s].append(p)
        elif p["a"] + c < p["b"] - c:
            spans[s].append((p["a"] + c, p["b"] - c))

    dates, targets, roles = {}, defaultdict(list), {}
    for w in windows:
        who, block = w["encounter"], w["block"]
        if dates.setdefault(who, w["date"]) != w["date"] or roles.setdefault((who, block), w["role"]) != w["role"]:
            raise ao.Fault(f"{w['where']}: conflicting dates or block roles")
        if w["role"] == "target":
            targets[who].append(w)

    results = []
    for who, date in dates.items():
        hit = False
        reasons = set()
        if not targets[who]:
            reasons.add("no_target")
        for w in targets[who]:
            s = w["stream"]
            for u in by_stream[s]:
                if "a" not in u:
                    reasons.add("untimed_search")
                    continue
                slack = w["clock"] + u["clock"]
                m = margin(w, u)
                if m > slack:
                    hit = True
                elif m > -slack:
                    reasons.add("uncertain_clock")

            # Expand the target first. Shrink each independent period before taking the union.
            a, b = w["a"] - w["clock"], w["b"] + w["clock"]
            if any(margin(w, p) > -w["clock"] - p["clock"] for p in changed[s]):
                reasons.add("changed_export")
            covered = ao.union([(max(a, x), min(b, y)) for x, y in spans[s] if x < b and a < y])
            if covered < b - a:
                reasons.add("coverage_gap" if by_stream[s] or covered else "no_search_rows")

        if hit:
            state = "overlap"
        elif "no_search_rows" in reasons:
            state = "missing_search_log"
        else:
            state = "incomplete" if reasons else "covered_no_match"
        results.append((who, date, state, sorted(reasons)))
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    actions = parser.add_subparsers(dest="action", required=True)
    producer = actions.add_parser("freeze", help="record search rows in declared complete periods")
    producer.add_argument("reference", type=Path)
    producer.add_argument("periods", type=Path)
    producer.add_argument("output", type=Path)
    audit = actions.add_parser("check", help="check a received log against a separate manifest")
    audit.add_argument("received", type=Path)
    audit.add_argument("windows", type=Path)
    audit.add_argument("--manifest", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "freeze":
            records = freeze(read(args.reference, ao.USED), read(args.periods, PERIOD))
            with args.output.open("x", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=MANIFEST, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(records)
        else:
            used = read(args.received, ao.USED)
            manifest = read(args.manifest, MANIFEST) if args.manifest else []
            records = check(used, read(args.windows, ao.WINDOWS), manifest)
            for who, date, state, reasons in records:
                print(who, date, state, ",".join(reasons) or "-", sep="\t")
            for state in STATES:
                dates = [d for _, d, group, _ in records if group == state]
                print(f"{state}: {len(dates)}/{len(records)} encounters on {len(set(dates))} dates")
            other = Counter(u["purpose"] for u in used if u["purpose"] != "search")
            if other:
                print("Not counted as searches:", ", ".join(f"{k} {n}" for k, n in sorted(other.items())))
            quiet = {p["stream"] for p in manifest} - {u["stream"] for u in used if u["purpose"] == "search"}
            if quiet:
                print("Declared complete, no search logged, check the spelling:", ", ".join(sorted(quiet)))
            print("Coverage is relative to the declared search export. Planned intervals cannot prove actual use.")
    except (ValueError, ArithmeticError, OSError, csv.Error) as exc:
        print(f"cannot audit: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
