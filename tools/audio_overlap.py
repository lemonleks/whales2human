"""Which seconds of a planned test were used before, and for what?

    python3 -I tools/audio_overlap.py USED.csv WINDOWS.csv [--alias ALIAS.csv]
                                      [--exclude target:search] [--exclude any:score] [--all]

USED.csv, one row for each stretch of sound that was used earlier:
    stream    the physical recording, for example deployment and channel. Not the file name.
    start,end UTC, 2018-06-04T15:20:09.058Z or seconds since 1970. The end does not belong to the stretch.
              Both empty: something of this stream was used, nobody wrote down what.
    purpose   search, training, calibration, score or another single word
    evidence  planned, read, scored or unknown
    endpoint  what was scored, if purpose is score
    source    where this is written down, with the revision
WINDOWS.csv, one row for each stretch of a planned window. A window with a hole in the recording has several rows:
    stream,start,end    as above
    encounter,date,block
    role      target, control, history or another single word
Both may have a column clock_s: by how many seconds the times of this row may be off.
ALIAS.csv has the columns alias,stream.

The program reads these tables and nothing else. It opens no sound and no result, and it excludes nothing by itself.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, DecimalException, InvalidOperation, ROUND_HALF_EVEN, localcontext
from pathlib import Path

TICKS = 1_000_000                                   # whole microseconds, so that touching ends give exactly zero
EVIDENCE = ("planned", "read", "scored", "unknown")
USED = ("stream", "start", "end", "purpose", "evidence", "endpoint", "source")
WINDOWS = ("stream", "start", "end", "encounter", "date", "block", "role")


class Fault(ValueError):
    pass


def rounded_us(seconds: Decimal) -> int:
    """Keep all supplied digits until the single rounding step."""
    if not seconds.is_finite():
        raise ValueError
    with localcontext() as ctx:
        ctx.prec = max(ctx.prec, len(seconds.as_tuple().digits))
        return int(seconds.scaleb(6).to_integral_value(rounding=ROUND_HALF_EVEN))


def ticks(text: str, where: str) -> int:
    """Whole microseconds since 1970, rounded to nearest with ties to even."""
    try:
        try:
            value = Decimal(text)
        except InvalidOperation:
            # Remove fractional seconds before fromisoformat can truncate or reject them.
            # Offsets must be whole seconds. A whole second is an even number of ticks,
            # so rounding the fraction alone works before 1970 and across a second.
            stamp = text
            fraction = 0
            if "." in text or "," in text:
                match = re.fullmatch(
                    r"(.+?[Tt ]\d{2}:?\d{2}:?\d{2})[.,](\d+)(Z|[+-]\d{2}(?::?[0-5]\d){0,2})?", text)
                if not match:
                    raise ValueError
                whole, digits, zone = match.groups()
                stamp = whole + (zone or "")
                fraction = rounded_us(Decimal("0." + digits))
            # fromisoformat normalizes +00:60 to +01:00 and +00:00:60 to +00:01.
            # Reject these typos even when the local time has no fractional part.
            zone_parts = re.search(r"[+-]\d{2}:?(\d{2})(?::?(\d{2}))?$", stamp)
            if zone_parts and any(int(part) >= 60 for part in zone_parts.groups("0")):
                raise ValueError
            at = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if at.tzinfo is None:
                raise Fault(f"{where}: the time {text!r} has no zone, add Z for UTC")
            span = at - datetime.fromisoformat("1970-01-01T00:00:00+00:00")
            return (span.days * 86400 + span.seconds) * TICKS + fraction
        return rounded_us(value)
    except Fault:
        raise
    except (DecimalException, ValueError, OverflowError):
        raise Fault(f"{where}: cannot read the time {text!r}") from None


def table(path: Path, need: tuple[str, ...]) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in need if c not in (reader.fieldnames or [])]
        if missing:
            raise Fault(f"{path.name}: no column {', '.join(missing)}")
        rows = []
        for r in reader:
            where = f"{path.name} line {reader.line_num}"
            if None in r or None in r.values():
                raise Fault(f"{where}: not as many fields as the header")
            r = {k: v.strip() for k, v in r.items()}
            if not r["stream"]:
                raise Fault(f"{where}: no stream")
            r["where"] = where
            rows.append(r)
            if "start" not in need:
                continue
            # A clock error is a duration. Check its sign before rounding to ticks.
            try:
                error = Decimal(r.get("clock_s") or "0")
                if not error.is_finite():
                    raise ValueError
                if error < 0:
                    raise Fault(f"{where}: clock_s is below zero")
                r["clock"] = rounded_us(error)
            except Fault:
                raise
            except (DecimalException, ValueError, OverflowError):
                raise Fault(f"{where}: clock_s must be finite numeric seconds") from None
            if r["start"] and r["end"]:
                r["a"], r["b"] = ticks(r["start"], where), ticks(r["end"], where)
                if r["b"] <= r["a"]:
                    raise Fault(f"{where}: the end is not after the start")
            elif r["start"] or r["end"] or "encounter" in need:
                raise Fault(f"{where}: start or end is missing")
    return rows


def aliases(path: Path | None) -> dict[str, set[str]]:
    """Every name with the streams it may mean."""
    out = defaultdict(set)
    for r in table(path, ("alias", "stream")) if path else []:
        out[r["alias"]].add(r["stream"])
    return out


def union(pieces: list[tuple[int, int]]) -> int:
    """Length of the union, so that a second read of the same seconds adds nothing."""
    total, reach = 0, None
    for a, b in sorted(pieces):
        if reach is None or a > reach:
            total, reach = total + b - a, b
        elif b > reach:
            total, reach = total + b - reach, b
    return total


def compare(used: list[dict], windows: list[dict], names: dict[str, set[str]]) -> list[dict]:
    """One entry for each planned window (encounter and block), with everything that touches it."""
    by_stream, unwritten, doubtful = defaultdict(list), defaultdict(list), defaultdict(list)
    for u in used:
        streams = names.get(u["stream"], {u["stream"]})
        for s in streams:
            (doubtful if len(streams) > 1 else by_stream if "a" in u else unwritten)[s].append(u)
    out = {}
    for w in windows:
        key = w["encounter"], w["block"]
        e = out.setdefault(key, {"encounter": w["encounter"], "block": w["block"], "date": w["date"], "role": w["role"],
                                 "length": [], "hits": [], "near": [], "notes": []})
        if (e["date"], e["role"]) != (w["date"], w["role"]):
            raise Fault(f"{w['where']}: encounter {w['encounter']} block {w['block']} has two dates or two roles")
        e["length"].append((w["a"], w["b"]))
        streams = names.get(w["stream"], {w["stream"]})
        if len(streams) > 1:
            e["notes"].append(f"{w['stream']} may be " + " or ".join(sorted(streams)))
        for s in sorted(streams):
            if not (by_stream[s] or unwritten[s] or doubtful[s]):
                e["notes"].append(f"no record for {s}")
            e["notes"] += [f"use not written down ({u['where']})" for u in unwritten[s]]
            for u in by_stream[s] + (doubtful[s] if len(streams) == 1 else []):
                if "a" not in u:
                    e["notes"].append(f"use not written down, stream unclear ({u['where']})")
                    continue
                a, b, slack = max(w["a"], u["a"]), min(w["b"], u["b"]), w["clock"] + u["clock"]
                sure = len(streams) == 1 and len(names.get(u["stream"], "1")) == 1
                if b > a and sure:
                    e["hits"].append((a, b, u))
                margin = min(u["b"] - w["a"], w["b"] - u["a"])      # the shift that parts them, or brings them together
                if -slack < margin <= slack or b > a and not sure:
                    e["near"].append(u)              # the clocks or the names decide whether it overlaps at all
    return list(out.values())


def touched(entry: dict, purposes: set[str]) -> bool:
    return any("any" in purposes or u["purpose"] in purposes for _, _, u in entry["hits"])


def rule(text: str) -> tuple[str, set[str]]:
    role, _, purposes = text.partition(":")
    if not role or not purposes:
        raise Fault(f"--exclude {text}: write role:purpose, for example target:search or any:any")
    return role, set(purposes.split(","))


def out_by(entries: list[dict], role: str, purposes: set[str]) -> set[str]:
    """Encounters with such an overlap in a window of this role."""
    return {e["encounter"] for e in entries if role in ("any", e["role"]) and touched(e, purposes)}


def seconds(n: int) -> str:
    return f"{Decimal(n) / TICKS:.3f}"


def report(used, windows, names, rules=(), everything=False) -> list[str]:
    entries = compare(used, windows, names)
    dates = defaultdict(set)
    for e in entries:
        dates[e["encounter"]].add(e["date"])
    for who, some in dates.items():
        if len(some) > 1:
            raise Fault(f"encounter {who} has the dates {', '.join(sorted(some))}")

    def count(some) -> str:
        return f"{len(some)} encounters on {len({d for who in some for d in dates[who]})} dates"

    out = [f"{len(entries)} windows, {count(dates)}. {len(used)} rows of earlier use."]
    out.append("\nwindows with an overlap" + ("" if everything else " or an open question") + ":")
    for e in entries:
        parts = defaultdict(list)
        for a, b, u in e["hits"]:
            parts[u["purpose"] + (f" of {u['endpoint']}" if u["endpoint"] else ""), u["evidence"]].append((a, b, u["where"]))
        notes = list(dict.fromkeys(e["notes"] + [f"clock or name decides ({u['where']})" for u in e["near"]]))
        if not (parts or notes or everything):
            continue
        out.append(f"  {e['encounter']}  {e['block']}  {e['role']}  {e['date']}  used {seconds(union([h[:2] for h in e['hits']]))} of {seconds(union(e['length']))} s")
        for (purpose, evidence), some in sorted(parts.items()):
            out.append(f"      {seconds(union([x[:2] for x in some]))} s  {purpose}, {evidence}  ({', '.join(dict.fromkeys(x[2] for x in some))})")
        out += [f"      ? {n}" for n in notes]
    roles = list(dict.fromkeys(e["role"] for e in entries))
    out.append("\nencounters with any earlier use, by role of the window:")
    out += [f"  {r}: {count(out_by(entries, r, {'any'}))}" for r in roles + (["any"] if len(roles) > 1 else [])]
    open_ = {e["encounter"] for e in entries if e["notes"] or e["near"]}
    if open_:
        out.append(f"  with an open question: {count(open_)}. No overlap found there does not mean unused.")
    if rules:
        out.append("\nleft under each rule (nothing is excluded by this program):")
        gone = [(r, out_by(entries, *rule(r))) for r in rules]
        for r, some in gone + ([("all of them", set().union(*(s for _, s in gone)))] if len(gone) > 1 else []):
            out.append(f"  without {r}: {count(set(dates) - some)}, {len(some)} encounters go")
    out.append("\nOverlap says that the same sound was used. It does not say that somebody saw the result of this test.")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("used", type=Path)
    parser.add_argument("windows", type=Path)
    parser.add_argument("--alias", type=Path)
    parser.add_argument("--exclude", action="append", default=[], metavar="ROLE:PURPOSE[,PURPOSE]")
    parser.add_argument("--all", action="store_true", help="also show windows without any overlap")
    args = parser.parse_args(argv)
    try:
        used, windows = table(args.used, USED), table(args.windows, WINDOWS)
        for u in used:
            if u["evidence"] not in EVIDENCE:
                raise Fault(f"{u['where']}: evidence is {u['evidence']!r}, not one of {', '.join(EVIDENCE)}")
            if not u["purpose"]:
                raise Fault(f"{u['where']}: no purpose")
        print("\n".join(report(used, windows, aliases(args.alias), args.exclude, args.all)))
    except (Fault, OSError, UnicodeDecodeError, csv.Error) as fault:
        print(f"cannot compare: {fault}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
