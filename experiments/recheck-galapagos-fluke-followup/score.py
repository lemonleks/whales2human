"""Replay the frozen S1645E provenance audit with the pinned scan CSV."""

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean

PIN = "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18"
STEP = timedelta(minutes=5)
MARGIN = timedelta(minutes=90)


@dataclass(frozen=True)
class Scan:
    ordinal: int
    day: str
    start: datetime
    source: tuple
    adults: int | None
    state: str
    flukes: int | None

    @property
    def bin(self):
        return self.day, self.start

    @property
    def context(self):
        band = 0 if self.adults <= 3 else 1 if self.adults <= 7 else 2
        return self.flukes, self.state, band


def number(value, floor=0):
    if re.fullmatch(r"[0-9]+", value):
        output = int(value)
        if output >= floor:
            return output
    return None


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("S1645E input checksum mismatch")
    counts = Counter()
    calendar = Counter()
    valid = {}
    exclusions = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for ordinal, row in enumerate(csv.DictReader(stream), 1):
            counts["rows"] += 1
            day = row["Date"]
            try:
                start = datetime.fromisoformat(row["interval_start"])
            except ValueError:
                exclusions.append((ordinal, "malformed interval start"))
                continue
            bin_key = day, start
            calendar[bin_key] += 1
            try:
                end, begin_f, end_f = (datetime.fromisoformat(row[k]) for k in (
                    "interval_end", "Date.time.began.f", "Date.time.ended.f"))
                if (start.date() != date.fromisoformat(day) or start.minute % 5
                    or start.second or start.microsecond or end != start + STEP
                    or not row["row_id"].strip() or min(end, end_f) <= max(start, begin_f)):
                    raise ValueError
            except (ValueError, TypeError):
                exclusions.append((ordinal, "invalid calendar or original span"))
                continue
            scan = Scan(ordinal, day, start, (day, row["row_id"], begin_f, end_f),
                        number(row["Ad"], 1), row["Behaviour.state"], number(row["fluke_ups"]))
            counts["invalid_positive_adult"] += scan.adults is None
            counts["invalid_fluke_count"] += scan.flukes is None
            valid[bin_key, ordinal] = scan
    singleton = {key: scan for (key, _), scan in valid.items() if calendar[key] == 1}
    counts.update({"invalid_clock_or_source": len(exclusions), "calendar": len(calendar),
                   "ambiguous": sum(n > 1 for n in calendar.values()), "singleton": len(singleton)})
    return valid.values(), calendar, singleton, counts, exclusions


def invariants(rows):
    groups = defaultdict(list)
    for scan in rows:
        groups[scan.source].append(scan)
    findings = defaultdict(list)
    bins = 0
    for scans in groups.values():
        bin_count = len({scan.bin for scan in scans})
        known = {scan.flukes for scan in scans if scan.flukes is not None}
        if bin_count < 2 or not known or max(known) <= 0:
            continue
        if len(known) > 1:
            category = "discordant"
        elif any(scan.flukes is None for scan in scans):
            category = "unresolved"
        else:
            category = "uniform"
            bins += bin_count
        findings[category].append([scan.ordinal for scan in scans])
    total = sum(map(len, findings.values()))
    uniform, discordant, unresolved = (len(findings[k]) for k in ("uniform", "discordant", "unresolved"))
    print(f"Positive multi-bin keys: {total}; uniform {uniform}; discordant {discordant}; unresolved {unresolved}")
    print(f"Uniform keys: {bins} original-key/bin combinations for {uniform} original keys")
    return findings


def known_cluster(scan):
    return scan.adults is not None and scan.adults >= 2 and scan.state not in ("", "NA")


def repeated(pair):
    return pair[0].flukes == pair[1].flukes


def pair_audit(singletons):
    arms = {"same": defaultdict(list), "distinct": defaultdict(list)}
    excluded = defaultdict(list)
    for key, left in sorted(singletons.items()):
        right = singletons.get((key[0], key[1] + STEP))
        if right is None:
            continue
        pair = left, right
        if not known_cluster(left) or not left.flukes or right.flukes is None:
            excluded["pair ineligible"].append([s.ordinal for s in pair])
        elif left.source == right.source:
            arms["same"][left.day].append(pair)
        elif left.source[3] <= right.source[2]:
            arms["distinct"][left.day].append(pair)
        else:
            excluded["distinct spans overlap"].append([s.ordinal for s in pair])
    contrasts = []
    matches = []
    for day in sorted(arms["same"]):
        used = set()
        daily = []
        for left, right in arms["same"][day]:
            choices = []
            for control in arms["distinct"].get(day, ()):
                c_left, c_right = control
                delta = abs(c_left.start - left.start)
                if (c_left.ordinal not in used and delta <= MARGIN and left.context == c_left.context
                    and not {left.bin, right.bin}.intersection((c_left.bin, c_right.bin))):
                    choices.append((delta, c_left.start, c_left.ordinal, control))
            if choices:
                _, _, control_ordinal, control = min(choices)
                used.add(control_ordinal)
                daily.append(((left, right), control))
            else:
                excluded["exposed unmatched"].append([left.ordinal, right.ordinal])
        excluded["control unmatched"].extend(
            [s.ordinal for s in pair] for pair in arms["distinct"].get(day, ())
            if pair[0].ordinal not in used)
        if daily:
            same, distinct = (sum(repeated(match[i]) for match in daily) for i in (0, 1))
            contrasts.append((day, (same - distinct) / len(daily)))
            matches.extend(daily)
            print(f"{day}: matched exact repetition {same}/{len(daily)} vs {distinct}/{len(daily)}")
    for day in sorted(set(arms["distinct"]) - set(arms["same"])):
        excluded["control unmatched"].extend([s.ordinal for s in pair] for pair in arms["distinct"][day])
    for i, name in enumerate(arms):
        eligible = [pair for pairs in arms[name].values() for pair in pairs]
        matched = [match[i] for match in matches]
        matched_bins = {s.bin for pair in matched for s in pair}
        key_uses = [source for pair in matched for source in {s.source for s in pair}]
        print(f"{name}: eligible exact repetition {sum(map(repeated, eligible))}/{len(eligible)};"
              f" matched {sum(map(repeated, matched))}/{len(matched)};"
              f" unmatched {len(eligible) - len(matched)};"
              f" unique source keys {len(set(key_uses))}/{len(key_uses)} pair-key uses;"
              f" unique bins {len(matched_bins)}/{2 * len(matched)} uses")
    print(f"Pair exclusions: context/count {len(excluded['pair ineligible'])};"
          f" overlapping distinct spans {len(excluded['distinct spans overlap'])}")
    label = "sparse" if len(contrasts) < 3 else "supported"
    print(f"Matched dates {len(contrasts)}; pairs {len(matches)}; {label}")
    if contrasts:
        val = mean(contrast for _, contrast in contrasts)
        print(f"Equal-date repetition contrast {val:+.6f}")
        if len(contrasts) > 1:
            leave_out = [mean(x for other, x in contrasts if other != day) for day, _ in contrasts]
            print(f"Date omission range {min(leave_out):+.6f} to {max(leave_out):+.6f}")
        dominant = min(Counter(match[0][0].day for match in matches).items(),
                       key=lambda item: (-item[1], item[0]))
        print(f"Largest matched date {dominant[0]} with {dominant[1]} pairs")
    return ([[[s.ordinal for s in pair] for pair in match] for match in matches], excluded)


def timing_gate(calendar, singletons):
    opportunities = defaultdict(list)
    compatible_days = defaultdict(set)
    for (day, start), current in sorted(singletons.items()):
        prior = singletons.get((day, start - STEP))
        if (prior is None or not known_cluster(prior) or not known_cluster(current)
            or prior.flukes != 0 or current.flukes is None):
            continue
        arm = "onset" if current.flukes > 0 else "non-onset"
        next_key = day, start + STEP
        following = singletons.get(next_key)
        compatible = (following is not None and following.flukes is not None
                      and len({prior.source, current.source, following.source}) == 3
                      and prior.source[3] <= current.source[2]
                      and max(prior.source[3], current.source[3]) <= next_key[1]
                      and following.source[2] >= next_key[1])
        if compatible:
            compatible_days[arm].add(day)
        opportunities[arm].append({
            "prior": prior.ordinal, "current": current.ordinal,
            "next": following.ordinal if following else None,
            "next_calendar": next_key in calendar,
            "next_count": following is not None and following.flukes is not None,
            "compatible": compatible,
        })
    for arm in ("onset", "non-onset"):
        entries = opportunities[arm]
        print(f"{arm}: {len(entries)} anchors; next calendar {sum(x['next_calendar'] for x in entries)};"
              f" singleton {sum(x['next'] is not None for x in entries)};"
              f" valid count {sum(x['next_count'] for x in entries)};"
              f" timing compatible {sum(x['compatible'] for x in entries)}")
    days = compatible_days["onset"] & compatible_days["non-onset"]
    print(f"Timing-compatible dates with both arms: {len(days)}/6 required")
    print("Behavioral follow-up unavailable: event timing and cluster continuity undocumented")
    return opportunities


def main():
    rows, calendar, singletons, counts, suppressed = load(Path(sys.argv[1]))
    print("Input:", ", ".join(f"{k} {v}" for k, v in counts.items()))
    keys = invariants(rows)
    matches, excluded = pair_audit(singletons)
    opportunities = timing_gate(calendar, singletons)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps({
            "index": "one-based CSV record ordinal after header",
            "invalid": suppressed, "original_keys": keys, "matches": matches,
            "pair_exclusions": excluded, "timing_opportunities": opportunities,
            "match_order": "exposed then control, each first-bin then second-bin",
            "weights": "equal weight per match on each date, equal weight per matched date",
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
