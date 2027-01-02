"""Independent raw scan and integer-count recount for the pause audit."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
import io
from pathlib import Path
import re
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
EXT = "experiments/galapagos-ocean/extensions/dominica/"
FAULTS = "d54b9e8e33d73790ac58f35e8a3a958ce19efc8e"


def table(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def read_git(path, revision=BASE):
    return subprocess.check_output(["git", "show", revision + ":" + path])


def short_tag(value):
    return re.sub(r"^sw[0-9]{2}_", "sw", value.strip())


def number(value):
    x = Decimal(value.strip() or "NaN")
    return x if x.is_finite() else None


def train(row):
    count = number(row["nClicks"])
    if count is None or count != count.to_integral_value() or count < 2 or count > 41:
        return None
    gaps = [number(row["ICI" + str(i)]) for i in range(1, 41)]
    used = gaps[:int(count) - 1]
    tail = gaps[len(used):]
    if any(x is None or x < Decimal("0.001") for x in used) or any(x not in (None, 0) for x in tail):
        return None
    duration = number(row["Duration"])
    return sum(used) if duration is not None and abs(sum(used) - duration) <= Decimal("0.001") else None


def recount(retag_path):
    data = retag_path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    raw = {i: row for i, row in enumerate(table(data), 2)}
    context = {int(row["row"]): row for row in table(read_git(EXT + "retag_context.csv"))}
    dialogue = table(read_git(EXT + "dialogue_context.csv"))
    days = {row["tag"]: row["date"] for row in table(read_git(EXT + "deployments.csv"))}
    limits = {short_tag(row["tag"]): (number(row["on_whale_s"]), number(row["off_whale_s"]))
              for row in table(read_git("experiments/behaviour-labels/deployments.csv"))}
    by_view = {line: (short_tag(row["Tag"]), row["REC"].strip()) for line, row in raw.items()}
    starts = {line: number(row["TsTo"]) for line, row in raw.items()}
    flags = table(read_git("tools/coda-pairs.csv"))
    view_s01 = {int(row[column]) for row in flags for column in ("line", "other_line")
                if row["table"] == "dialogues" and row["tag"] != row["other_tag"]}
    view_s19 = {int(row[column]) for row in flags for column in ("line", "other_line")
                if row["table"] == "S19A" and row["tag"] != row["other_tag"]}
    bad_s19 = {int(row[column]) for row in flags for column in ("line", "other_line")
               if row["table"] == "S19A" and row["tag"] != row["other_tag"]
               and (row["click_twice"].strip() or row["part"] != "0")}
    fault_lines = {int(row["line"]) for row in table(read_git("experiments/s19a-rows/rows.csv", FAULTS))}

    outcomes = {}
    for row in dialogue:
        if row["next_role"] not in ("same", "other") or not row["retag_row"]:
            continue
        s01_gap = number(row["next_gap_s"])
        if s01_gap is None or not Decimal("0.6") <= s01_gap <= 10:
            continue
        tag = row["tag"]
        if tag in ("sw133a", "sw133b") or tag not in limits or None in limits[tag]:
            continue
        s01, a = int(row["row"]), int(row["retag_row"])
        anchor = raw[a]
        assert context[a]["ship_row"] == row["ship_row"] and row["ship_row"]
        assert context[a]["tag"] == tag == by_view[a][0]
        if s01 in view_s01 or a in view_s19 or any(row[k] != "0" for k in ("view_risk", "dual_credit")):
            continue
        if any(value == "1" for value in (row["retag_risk"], context[a]["view_risk"], context[a]["dual_credit"])):
            continue
        if row["single_click"] != "0" or row["duration_flag"] != "0" or a in fault_lines:
            continue
        if number(anchor["Focal"]) != 1 or not anchor["Whale"].strip() or not by_view[a][1]:
            continue
        duration = train(anchor)
        neighbors = [i for i, view in by_view.items() if view == by_view[a]]
        if duration is None or any(starts[i] is None for i in neighbors):
            continue
        onset = starts[a]
        if any(i != a and abs(starts[i] - onset) <= Decimal("0.010") for i in neighbors):
            continue
        ending = onset + duration
        if onset < limits[tag][0] or ending + 10 >= limits[tag][1]:
            continue
        if tag == "sw091a" and onset <= 6432 <= ending + 10 or tag == "sw078c" and ending + 10 >= 16346:
            continue

        b = min((i for i in neighbors if starts[i] > onset), key=lambda i: (starts[i], i), default=None)
        label = ""
        if b is not None:
            mark = raw[b]
            gap = starts[b] - ending
            focal = number(mark["Focal"])
            source = mark["Whale"].strip()
            same_voice = source == anchor["Whale"].strip()
            known = (
                Decimal("0.6") <= gap <= 10 and focal in (0, 1) and source
                and same_voice == (focal == 1) and train(mark) is not None
                and b not in fault_lines and b not in bad_s19 and context[b]["dual_credit"] != "1"
                and all(i == b or abs(starts[i] - starts[b]) > Decimal("0.010") for i in neighbors)
            )
            if known:
                label = "same" if same_voice else "other"
        band = "short" if s01_gap < Decimal("2.5") else "long"
        outcomes[s01] = (days[tag], band, row["next_role"], b, label)
    return outcomes


def summarize(outcomes):
    totals = Counter((date, band, original, alternate) for date, band, original, _, alternate in outcomes.values())
    values = {}
    primary = set()
    disagreements = 0
    resolved = 0
    for date in sorted({key[0] for key in totals}):
        sums = {}
        for band in ("short", "long"):
            block = {(a, b): n for (d, g, a, b), n in totals.items() if d == date and g == band}
            n = sum(block.values())
            if n:
                original = sum(freq for (a, _), freq in block.items() if a == "other")
                substitute = sum(freq for (_, b), freq in block.items() if b == "other")
                unknown = sum(freq for (_, b), freq in block.items() if not b)
                sums[band] = (n, original, substitute, unknown)
        if len(sums) != 2:
            continue
        primary.add(date)
        s, l = sums["short"], sums["long"]
        values[date] = (
            Fraction(s[1], s[0]) - Fraction(l[1], l[0]),
            Fraction(s[2], s[0]) - Fraction(l[2] + l[3], l[0]),
            Fraction(s[2] + s[3], s[0]) - Fraction(l[2], l[0]),
        )
        resolved += s[0] + l[0] - s[3] - l[3]
        disagreements += sum(n for (d, _, a, b), n in totals.items() if d == date and b and a != b)
    exact = [sum(column) / len(values) for column in zip(*values.values())]
    n = sum(d in primary for d, _, _, _, _ in outcomes.values())
    margin = {date: low - original / 2 for date, (original, low, _) in values.items()}
    omit_one = min((sum(margin.values()) - value) / (len(margin) - 1) for value in margin.values())
    separated = [value for date, value in margin.items() if date not in ("2015-03-31", "2015-04-01")]
    omit_pair = sum(separated) / len(separated)
    return n, len(primary), resolved, disagreements, exact, omit_one, omit_pair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    outcomes = recount(args.retag)
    if args.details:
        parallel = {int(row["s01"]): (row["date"], row["band"], row["s01_role"], int(row["next_retag"]) if row["next_retag"] else None, row["next_role"])
                    for row in table(args.details.read_bytes()) if row["state"] in ("resolved", "unresolved")}
        mismatch = {line for line in outcomes.keys() | parallel.keys() if outcomes.get(line) != parallel.get(line)}
        if mismatch:
            raise SystemExit(f"The two readings differ on {len(mismatch)} anchor lines: {sorted(mismatch)}")
        print(f"row-level agreement {len(parallel)} anchors")
    n, days, resolved, disagreements, exact, omit_one, omit_pair = summarize(outcomes)
    print(f"independent primary anchors={n} dates={days} resolved={resolved} disagreements={disagreements}")
    print("independent contrasts", " ".join(f"{100 * float(v):+.2f}" for v in exact), "pp")
    print("independent exact contrasts", " ".join(str(v) for v in exact))
    print(f"independent minimum single-date omission {100 * float(omit_one):+.2f} pp")
    print(f"independent adjacent-date omission {100 * float(omit_pair):+.2f} pp")


if __name__ == "__main__":
    main()
