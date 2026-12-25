"""Write copies of the two Dominica coda tables (and of the archive they were taken from) without one recording day, or without as many
codas spread over all days. Standard library only.

  python3 -I less.py INPUTS OUT NAME     INPUTS holds the published files as in FILES. Writes OUT/<file> for each and prints the counts
  python3 -I less.py INPUTS --count      the days
  python3 -I less.py --test              made-up tables only

NAME     day-061       without the day 061 (2 March 2015): every row of every tag of that day, however its date is written
         even-061-3    without as many codas as day 061 holds, spread evenly over ALL days, draw 3
         other-061-3   without whole other days, drawn until about as many codas are gone, draw 3
         same          nothing removed
A day is the number in the tag's name (sw061b), never the text in the column Date. What is dropped in S19A is dropped in S01 too, and the
other way round. Rows that stay keep every byte and their order.

An even draw takes the same share of codas out of each day. It drops whole conversations: on each day the codas of all its tags are put on
one clock (TagOnTime + TsTo) and cut where nothing is heard for more than 60 s. Conversations are dropped in random order, over all tags at
once, until the share is reached. From the last one only its end is dropped.
"""
import csv
import hashlib
import io
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

S01, DOM, S19 = "S01/sperm-whale-dialogues.csv", "S01/DominicaCodas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SHA = {S01: "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", DOM: "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       S19: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
MONTH = {"מרץ": "03", "מאי": "05"}
SILENCE = 60.0


def read(data):
    """The lines of a table as bytes, and its rows. No field holds a line break."""
    lines = data.splitlines(keepends=True)
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    assert len(lines) == len(rows) + 1
    return lines, rows


def number(date):
    for word, n in MONTH.items():
        date = date.replace(word, n)
    return date.replace("/", "-")


def clocks(s19):
    """{tag: seconds of the day at its zero}, from TagOnTime. sw133a has none: it is put where the most of its codas fall, to the second, on
    codas with the same clicks and gaps (3 ms) of another tag of its day."""
    on = {}
    for r in s19:
        if r["TagOnTime"]:
            h, m, s = r["TagOnTime"].split(":")
            on.setdefault(r["Tag"], int(h) * 3600 + int(m) * 60 + float(s))
    for tag in sorted({r["Tag"] for r in s19} - set(on)):
        shift = Counter(round(on[b["Tag"]] + float(b["TsTo"]) - float(a["TsTo"])) for a in s19 if a["Tag"] == tag for b in s19
                        if b["Tag"] in on and b["Tag"][:5] == tag[:5] and a["nClicks"] == b["nClicks"]
                        and all(abs(float(a[g]) - float(b[g])) < .003 for g in ("ICI1", "ICI2")))
        on[tag] = float(max(shift, key=lambda k: (shift[k], -k))) if shift else 0.0
    return on


def join(s01, s19):
    """One list of codas from both tables: [day, tag, clock, row in S01 or None, row in S19A or None]. Same tag, clicks and first two gaps
    and at most 2 s apart, or else the same tag and at most 0.2 s apart."""
    on, partner, used = clocks(s19), {}, set()
    tags = [re.match(r"sw\d+[a-z]", r["REC"])[0] for r in s01]
    rhythm = lambda tag, r: (tag, int(float(r["nClicks"])), round(float(r["ICI1"]), 3), round(float(r["ICI2"]), 3))
    for key, most in ((rhythm, 2.0), (lambda tag, r: tag, 0.2)):   # some codas were marked anew: those by their start alone
        free = defaultdict(list)
        for k, r in enumerate(s19):
            if k not in used:
                free[key(r["Tag"], r)].append(k)
        for k, r in enumerate(s01):
            if k not in partner:
                near = [(abs(float(s19[j]["TsTo"]) - float(r["TsTo"])), j) for j in free[key(tags[k], r)] if j not in used]
                if near and min(near)[0] < most:
                    partner[k] = min(near)[1]
                    used.add(partner[k])
    codas = [[tag[2:5], tag, on.get(tag, 0) + float(r["TsTo"]), k, partner.get(k)] for k, (tag, r) in enumerate(zip(tags, s01))]
    codas += [[r["Tag"][2:5], r["Tag"], on[r["Tag"]] + float(r["TsTo"]), None, k] for k, r in enumerate(s19) if k not in used]
    return sorted(codas, key=lambda c: (c[0], c[2], c[1]))


def days(codas):
    return Counter(c[0] for c in codas)


def pick(codas, name):
    """The codas to drop."""
    if name == "same":
        return []
    kind, day, *draw = name.split("-")
    held = days(codas)
    if kind == "day":
        return [c for c in codas if c[0] == day]
    rng = random.Random(f"{kind} {day} {draw[0]}")
    if kind == "other":
        left, out = held[day], []
        order = sorted(set(held) - {day})
        rng.shuffle(order)
        for d in order:                                            # a day is taken if that brings the sum nearer to the aim
            if abs(left - held[d]) < abs(left):
                out.append(d)
                left -= held[d]
        return [c for c in codas if c[0] in out]
    assert kind == "even"
    total, out, sofar, given = sum(held.values()), [], 0, 0
    for d in sorted(held):
        sofar += held[d]
        want = round(held[day] * sofar / total) - given            # the rounding evens out over the days
        given += want
        mine, talks = [c for c in codas if c[0] == d], []
        for c in mine:
            if not talks or c[2] - talks[-1][-1][2] > SILENCE:
                talks.append([])
            talks[-1].append(c)
        rng.shuffle(talks)
        for talk in talks:
            part = talk[max(0, len(talk) - want):] if want else []
            out += part
            want -= len(part)
    return out


def write(data, name):
    """{file: bytes} and what was dropped."""
    lines, rows = {}, {}
    for f in data:
        lines[f], rows[f] = read(data[f])
    codas = join(rows[S01], rows[S19])
    out = pick(codas, name)
    gone = {S01: {c[3] for c in out}, S19: {c[4] for c in out}}
    number_of = {rows[S19][k]["codaNUM2018"] for k in gone[S19] if k is not None}
    first = next(iter(rows[DOM][0]))
    gone[DOM] = {k for k, r in enumerate(rows[DOM]) if r[first] in number_of}
    if name.startswith(("day", "other")):                          # the archive holds a few codas of these days that S19A lacks
        dates = {number(rows[S19][k]["Date"]) for k in gone[S19] if k is not None}
        gone[DOM] |= {k for k, r in enumerate(rows[DOM]) if number(r["Date"]) in dates}
    made = {f: lines[f][0] + b"".join(x for k, x in enumerate(lines[f][1:]) if k not in gone[f]) for f in data}
    write.lines = {t: sorted(k + 2 for k in gone[f] if k is not None) for t, f in (("s01", S01), ("s19a", S19))}   # the header is line 1
    return made, {f: sum(k is not None for k in g) for f, g in gone.items()}, days(out)


def test():
    """Made-up tables: 3 days, two tags on one of them, one day with its date in two spellings."""
    rng = random.Random(1)
    a, b, c = [["REC", "nClicks", "ICI1", "ICI2", "TsTo"]], [["codaNUM2018", "Date"]], [["Tag", "TsTo", "nClicks", "ICI1", "ICI2", "REC", "codaNUM2018", "Date", "TagOnTime"]]
    n = 0
    for tag, date, count in (("sw061b", "02-03-2015", 120), ("sw090a", "31-03-2015", 60), ("sw090b", "31-03-2015", 60), ("sw119a", "29-04-2014", 80)):
        t = 100.0
        for k in range(count):
            t += rng.choice([4, 6, 9, 200]) + rng.random()
            n += 1
            gap = f"{.1 + rng.random() / 3:.6f}"
            spelled = date.replace("-03-", "-מרץ-") if k % 2 and "03" in date else date
            c.append([tag, f"{t:.3f}", "5", gap, gap, f"{tag}001_1", str(n), spelled, "10:00:00"])
            if k % 20:
                a.append([f"{tag}001_1", "5", gap, gap, f"{t:.3f}"])
            b.append([str(n), date])
    b.append(["9999", "02/03/2015"])
    text = lambda t: "\r\n".join(",".join(r) for r in t).encode() + b"\r\n"
    data = {S01: text(a), DOM: text(b), S19: text(c)}
    codas = join(read(data[S01])[1], read(data[S19])[1])
    assert len(codas) == 320 and sum(x[3] is not None for x in codas) == 304 and all(x[4] is not None for x in codas)
    made, gone, _ = write(data, "same")
    assert made == data
    made, gone, _ = write(data, "day-061")
    assert gone == {S01: 114, S19: 120, DOM: 121} and b"sw061" not in made[S19] + made[S01] and b"02/03/2015" not in made[DOM]
    for k in range(20):
        made, gone, per = write(data, f"even-061-{k}")
        assert gone[S19] == gone[DOM] == 120 and abs(gone[S01] - 114) <= 8 and per == {"061": 45, "090": 45, "119": 30}, (gone, per)
        assert made == write(data, f"even-061-{k}")[0] and made != write(data, f"even-061-{k + 1}")[0]
        rest = made[S19].splitlines()
        assert rest == [x for x in data[S19].splitlines() if x in set(rest)]
    made, gone, per = write(data, "other-119-1")
    assert len(per) == 1 and "119" not in per
    print("ok: rows, bytes and order, both spellings, equal shares, the same draw twice")


def main():
    if sys.argv[1] == "--test":
        return test()
    data = {f: Path(sys.argv[1], f).read_bytes() for f in SHA}
    for f, sha in SHA.items():
        assert hashlib.sha256(data[f]).hexdigest() == sha, f"another version of {f}"
    if sys.argv[2] == "--count":
        s01, s19 = read(data[S01])[1], read(data[S19])[1]
        codas = join(s01, s19)
        print("day S19A S01")
        for d, _ in days(codas).most_common():
            print(d, sum(c[0] == d and c[4] is not None for c in codas), sum(c[0] == d and c[3] is not None for c in codas))
        print("codas in either table", len(codas), "in both", sum(None not in c for c in codas))
        return
    made, gone, per = write(data, sys.argv[3])
    for f, new in made.items():
        to = Path(sys.argv[2], f)
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(new)
    for t, lines in write.lines.items():                           # for tables of this repository that name the lines
        Path(sys.argv[2], f"dropped-{t}-lines.txt").write_text("\n".join(map(str, lines)))
    print(sys.argv[3], *(f"{Path(f).name} -{n}" for f, n in gone.items()), "by day", dict(sorted(per.items())))


if __name__ == "__main__":
    main()
