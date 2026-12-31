"""Every row of the most used coda table (S19A) with its known faults marked. The page is coda-rows.md.

  In a program:   sys.path.insert(0, "tools"); import coda_rows
                  rows = coda_rows.load("S19A.csv")             every row, nothing left out
                  coda_rows.usable(rows)                        each coda once, with a known role, and none with a click or a coda too many
                  coda_rows.usable(rows, roles=False)           the same, but the role may be unknown
  A finished one: python3 -I tools/coda_rows.py audit S19A.csv LINES.csv     LINES has one line number of the table in each row, or two for a pair
                  python3 -I tools/coda_rows.py count S19A.csv               what is marked in the whole table

Line 1 is the header of the table. S19A is dswp-2014-2016-retagged-maor-2025.csv, checked by SHA-256.
Python 3.9 or later, standard library only. The list of copies is coda-pairs.csv by @lemonleks (T-3074)."""

import csv
import hashlib
import io
import itertools
import pathlib
import re
import sys

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = pathlib.Path(__file__).resolve().with_name("coda-pairs.csv")
MENDED = pathlib.Path(__file__).resolve().parents[1] / "experiments/s19a-rows/rows.csv"  # rows that T-4592 repairs, with the clicks of each coda in them
MARCH, APRIL, MAY = "מרץ", "אפר", "מאי"  # months written in Hebrew in some rows (T-2793)
SHARED = 0.001  # s. Two marks of two voices closer than this are one click entered for both (T-2524)
JUMP = "sw091a", 6432.0  # the clock of this tag skips 11.23 s here (#429)
OFF = "sw106a", 30625.0  # s. This tag seems to leave the whale between about 30,633 and 30,655 s (experiments/tag-off/late-codas.md)
FAULTS = {
    "copy": "a second tag heard this coda, and the other row stays (T-3074)",
    "no role": "Focal is empty: nobody says whether the wearer called",
    "two wearers": "both tags credit this coda to their own wearer (#168)",
    "zero gap": "a click is entered twice, or a gap of 0 stands between others",
    "joined codas": "the row holds two or three codas, and its clicks, length and type are those of all together (T-4592)",
    "tag off": "after the tag seems to have left the whale on sw106a: a real coda, but nobody knows the caller (#4389)",
    "clock jump": "after the jump of 11.23 s on sw091a: do not set it beside another tag (#429)",
}


def day(text):
    """2015-03-02 for both ways in which the table writes that day"""
    d, m, y = re.split(r"[-/]", text.strip())
    month = next((n for word, n in ((MARCH, 3), (APRIL, 4), (MAY, 5)) if m.startswith(word)), None)
    return f"{int(y):04d}-{month or int(m):02d}-{int(d):02d}"


def load(path, text=None):
    """All rows as dictionaries: line, tag, date, unit, type, role ("wearer", "other" or None), voice, start, clicks (s), gaps (s), copy_of, part_of, faults, row"""
    data = pathlib.Path(path).read_bytes() if text is None else text.encode()
    if text is None and hashlib.sha256(data).hexdigest() != SHA:
        raise SystemExit(f"{path}: not the pinned version of S19A")
    rows = []
    for line, r in enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), 2):
        n = int(float(r["nClicks"]))
        raw = [float(r.get(f"ICI{k}") or 0) for k in range(1, 41)]
        gaps = [g for g in raw if g > 0]
        start = float(r["TsTo"])
        faults = set()
        if r["Focal"].strip() == "":
            faults.add("no role")
        if len(gaps) != min(n, 41) - 1 or any(g > 0 for g in raw[len(gaps):]) or min(gaps, default=1) < 0.015:
            faults.add("zero gap")
        if r["Tag"].startswith(JUMP[0]) and start > JUMP[1]:
            faults.add("clock jump")
        if r["Tag"].startswith(OFF[0]) and start > OFF[1]:
            faults.add("tag off")
        rows.append({
            "line": line, "tag": r["Tag"], "date": day(r["Date"]), "unit": r["Unit"], "type": r["guy_coda_type"],
            "role": {"1": "wearer", "0": "other"}.get(r["Focal"].strip()[:1]),
            "voice": (r["Tag"], r["Bout"], r["Whale"]),  # numbers of other whales start again in each bout (T-2595)
            "start": start, "clicks": list(itertools.accumulate(gaps, initial=start)), "gaps": gaps, "copy_of": [], "part_of": [], "faults": faults, "row": r,
        })
    if text is None:
        with open(PAIRS, encoding="utf-8", newline="") as f:
            mark_copies(rows, csv.DictReader(f))
        with open(MENDED, encoding="utf-8", newline="") as f:
            mark_joined(rows, csv.DictReader(f))
    return rows


def mark_joined(rows, mended):
    """T-4592 gives the clicks of each coda in a row: "5" for one coda with a click too many, "6 7" for two codas in one row"""
    joined = {int(m["line"]) for m in mended if len(m["clicks"].split()) > 1}
    for r in rows:
        if r["line"] in joined:
            r["faults"].add("joined codas")


def mark_copies(rows, links):
    """Each link of T-3074 joins two rows. part=1: one of the rows holds two codas and only a part of it matches"""
    at = {r["line"]: r for r in rows}
    for p in links:
        if p["table"] != "S19A" or not {int(p["line"]), int(p["other_line"])} <= at.keys():
            continue
        a, b = at[int(p["line"])], at[int(p["other_line"])]
        kind = "part_of" if p["part"] == "1" else "copy_of"
        a[kind].append(b["line"])
        b[kind].append(a["line"])
        (at[int(p["click_twice"])] if p["click_twice"] else max(a, b, key=lambda r: r["line"]))["faults"].add("copy")
        if a["role"] == b["role"] == "wearer":
            a["faults"].add("two wearers")
            b["faults"].add("two wearers")


def links_inside(rows, lines, kind):
    """Pairs of the given lines that T-3074 links. kind: copy_of for a full match, part_of for a partial one"""
    return {tuple(sorted((r["line"], o))) for r in rows if r["line"] in lines for o in r[kind] if o in lines}


def repeated(links):
    """Groups of lines joined by full matches: one coda, written once for each tag that heard it"""
    groups = []
    for pair in links:
        near = [g for g in groups if g & set(pair)]
        groups = [g for g in groups if g not in near] + [set(pair).union(*near)]
    return groups


def usable(rows, once=True, roles=True):
    """Rows without the faults that change a count. once: each coda once. roles: the role must be known and not claimed by two wearers"""
    bad = {"zero gap", "joined codas"} | ({"copy"} if once else set()) | ({"no role", "two wearers", "tag off"} if roles else set())
    return [r for r in rows if not r["faults"] & bad]


def shared_click(a, b):
    """Is one click entered for both voices of an overlapping pair?"""
    return a["tag"] == b["tag"] and any(abs(x - y) <= SHARED for x in a["clicks"] for y in b["clicks"])


def overlapping(rows):
    """Pairs on one tag that overlap in time and are credited to different whales of one bout"""
    out = []
    for _, g in itertools.groupby(sorted(rows, key=lambda r: (r["tag"], r["start"])), key=lambda r: r["tag"]):
        open_ = []
        for b in g:
            open_ = [a for a in open_ if a["clicks"][-1] >= b["start"]]
            out += [(a, b) for a in open_ if a["voice"][2] != b["voice"][2]]
            open_.append(b)
    return out


def audit(rows, lines):
    """What is known to be wrong with the rows of a study. lines: one line number, or a pair of them, for each case"""
    at = {r["line"]: r for r in rows}
    cases = [[at[n] for n in case] for case in lines]
    used = {r["line"] for case in cases for r in case}
    out = [(name, sum(any(name in r["faults"] for r in case) for case in cases), why) for name, why in FAULTS.items() if name != "copy"]
    full, part = links_inside(rows, used, "copy_of"), links_inside(rows, used, "part_of")
    codas = repeated(full)
    out[:0] = [
        ("repeated coda", len(codas), "codas with more than one row in the study, one row for each tag (T-3074)"),
        ("extra rows", sum(len(g) - 1 for g in codas), "rows to leave out if each of these codas may count once"),
        ("full links", len(full), "pairs of rows that match in full. Three tags give three links for one coda: do not count links as codas"),
        ("partial links", len(part), "one row holds two codas and the other matches a part of it. Not the same coda: look at both rows"),
    ]
    pairs = [c for c in cases if len(c) == 2]
    if pairs:
        out.append(("same coda", sum(b["line"] in a["copy_of"] for a, b in pairs), "the two rows of the pair are one coda on two tags"))
        out.append(("part of other", sum(b["line"] in a["part_of"] for a, b in pairs), "one row of the pair matches a part of the other"))
        out.append(("shared click", sum(shared_click(a, b) for a, b in pairs), "one click is entered for both voices of the pair (T-2524)"))
    return len(cases), len({r["date"] for c in cases for r in c}), out


def show(n, days, found):
    print(f"{n} cases on {days} days")
    for name, k, why in found:
        print(f"  {name:13} {k:5}  {why if k else ''}".rstrip())


def main(argv):
    if len(argv) < 2 or argv[0] not in ("audit", "count") or (argv[0] == "audit" and len(argv) != 3):
        raise SystemExit(__doc__)
    rows = load(argv[1])
    if argv[0] == "audit":
        lines = []
        for r in csv.reader(open(argv[2], encoding="utf-8", newline="")):
            if r and r[0].strip().isdigit():
                lines.append([int(x) for x in r[:2] if x.strip().isdigit()])
        show(*audit(rows, lines))
        return
    print(f"{len(rows)} rows on {len({r['date'] for r in rows})} days, written in {len({r['row']['Date'] for r in rows})} ways")
    for name, why in FAULTS.items():
        print(f"  {name:13} {sum(name in r['faults'] for r in rows):5}  {why}")
    two = [r for r in rows if "two wearers" in r["faults"] and r["line"] < min(r["copy_of"] + r["part_of"])]
    print("  codas with two wearers by tag:", {t: sum(r["tag"][:-1] == t for r in two) for t in sorted({r["tag"][:-1] for r in two})})
    P = overlapping(rows)
    print(f"  overlapping pairs of two voices: {len(P)}, with a shared click: {sum(shared_click(a, b) for a, b in P)}")
    print(f"  usable: {len(usable(rows))}, with an unknown role allowed: {len(usable(rows, roles=False))}")


if __name__ == "__main__":
    main(sys.argv[1:])
